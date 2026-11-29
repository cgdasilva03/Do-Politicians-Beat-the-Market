
import pandas as pd
import sqlite3
from pathlib import Path

# Set up file paths

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"

PURCHASES_PATH = (
    PROJECT_DIR / "data" / "processed" / "stock_purchases.csv"
)

PRICES_PATH = (
    PROJECT_DIR / "data" / "processed" / "stock_prices.csv"
)


# Load CSV Files

purchases = pd.read_csv(PURCHASES_PATH)
prices = pd.read_csv(PRICES_PATH)

print("Stock purchases:", len(purchases))
print("Stock price records:", len(prices))

# Prepare data

# Standardize tickers
purchases["Ticker"] = purchases["Ticker"].str.strip().str.upper()
prices["Ticker"] = prices["Ticker"].str.strip().str.upper()

# Standardize dates
purchases["Transaction_Date"] = pd.to_datetime(
    purchases["Transaction_Date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")

prices["Date"] = pd.to_datetime(
    prices["Date"],
    errors="coerce"
).dt.strftime("%Y-%m-%d")


# Connect to SQLite

conn = sqlite3.connect(DB_PATH)

# Load Stock Purchases

purchases.to_sql(
    "stock_purchases",
    conn,
    if_exists="replace",
    index=False,
    chunksize=10000
)

# Load historical stock prices

prices.to_sql(
    "stock_prices",
    conn,
    if_exists="replace",
    index=False,
    chunksize=25000
)

# Create Indexes

print("\nCreating indexes...")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_purchases_ticker_date
ON stock_purchases (Ticker, Transaction_Date);
""")

conn.execute("""
CREATE INDEX IF NOT EXISTS idx_prices_ticker_date
ON stock_prices (Ticker, Date);
""")

conn.commit()

# Verify Database

purchase_count = conn.execute(
    "SELECT COUNT(*) FROM stock_purchases"
).fetchone()[0]

price_count = conn.execute(
    "SELECT COUNT(*) FROM stock_prices"
).fetchone()[0]

print("\n--- DATABASE SUMMARY ---")
print("Stock purchases:", purchase_count)
print("Stock price records:", price_count)

tables = conn.execute("""
SELECT name
FROM sqlite_master
WHERE type = 'table';
""").fetchall()

print("\nDatabase tables:")
for table in tables:
    print(table[0])

conn.close()

