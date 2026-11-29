
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "politician_trades.db"

conn = sqlite3.connect(DB_PATH)

df = pd.read_sql_query("""
    SELECT
        Politician,
        Excess_Return_6M,
        Excess_Return_12M
    FROM trade_returns
    WHERE Politician IS NOT NULL
""", conn)

conn.close()

rng = np.random.default_rng(42)

# Analyze both investment horizons
for period in ["6M", "12M"]:

    column = f"Excess_Return_{period}"

    data = df[["Politician", column]].dropna()

    # Group trades by politician
    grouped = data.groupby("Politician")[column].agg(
        ["sum", "count", "mean"]
    )

    # Overall average across individual trades
    trade_average = data[column].mean()

    # Average politician performance (equal weight)
    politician_average = grouped["mean"].mean()

    # Bootstrap by resampling entire politicians
    sums = grouped["sum"].to_numpy()
    counts = grouped["count"].to_numpy()

    bootstrap_results = []

    for _ in range(10000):

        sampled = rng.integers(
            0, len(grouped), size=len(grouped)
        )

        sampled_sum = sums[sampled].sum()
        sampled_count = counts[sampled].sum()

        bootstrap_results.append(
            sampled_sum / sampled_count
        )

    # 95% bootstrap confidence interval
    lower = np.percentile(bootstrap_results, 2.5)
    upper = np.percentile(bootstrap_results, 97.5)

    print(f"\n{'=' * 55}")
    print(f"ROBUSTNESS ANALYSIS - {period}")
    print(f"{'=' * 55}")

    print("Number of trades:", len(data))
    print("Number of politicians:", len(grouped))

    print(f"Trade-weighted average: {trade_average:.2%}")
    print(f"Equal-weighted politician average: "
          f"{politician_average:.2%}")

    print(f"95% Cluster Bootstrap CI: "
          f"({lower:.2%}, {upper:.2%})")

    if lower > 0 or upper < 0:
        print("Result: Confidence interval excludes zero")
    else:
        print("Result: Confidence interval includes zero")
