import os, tempfile
from app import create_app

def test_home_and_status():
    app=create_app()
    app.config["TESTING"]=True
    c=app.test_client()
    assert c.get("/").status_code==200
    assert c.get("/api/status").status_code==200

def test_watchlist_crud():
    app=create_app()
    c=app.test_client()
    assert c.post("/api/watchlist",json={"id":"bitcoin","name":"Bitcoin","symbol":"BTC"}).status_code==200
    assert any(x["coin_id"]=="bitcoin" for x in c.get("/api/watchlist").get_json())
    assert c.delete("/api/watchlist/bitcoin").status_code==200

def test_portfolio_validation():
    app=create_app()
    c=app.test_client()
    assert c.post("/api/portfolio",json={"id":"btc","name":"Bitcoin","symbol":"BTC","quantity":-1,"purchase_price":3}).status_code==400
