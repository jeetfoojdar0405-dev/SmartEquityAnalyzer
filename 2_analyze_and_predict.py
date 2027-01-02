import sqlite3
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

# 1. Connect to your local SQLite database and read the data
conn = sqlite3.connect("equity_data.db")
df = pd.read_sql("SELECT * FROM StockPrices", conn)

# Note: yfinance sometimes saves column headers as tuples/strings like "('Close', 'RELIANCE.NS')"
# Let's clean column names automatically so the code always works smoothly
clean_cols = {}
for col in df.columns:
    for keyword in ["Date", "Open", "High", "Low", "Close", "Volume"]:
        if keyword in str(col):
            clean_cols[col] = keyword
df.rename(columns=clean_cols, inplace=True)

# Sort by date just to be sure
df["Date"] = pd.to_datetime(df["Date"])
df = df.sort_values("Date").reset_index(drop=True)

# 2. Feature Engineering (Technical Analysis Indicators)
# Calculate Daily Return (%)
df["Daily_Return"] = df["Close"].pct_change()

# Calculate 20-day and 50-day Moving Averages
df["MA_20"] = df["Close"].rolling(window=20).mean()
df["MA_50"] = df["Close"].rolling(window=50).mean()

# Calculate Volatility (20-day rolling standard deviation of returns)
df["Volatility_20"] = df["Daily_Return"].rolling(window=20).std()

# Create the Target variable: 1 if tomorrow's Close > today's Close (Buy), else 0 (Sell/Hold)
df["Target"] = (df["Close"].shift(-1) > df["Close"]).astype(int)

# Drop rows with empty (NaN) values created by moving averages
df_model = df.dropna().copy()

# 3. Prepare data for Machine Learning
features = ["Close", "Volume", "Daily_Return", "MA_20", "MA_50", "Volatility_20"]
X = df_model[features]
y = df_model["Target"]

# Split into Training data (first 80% of days) and Testing data (last 20% of days)
split = int(len(df_model) * 0.8)
X_train, X_test = X.iloc[:split], X.iloc[split:]
y_train, y_test = y.iloc[:split], y.iloc[split:]

# 4. Train the Random Forest Classifier
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Check accuracy on the test set (unseen recent data)
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"Model Accuracy on recent data: {accuracy * 100:.2f}%")

# Predict on the entire dataset so we can plot 3 signals in Power BI
df_model["ML_Prediction"] = model.predict(X)
df_model["Buy_Probability"] = model.predict_proba(X)[:, 1]

def assign_signal(prob):
    if prob >= 0.55:
        return "BUY"
    elif prob <= 0.45:
        return "SELL"
    else:
        return "HOLD"

df_model["Signal"] = df_model["Buy_Probability"].apply(assign_signal)

# 5. Save the enriched table back to SQLite for Power BI
df_model.to_sql("Predictions", conn, if_exists="replace", index=False)
conn.close()

# Show the latest signal and breakdown in the terminal
latest = df_model.iloc[-1]
print(f"\nLatest Date: {latest['Date'].date()}")
print(f"Latest Close Price: {latest['Close']:.2f}")
print(f"Up-Day Probability: {latest['Buy_Probability'] * 100:.1f}%")
print(f"AI Signal for Next Day: {latest['Signal']}")
print("\nSignal Counts:")
print(df_model["Signal"].value_counts())
print("\nSuccess! Enriched data saved to 'Predictions' table in equity_data.db.")
