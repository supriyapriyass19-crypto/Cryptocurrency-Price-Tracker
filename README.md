# Cryptocurrency Price Tracker — Premium Edition

A Flask + SQLite cryptocurrency analytics dashboard with a macOS / iOS Liquid Glass-inspired interface.

## Features
- Live market data from CoinGecko when reachable (optional API key via `.env`).
- Explicit synthetic demo mode backed by included 5,000-row CSV.
- Search, sort, market table, watchlist, portfolio entries, price-alert configuration.
- Historical snapshot logging to SQLite when live market data is available.
- CSV exports for watchlist, portfolio, alerts, and stored history.
- Direct download links for all three included 5,000-record CSV datasets.
- Responsive light/dark interface and automatic refresh.

## Data honesty
The three included CSV datasets are synthetic development fixtures:
1. `sample_market_5000_rows.csv` — 5,000 sample market rows.
2. `unique_crypto_assets_5000.csv` — 5,000 unique synthetic asset records; not verified real coins.
3. `historical_prices_5000_records.csv` — 5,000 simulated historical observations (10 demo assets × 500 daily points).

Demo values are labelled `SYNTHETIC_DEMO`. They are not real market quotes or verified historical prices. Live data is never silently replaced by demo values.

## Requirements
- Python 3.10+
- Internet access for live CoinGecko data (optional)
- Windows, macOS, or Linux

## Windows PowerShell setup
```powershell
cd Cryptocurrency_Price_Tracker_Premium
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python run.py
```
Open http://127.0.0.1:5000

## macOS / Linux setup
```bash
cd Cryptocurrency_Price_Tracker_Premium
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python run.py
```

## API key
Optional: add a CoinGecko Demo API key to `.env`:
`COINGECKO_API_KEY=your_key_here`

Do not commit `.env`. Without a key, the public endpoint may work subject to provider availability and limits.

## Demo mode
On the dashboard, use **Enable demo dataset** when live market data is unavailable. The page will visibly mark demo data.

## Database
SQLite database is created automatically at `data/crypto_tracker.db`.

## Tests
```bash
pytest -q
```

## CSV downloads
Use Data Export in the app or these routes:
- `/api/sample/sample_market_5000_rows.csv`
- `/api/sample/unique_crypto_assets_5000.csv`
- `/api/sample/historical_prices_5000_records.csv`
- `/api/export/watchlist`
- `/api/export/portfolio`
- `/api/export/history`
- `/api/export/alerts`

## Notes / limitations
- No exchange account connection or trading.
- Alerts are stored and can be enabled/disabled; background push delivery and email/SMS delivery are not implemented.
- Historical chart records are logged when the user triggers a live snapshot. The included 5,000 historical rows are synthetic fixtures.
- CoinGecko endpoint availability and limits depend on provider policy and network access.
- Selenium scraping is intentionally not enabled; use the provider API and respect its terms rather than scraping protected pages.
