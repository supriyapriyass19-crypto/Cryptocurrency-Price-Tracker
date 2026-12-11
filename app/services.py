import os, time, requests
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

BASE = "https://api.coingecko.com/api/v3"
_cache = {"at": 0, "data": None}
def market_data():
    # CoinGecko public endpoint; use key header when supplied.
    now = time.time()
    if _cache["data"] is not None and now - _cache["at"] < 45:
        return _cache["data"], "cache"
    headers = {}
    key = os.getenv("COINGECKO_API_KEY")
    if key:
        headers["x-cg-demo-api-key"] = key
    try:
        r = requests.get(f"{BASE}/coins/markets", params={
            "vs_currency":"usd", "order":"market_cap_desc",
            "per_page":100, "page":1, "sparkline":"false",
            "price_change_percentage":"24h"
        }, headers=headers, timeout=12)
        r.raise_for_status()
        data = r.json()
        if not isinstance(data, list): raise ValueError("Unexpected provider response")
        _cache.update(at=now, data=data)
        return data, "CoinGecko"
    except Exception as exc:
        if _cache["data"] is not None:
            return _cache["data"], "cached (provider unavailable)"
        return [], f"offline: {type(exc).__name__}"

def normalize_coin(c):
    return {
        "id": c.get("id"), "name": c.get("name"), "symbol": (c.get("symbol") or "").upper(),
        "image": c.get("image"), "current_price": c.get("current_price"),
        "market_cap": c.get("market_cap"), "market_cap_rank": c.get("market_cap_rank"),
        "total_volume": c.get("total_volume"), "price_change_percentage_24h": c.get("price_change_percentage_24h"),
        "circulating_supply": c.get("circulating_supply"), "max_supply": c.get("max_supply"),
        "last_updated": c.get("last_updated")
    }

def csv_response(rows, filename):
    import io
    from flask import Response
    df = pd.DataFrame(rows)
    if df.empty: df = pd.DataFrame(columns=["message"])
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="{filename}"'})
