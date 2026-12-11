from flask import Blueprint, current_app, jsonify, request, render_template, send_file, abort
from .db import connect
from .services import market_data, normalize_coin, csv_response
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd, io

bp = Blueprint("main", __name__)
def db():
    return connect(current_app.config["DATABASE"])

@bp.get("/")
def home(): return render_template("index.html")

@bp.get("/api/status")
def status():
    data, provider = market_data()
    return jsonify({"provider": provider, "mode": "LIVE" if data and provider == "CoinGecko" else "DEMO / OFFLINE",
                    "count": len(data), "updated": datetime.now(timezone.utc).isoformat() if data else None})

@bp.get("/api/markets")
def markets():
    data, provider = market_data()
    if data:
        coins = [normalize_coin(x) for x in data]
        mode = "LIVE" if provider == "CoinGecko" else "CACHED"
    else:
        # No fabricated prices: sample data is only loaded when user explicitly selects demo mode.
        demo = request.args.get("demo") == "1"
        if not demo: return jsonify({"coins": [], "provider": provider, "mode":"OFFLINE", "message":"Live provider unavailable. Enable demo dataset to preview."})
        path = Path(current_app.root_path).parent / "data" / "sample_market_5000_rows.csv"
        df = pd.read_csv(path).head(100)
        coins = []
        for _, r in df.iterrows():
            coins.append({"id":str(r["symbol"]).lower(),"name":r["name"],"symbol":r["symbol"],
             "current_price":float(r["current_price_usd"]),"market_cap":float(r["market_cap_usd"]),
             "market_cap_rank":int(r["rank"]),"total_volume":float(r["volume_24h_usd"]),
             "price_change_percentage_24h":float(r["change_24h_percent"]),"circulating_supply":float(r["circulating_supply"]),
             "max_supply":None,"image":None,"last_updated":str(r["last_updated_utc"])})
        provider, mode = "SYNTHETIC_DEMO", "DEMO"
    return jsonify({"coins":coins,"provider":provider,"mode":mode})

@bp.get("/api/history")
def history():
    coin_id=request.args.get("coin_id")
    with db() as c:
        rows=c.execute("SELECT * FROM history WHERE coin_id=? ORDER BY timestamp DESC LIMIT 1000",(coin_id,)).fetchall() if coin_id else c.execute("SELECT * FROM history ORDER BY timestamp DESC LIMIT 1000").fetchall()
    return jsonify([dict(x) for x in rows])

@bp.post("/api/history/snapshot")
def snapshot():
    data, provider=market_data()
    if not data: return jsonify({"error":"Live provider unavailable; no live snapshot recorded."}),503
    stamp=datetime.now(timezone.utc).isoformat()
    with db() as c:
        for raw in data:
            x=normalize_coin(raw)
            if x["current_price"] is None: continue
            c.execute("""INSERT OR IGNORE INTO history(coin_id,name,symbol,price,market_cap,volume,change_24h,timestamp,provider)
            VALUES(?,?,?,?,?,?,?,?,?)""",(x["id"],x["name"],x["symbol"],x["current_price"],x["market_cap"],x["total_volume"],x["price_change_percentage_24h"],stamp,provider))
    return jsonify({"saved":len(data),"timestamp":stamp})

@bp.get("/api/watchlist")
def watchlist():
    with db() as c: return jsonify([dict(x) for x in c.execute("SELECT * FROM watchlist ORDER BY added_at DESC")])
@bp.post("/api/watchlist")
def add_watch():
    x=request.get_json(force=True)
    if not all(x.get(k) for k in ("id","name","symbol")): return jsonify(error="id, name and symbol are required"),400
    with db() as c: c.execute("INSERT OR IGNORE INTO watchlist(coin_id,name,symbol) VALUES(?,?,?)",(x["id"],x["name"],x["symbol"]))
    return jsonify(ok=True)
@bp.delete("/api/watchlist/<coin_id>")
def del_watch(coin_id):
    with db() as c: c.execute("DELETE FROM watchlist WHERE coin_id=?",(coin_id,))
    return jsonify(ok=True)

@bp.get("/api/portfolio")
def portfolio():
    with db() as c: rows=[dict(x) for x in c.execute("SELECT * FROM portfolio ORDER BY id DESC")]
    return jsonify(rows)
@bp.post("/api/portfolio")
def add_portfolio():
    x=request.get_json(force=True)
    try: qty=float(x["quantity"]); buy=float(x["purchase_price"])
    except Exception: return jsonify(error="Valid quantity and purchase price required"),400
    if qty<=0 or buy<0: return jsonify(error="Quantity must be positive and price cannot be negative"),400
    with db() as c: c.execute("INSERT INTO portfolio(coin_id,name,symbol,quantity,purchase_price) VALUES(?,?,?,?,?)",
       (x["id"],x["name"],x["symbol"],qty,buy))
    return jsonify(ok=True)
@bp.delete("/api/portfolio/<int:item_id>")
def del_portfolio(item_id):
    with db() as c: c.execute("DELETE FROM portfolio WHERE id=?",(item_id,))
    return jsonify(ok=True)

@bp.get("/api/alerts")
def alerts():
    with db() as c: return jsonify([dict(x) for x in c.execute("SELECT * FROM alerts ORDER BY id DESC")])
@bp.post("/api/alerts")
def add_alert():
    x=request.get_json(force=True)
    try: target=float(x["target_price"])
    except Exception: return jsonify(error="Valid target price required"),400
    if target<=0 or x.get("direction") not in ("above","below"): return jsonify(error="Invalid target or direction"),400
    with db() as c: c.execute("INSERT INTO alerts(coin_id,name,symbol,target_price,direction) VALUES(?,?,?,?,?)",
      (x["id"],x["name"],x["symbol"],target,x["direction"]))
    return jsonify(ok=True)
@bp.patch("/api/alerts/<int:item_id>")
def toggle_alert(item_id):
    x=request.get_json(force=True)
    with db() as c: c.execute("UPDATE alerts SET enabled=? WHERE id=?",(1 if x.get("enabled") else 0,item_id))
    return jsonify(ok=True)
@bp.delete("/api/alerts/<int:item_id>")
def del_alert(item_id):
    with db() as c: c.execute("DELETE FROM alerts WHERE id=?",(item_id,))
    return jsonify(ok=True)

@bp.get("/api/export/<kind>")
def export(kind):
    with db() as c:
        if kind=="watchlist": rows=[dict(x) for x in c.execute("SELECT * FROM watchlist")]
        elif kind=="portfolio": rows=[dict(x) for x in c.execute("SELECT * FROM portfolio")]
        elif kind=="history": rows=[dict(x) for x in c.execute("SELECT * FROM history ORDER BY timestamp DESC")]
        elif kind=="alerts": rows=[dict(x) for x in c.execute("SELECT * FROM alerts")]
        else: abort(404)
    return csv_response(rows,f"crypto_{kind}.csv")

@bp.get("/api/sample/<name>")
def sample_file(name):
    allowed={"sample_market_5000_rows.csv","unique_crypto_assets_5000.csv","historical_prices_5000_records.csv"}
    if name not in allowed: abort(404)
    return send_file(Path(current_app.root_path).parent/"data"/name,as_attachment=True)

@bp.get("/api/search")
def search():
    q=request.args.get("q","").strip().lower()
    data,_=market_data()
    return jsonify([normalize_coin(x) for x in data if q in (x.get("name","").lower()) or q in (x.get("symbol","").lower())][:20])
