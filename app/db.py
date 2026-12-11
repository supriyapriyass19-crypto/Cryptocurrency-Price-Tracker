import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS watchlist (
 id INTEGER PRIMARY KEY AUTOINCREMENT, coin_id TEXT NOT NULL UNIQUE,
 name TEXT NOT NULL, symbol TEXT NOT NULL, added_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS portfolio (
 id INTEGER PRIMARY KEY AUTOINCREMENT, coin_id TEXT NOT NULL,
 name TEXT NOT NULL, symbol TEXT NOT NULL, quantity REAL NOT NULL,
 purchase_price REAL NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS alerts (
 id INTEGER PRIMARY KEY AUTOINCREMENT, coin_id TEXT NOT NULL,
 name TEXT NOT NULL, symbol TEXT NOT NULL, target_price REAL NOT NULL,
 direction TEXT NOT NULL CHECK(direction IN ('above','below')),
 enabled INTEGER NOT NULL DEFAULT 1, triggered_at TEXT,
 created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS history (
 id INTEGER PRIMARY KEY AUTOINCREMENT, coin_id TEXT NOT NULL,
 name TEXT NOT NULL, symbol TEXT NOT NULL, price REAL NOT NULL,
 market_cap REAL, volume REAL, change_24h REAL, timestamp TEXT NOT NULL,
 provider TEXT NOT NULL, UNIQUE(coin_id, timestamp, provider)
);
CREATE INDEX IF NOT EXISTS idx_history_coin_time ON history(coin_id, timestamp);
"""
def connect(path):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with connect(path) as conn:
        conn.executescript(SCHEMA)
