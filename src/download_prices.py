import pandas as pd
import yfinance as yf
from pathlib import Path
import time

# Set up file paths
PROJECT_DIR = Path(__file__).resolve().parent.parent

INPUT_PATH = (
    PROJECT_DIR / "data" / "processed" / "stock_purchases.csv"
)

OUTPUT_PATH = (
    PROJECT_DIR / "data" / "processed" / "stock_prices.csv"
)

# Load stock purchases
stocks = pd.read_csv(INPUT_PATH)

# Get tickers
tickers = stocks["Ticker"].dropna().unique().tolist()

# Add SPY as the control
tickers.append("SPY")

tickers = sorted(set(tickers))

# Set date range
start_date = (
    pd.to_datetime(stocks["Transaction_Date"]).min()
    - pd.Timedelta(days=7)
).strftime("%Y-%m-%d")

# Download through today
end_date = (
    pd.Timestamp.today().normalize() + pd.Timedelta(days=1)
).strftime("%Y-%m-%d")

print("Start date:", start_date)
print("End date:", end_date)

# Download historical prices
price_data = []
successful = 0
failed = 0

for ticker in tickers:
    try:
        data = yf.download(
            ticker,
            start=start_date,
            end=end_date,
            auto_adjust=True,
            progress=False,
            threads=False
        )
        if data.empty:
            print("No data available:", ticker)
            failed += 1
            continue 

        # Handle different yfinance column formats
        close = data["Close"]

        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        volume = data["Volume"]

        if isinstance(volume, pd.DataFrame):
            volume = volume.iloc[:, 0]

        # Create a clean dataframe
        ticker_data = pd.DataFrame({
            "Ticker": ticker,
            "Date": data.index,
            "Adjusted_Close": close.values,
            "Volume": volume.values
        })

        price_data.append(ticker_data)

        successful += 1
        print(f"Downloaded: {ticker}")

    except Exception as e:
        failed += 1
        print(f"Failed: {ticker} - {e}")

    time.sleep(0.1)

# Combine and save price data
if price_data:
    prices = pd.concat(price_data, ignore_index=True)
    prices["Date"] = pd.to_datetime(prices["Date"])
    prices = prices.sort_values(
        ["Ticker", "Date"]
    )

    prices.to_csv(OUTPUT_PATH, index=False)

    print("\nPrice collection complete!")
    print("Successful downloads:", successful)
    print("Failed downloads:", failed)
    print("Total price records:", len(prices))
    print("Saved to:", OUTPUT_PATH)

else:
    print("\nNo price data was successfully downloaded.")
