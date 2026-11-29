import sqlite3
from pathlib import Path

# Connect to database

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"

conn = sqlite3.connect(DB_PATH)

# Create return calculations

conn.execute("DROP TABLE IF EXISTS trade_returns;")

query = """
CREATE TABLE trade_returns AS

WITH base AS (

    SELECT
        sp.*,

        -- Find the first available stock price
        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = sp.Ticker
              AND p.Date >= sp.Transaction_Date
            ORDER BY p.Date
            LIMIT 1
        ) AS Entry_Date

    FROM stock_purchases AS sp
),

entry_prices AS (

    SELECT
        b.*,
        p.Adjusted_Close AS Entry_Price

    FROM base AS b

    LEFT JOIN stock_prices AS p
        ON b.Ticker = p.Ticker
        AND b.Entry_Date = p.Date
),

entry_benchmark AS (

    SELECT
        e.*,

        -- Find SPY entry price date
        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = 'SPY'
              AND p.Date >= e.Entry_Date
            ORDER BY p.Date
            LIMIT 1
        ) AS SPY_Entry_Date

    FROM entry_prices AS e
),

horizons AS (

    SELECT
        e.*,

        -- Stock exit dates
        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = e.Ticker
              AND p.Date >= date(e.Entry_Date, '+6 months', 'floor')
            ORDER BY p.Date
            LIMIT 1
        ) AS Stock_Date_6M,

        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = e.Ticker
              AND p.Date >= date(e.Entry_Date, '+12 months', 'floor')
            ORDER BY p.Date
            LIMIT 1
        ) AS Stock_Date_12M,

        -- SPY exit dates
        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = 'SPY'
              AND p.Date >= date(e.Entry_Date, '+6 months', 'floor')
            ORDER BY p.Date
            LIMIT 1
        ) AS SPY_Date_6M,

        (
            SELECT p.Date
            FROM stock_prices AS p
            WHERE p.Ticker = 'SPY'
              AND p.Date >= date(e.Entry_Date, '+12 months', 'floor')
            ORDER BY p.Date
            LIMIT 1
        ) AS SPY_Date_12M

    FROM entry_benchmark AS e
)

SELECT
    h.*,

    -- Purchase-date SPY price
    spy_entry.Adjusted_Close AS SPY_Entry_Price,

    -- Future stock prices
    stock_6m.Adjusted_Close AS Stock_Price_6M,
    stock_12m.Adjusted_Close AS Stock_Price_12M,

    -- Future SPY prices
    spy_6m.Adjusted_Close AS SPY_Price_6M,
    spy_12m.Adjusted_Close AS SPY_Price_12M,

    -- Stock returns
    CASE
        WHEN h.Entry_Price > 0
         AND stock_6m.Adjusted_Close IS NOT NULL
        THEN stock_6m.Adjusted_Close / h.Entry_Price - 1
    END AS Stock_Return_6M,

    CASE
        WHEN h.Entry_Price > 0
         AND stock_12m.Adjusted_Close IS NOT NULL
        THEN stock_12m.Adjusted_Close / h.Entry_Price - 1
    END AS Stock_Return_12M,

    -- SPY returns
    CASE
        WHEN spy_entry.Adjusted_Close > 0
         AND spy_6m.Adjusted_Close IS NOT NULL
        THEN spy_6m.Adjusted_Close / spy_entry.Adjusted_Close - 1
    END AS SPY_Return_6M,

    CASE
        WHEN spy_entry.Adjusted_Close > 0
         AND spy_12m.Adjusted_Close IS NOT NULL
        THEN spy_12m.Adjusted_Close / spy_entry.Adjusted_Close - 1
    END AS SPY_Return_12M,

    -- Excess returns compared with SPY
    CASE
        WHEN h.Entry_Price > 0
         AND stock_6m.Adjusted_Close IS NOT NULL
         AND spy_entry.Adjusted_Close > 0
         AND spy_6m.Adjusted_Close IS NOT NULL
        THEN
            (stock_6m.Adjusted_Close / h.Entry_Price - 1)
            -
            (spy_6m.Adjusted_Close / spy_entry.Adjusted_Close - 1)
    END AS Excess_Return_6M,

    CASE
        WHEN h.Entry_Price > 0
         AND stock_12m.Adjusted_Close IS NOT NULL
         AND spy_entry.Adjusted_Close > 0
         AND spy_12m.Adjusted_Close IS NOT NULL
        THEN
            (stock_12m.Adjusted_Close / h.Entry_Price - 1)
            -
            (spy_12m.Adjusted_Close / spy_entry.Adjusted_Close - 1)
    END AS Excess_Return_12M

FROM horizons AS h

LEFT JOIN stock_prices AS spy_entry
    ON spy_entry.Ticker = 'SPY'
    AND spy_entry.Date = h.SPY_Entry_Date

LEFT JOIN stock_prices AS stock_6m
    ON stock_6m.Ticker = h.Ticker
    AND stock_6m.Date = h.Stock_Date_6M

LEFT JOIN stock_prices AS stock_12m
    ON stock_12m.Ticker = h.Ticker
    AND stock_12m.Date = h.Stock_Date_12M

LEFT JOIN stock_prices AS spy_6m
    ON spy_6m.Ticker = 'SPY'
    AND spy_6m.Date = h.SPY_Date_6M

LEFT JOIN stock_prices AS spy_12m
    ON spy_12m.Ticker = 'SPY'
    AND spy_12m.Date = h.SPY_Date_12M;
"""

conn.execute(query)
conn.commit()

# Check results

print("--- RETURN CALCULATION RESULTS ---")

total = conn.execute("""
SELECT COUNT(*) FROM trade_returns;
""").fetchone()[0]

six_month = conn.execute("""
SELECT COUNT(*) FROM trade_returns
WHERE Stock_Return_6M IS NOT NULL;
""").fetchone()[0]

twelve_month = conn.execute("""
SELECT COUNT(*) FROM trade_returns
WHERE Stock_Return_12M IS NOT NULL;
""").fetchone()[0]

print("Total purchases:", total)
print("Purchases with 6-month returns:", six_month)
print("Purchases with 12-month returns:", twelve_month)

# Display sample results
print("\n--- SAMPLE RETURNS ---")

results = conn.execute("""
SELECT
    Politician,
    Ticker,
    Entry_Date,
    Entry_Price,
    Stock_Return_6M,
    SPY_Return_6M,
    Excess_Return_6M,
    Stock_Return_12M,
    SPY_Return_12M,
    Excess_Return_12M

FROM trade_returns

LIMIT 10;
""").fetchall()

for row in results:
    print(row)

conn.close()


