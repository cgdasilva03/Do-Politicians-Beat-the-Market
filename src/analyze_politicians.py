import sqlite3
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"

conn = sqlite3.connect(DB_PATH)

# Analyze both investment horizons
for period in ["6M", "12M"]:

    stock_column = f"Stock_Return_{period}"
    spy_column = f"SPY_Return_{period}"
    excess_column = f"Excess_Return_{period}"

    query = f"""
    SELECT
        Politician,
        COUNT(*) AS Number_of_Trades,
        AVG({stock_column}) AS Avg_Stock_Return,
        AVG({spy_column}) AS Avg_SPY_Return,
        AVG({excess_column}) AS Avg_Excess_Return,
        AVG(
            CASE WHEN {excess_column} > 0
            THEN 1.0 ELSE 0.0 END
        ) AS Win_Rate

    FROM trade_returns

    WHERE {excess_column} IS NOT NULL

    GROUP BY Politician

    HAVING COUNT(*) >= 10
    """

    results = conn.execute(query + """
        ORDER BY Avg_Excess_Return DESC
        LIMIT 10;
    """).fetchall()

    print(f"\n{'=' * 65}")
    print(f"TOP 10 POLITICIANS - {period}")
    print(f"{'=' * 65}")

    for row in results:
        politician, trades, stock, spy, excess, win_rate = row

        print(f"\n{politician}")
        print(f"  Trades: {trades}")
        print(f"  Average stock return: {stock:.2%}")
        print(f"  Average SPY return:   {spy:.2%}")
        print(f"  Average excess:       {excess:.2%}")
        print(f"  Win rate:             {win_rate:.2%}")

    results = conn.execute(query + """
        ORDER BY Avg_Excess_Return ASC
        LIMIT 10;
    """).fetchall()

    print(f"\n{'=' * 65}")
    print(f"BOTTOM 10 POLITICIANS - {period}")
    print(f"{'=' * 65}")

    for row in results:
        politician, trades, stock, spy, excess, win_rate = row

        print(f"\n{politician}")
        print(f"  Trades: {trades}")
        print(f"  Average stock return: {stock:.2%}")
        print(f"  Average SPY return:   {spy:.2%}")
        print(f"  Average excess:       {excess:.2%}")
        print(f"  Win rate:             {win_rate:.2%}")

conn.close()