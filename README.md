# Smart Equity Analyzer: Automated Valuation, Risk Modelling & Portfolio Dashboard

An end-to-end equity analysis pipeline combining **SQL (SQLite)**, **Python (pandas, yfinance, scikit-learn)**, **Excel DCF Modelling**, and **Power BI** to analyze **Reliance Industries Ltd. (`RELIANCE.NS`)**.

> **Disclaimer:** Educational portfolio project only — not investment advice.

## Pipeline Overview
1. **Data Ingestion (`1_fetch_data.py`, `3_fetch_financials.py`)**: Downloads daily OHLCV history (`2023–2026`) and fundamental metrics via `yfinance` into SQLite (`equity_data.db`).
2. **Feature Engineering & ML (`2_analyze_and_predict.py`)**: Computes `Daily_Return`, `MA_20`, `MA_50`, and `Volatility_20`, then trains a time-split Random Forest Classifier (`n_estimators=100`, 80/20 split) to predict next-day price direction.
3. **Fundamental Valuation (`Reliance_DCF_Model.xlsx`)**: 5-year Discounted Cash Flow model with WACC vs. Terminal Growth sensitivity matrices and Bear/Base/Bull scenarios.
4. **Export & Visualization (`4_export_for_powerbi.py` + `SmartEquityAnalyzer.pbix`)**: Exports SQLite tables to CSV (`powerbi_data/`) and builds an interactive Power BI dashboard from `Predictions.csv` and `Financials.csv` with DAX KPIs and `Date` / `Signal` slicers.

## Key Results (as of `2026-12-30` Close)
| Metric | Value |
| :--- | :--- |
| `StockPrices` / `Predictions` Rows | `985` / `936` |
| Latest Close Price (`RELIANCE.NS`) | `₹1,220.70` |
| Random Forest Test Accuracy | `53.19%` |
| Historical `BUY` Signal Share | `53.85%` |
| Next-Day ML Signal | `HOLD/SELL` |
| DCF Intrinsic Value (Base Case: 10% g, 11% WACC, 5% tg) | `₹1,017.54` (`-16.6%` vs. market) |
| Scenario Range (Bear / Base / Bull) | `₹554.52` / `₹1,017.54` / `₹2,096.50` |

## Notes & Limitations
- Base FCF (`₹69,197 Cr`) uses FY26 consolidated CFO minus cash-flow-statement CapEx; net debt (`₹1,17,140 Cr`) uses Q2 FY27 reported debt and cash.
- `yfinance` `.info` snapshot values shown in the Power BI `Financials` table (`Current_Price_INR: 1219.6`, `Free_Cash_Flow_INR: 11866.13 Cr`, `Total_Debt_INR: 502049.01 Cr`) differ from the `2026-12-30` close (`₹1,220.70`) and annual-report DCF inputs due to differing feed timestamps and definitions.
- Simplified equity bridge omits minority interest, non-operating investments, and balance-sheet changes after Sep 30, 2026.

## Dashboard Preview
![Power BI Investment Command Center](screenshots/command_center.png)

