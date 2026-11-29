import sqlite3
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"
OUTPUT_DIR = PROJECT_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

# Individual trade data
trades = pd.read_sql_query("""
    SELECT *
    FROM trade_returns
""", conn)

trades.to_csv(
    OUTPUT_DIR / "dashboard_trades.csv",
    index=False
)

# Politician performance
politicians = pd.read_sql_query("""
    SELECT
        Politician,
        COUNT(*) AS Total_Trades,

        AVG(Stock_Return_6M) AS Avg_Stock_Return_6M,
        AVG(SPY_Return_6M) AS Avg_SPY_Return_6M,
        AVG(Excess_Return_6M) AS Avg_Excess_Return_6M,

        AVG(Stock_Return_12M) AS Avg_Stock_Return_12M,
        AVG(SPY_Return_12M) AS Avg_SPY_Return_12M,
        AVG(Excess_Return_12M) AS Avg_Excess_Return_12M,

        AVG(CASE WHEN Excess_Return_6M > 0
            THEN 1.0 ELSE 0.0 END) AS Win_Rate_6M,

        AVG(CASE WHEN Excess_Return_12M > 0
            THEN 1.0 ELSE 0.0 END) AS Win_Rate_12M

    FROM trade_returns

    WHERE Politician IS NOT NULL

    GROUP BY Politician
""", conn)

politicians.to_csv(
    OUTPUT_DIR / "dashboard_politicians.csv",
    index=False
)

# Overall performance summary 
summary = []

for period in ["6M", "12M"]:

    query = f"""
        SELECT
            COUNT(Excess_Return_{period}),
            AVG(Stock_Return_{period}),
            AVG(SPY_Return_{period}),
            AVG(Excess_Return_{period}),
            AVG(CASE WHEN Excess_Return_{period} > 0
                THEN 1.0 ELSE 0.0 END)
        FROM trade_returns
    """

    result = conn.execute(query).fetchone()

    summary.append({
        "Period": period,
        "Trades": result[0],
        "Avg_Stock_Return": result[1],
        "Avg_SPY_Return": result[2],
        "Avg_Excess_Return": result[3],
        "Win_Rate": result[4]
    })

summary = pd.DataFrame(summary)

summary.to_csv(
    OUTPUT_DIR / "dashboard_summary.csv",
    index=False
)

conn.close()

print("Dashboard files successfully exported!")
print("Files saved to:", OUTPUT_DIR)
print("\nExported files:")
print("dashboard_trades.csv")
print("dashboard_politicians.csv")
print("dashboard_summary.csv")
