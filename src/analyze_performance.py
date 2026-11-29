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
        COUNT(*) AS Total_Trades,

        AVG({stock_column}) AS Avg_Stock_Return,

        AVG({spy_column}) AS Avg_SPY_Return,

        AVG({excess_column}) AS Avg_Excess_Return,

        AVG(
            CASE
                WHEN {excess_column} > 0 THEN 1.0
                ELSE 0.0
            END
        ) AS Percent_Outperforming

    FROM trade_returns

    WHERE {excess_column} IS NOT NULL;
    """

    result = conn.execute(query).fetchone()

    total = result[0]
    stock_return = result[1]
    spy_return = result[2]
    excess_return = result[3]
    outperform = result[4]

    print(f"\n--- {period} PERFORMANCE ---")

    print("Trades analyzed:", total)

    print(f"Average congressional stock return: {stock_return:.2%}")
    print(f"Average S&P 500 return:             {spy_return:.2%}")
    print(f"Average excess return:              {excess_return:.2%}")
    print(f"Percentage outperforming S&P 500:   {outperform:.2%}")

conn.close()