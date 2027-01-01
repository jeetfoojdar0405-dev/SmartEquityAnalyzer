import yfinance as yf
import sqlite3
import pandas as pd

# 1. Define the stock (NS = National Stock Exchange of India)
ticker = "RELIANCE.NS"
print(f"Downloading data for {ticker}...")

# 2. Download historical data (2023 to 2026)
df = yf.download(ticker, start="2023-01-01", end="2026-12-31")

# Clean up the index so 'Date' is a normal column
df.reset_index(inplace=True)

# 3. Connect to (or create) a local SQLite database
conn = sqlite3.connect("equity_data.db")

# 4. Save the data into a SQL table named 'StockPrices'
df.to_sql("StockPrices", conn, if_exists="replace", index=False)
conn.close()

print("Success! Data saved to equity_data.db inside the StockPrices table.")
