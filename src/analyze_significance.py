import sqlite3
import pandas as pd
from pathlib import Path
from scipy import stats

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"

conn = sqlite3.connect(DB_PATH)

# Load excess returns
df = pd.read_sql_query("""
    SELECT
        Excess_Return_6M,
        Excess_Return_12M
    FROM trade_returns
""", conn)

conn.close()

# Test both investment horizons
for period in ["6M", "12M"]:

    column = f"Excess_Return_{period}"

    returns = df[column].dropna()

    # One-sample t-test against zero
    test = stats.ttest_1samp(returns, popmean=0)

    # Calculate confidence interval
    confidence_interval = stats.t.interval(
        0.95,
        df=len(returns) - 1,
        loc=returns.mean(),
        scale=stats.sem(returns)
    )

    print(f"\n{'=' * 50}")
    print(f"STATISTICAL TEST - {period}")
    print(f"{'=' * 50}")

    print("Number of trades:", len(returns))
    print(f"Mean excess return: {returns.mean():.2%}")
    print(f"Standard deviation: {returns.std():.2%}")
    print(f"95% Confidence Interval: "
          f"({confidence_interval[0]:.2%}, "
          f"{confidence_interval[1]:.2%})")

    print(f"T-statistic: {test.statistic:.4f}")
    print(f"P-value: {test.pvalue:.6f}")

    if test.pvalue < 0.05:
        print("Result: Statistically significant")
    else:
        print("Result: Not statistically significant")
