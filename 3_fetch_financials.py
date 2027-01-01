import sqlite3
import pandas as pd
import yfinance as yf

ticker = yf.Ticker("RELIANCE.NS")
info = ticker.info

metrics = {
    "Company": info.get("longName", "Reliance Industries"),
    "Sector": info.get("sector"),
    "Current_Price_INR": info.get("currentPrice"),
    "Trailing_PE": info.get("trailingPE"),
    "Price_to_Book": info.get("priceToBook"),
    "Free_Cash_Flow_INR": info.get("freeCashflow"),
    "Total_Debt_INR": info.get("totalDebt"),
    "Total_Cash_INR": info.get("totalCash"),
    "Shares_Outstanding": info.get("sharesOutstanding"),
}

cr_fields = {"Free_Cash_Flow_INR", "Total_Debt_INR", "Total_Cash_INR", "Shares_Outstanding"}
rows = []
for name, val in metrics.items():
    val_cr = round(val / 1e7, 2) if (name in cr_fields and isinstance(val, (int, float))) else "-"
    rows.append({"Metric": name, "Raw_Value": str(val), "In_Crores": str(val_cr)})

df_fin = pd.DataFrame(rows)

conn = sqlite3.connect("equity_data.db")
df_fin.to_sql("Financials", conn, if_exists="replace", index=False)
conn.close()

print(df_fin.to_string(index=False))
print("\nSaved to 'Financials' table in equity_data.db!")
