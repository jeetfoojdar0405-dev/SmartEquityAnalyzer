import os
import sqlite3
import pandas as pd

# 1. Create a folder named 'powerbi_data'
output_dir = "powerbi_data"
os.makedirs(output_dir, exist_ok=True)

# 2. Connect to your SQLite database
conn = sqlite3.connect("equity_data.db")

# 3. Check which tables exist inside equity_data.db
existing_tables = pd.read_sql(
    "SELECT name FROM sqlite_master WHERE type='table'", conn
)["name"].tolist()
print("Tables found:", existing_tables)

# 4. Export each table into a separate CSV file
for table in ["StockPrices", "Predictions", "Financials"]:
    if table not in existing_tables:
        print(f"Skipping '{table}' (not found)")
        continue

    df = pd.read_sql(f"SELECT * FROM {table}", conn)

    # Format the Date column cleanly for Power BI (if present)
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"]).dt.strftime("%Y-%m-%d")

    out_path = os.path.join(output_dir, f"{table}.csv")
    df.to_csv(out_path, index=False)
    print(f"Saved {out_path} ({len(df)} rows)")

conn.close()
print("\nAll done! Look for the 'powerbi_data' folder on the left.")
