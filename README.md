# Smart Equity Analyzer: Automated Valuation, Risk Modelling & Portfolio Dashboard

An end-to-end automated equity research pipeline for **Reliance Industries Ltd. (`RELIANCE.NS`)** combining historical price ingestion (`yfinance`), local SQLite storage, probability-based machine learning signals (`scikit-learn`), a 5-year Excel DCF valuation model, an interactive Power BI dashboard, a Streamlit web app, and scheduled weekday updates via GitHub Actions.

> **Disclaimer:** Educational portfolio project only — not financial or investment advice.

**Live Web Dashboard:**

---

## Architecture & Pipeline

1. **`1_fetch_data.py`** — Downloads daily OHLCV history for `RELIANCE.NS` (`2023-01-01` to present) from `yfinance` and stores it in SQLite (`equity_data.db` → `StockPrices`).
2. **`2_analyze_and_predict.py`** — Computes `Daily_Return`, `MA_20`, `MA_50`, and `Volatility_20`, trains a chronologically split (80/20) **Random Forest Classifier** (`n_estimators=100`, `random_state=42`), and converts `predict_proba` up-day probability into a 3-class signal:
   - **`BUY`**: Up-day probability `>= 0.55`
   - **`HOLD`**: Up-day probability between `0.45` and `0.55`
   - **`SELL`**: Up-day probability `<= 0.45`
3. **`3_fetch_financials.py`** — Pulls a point-in-time snapshot of key fundamentals from `yfinance` into SQLite (`Financials`).
4. **`4_export_for_powerbi.py`** — Exports `Predictions` and `Financials` to CSVs under `powerbi_data/` for Power BI and Streamlit.
5. **`.github/workflows/daily_update.yml`** — Runs scripts 1–4 automatically every weekday around **4:37 PM IST** (`cron: "7 11 * * 1-5"`) and commits updated `equity_data.db` and `powerbi_data/` files back to `master`.
6. **`Reliance_DCF_Model.xlsx`** — Standalone 5-year DCF valuation with Bear/Base/Bull scenarios and WACC vs. terminal growth sensitivity matrices.
7. **`SmartEquityAnalyzer.pbix`** — Interactive Power BI `Command Center` dashboard with KPI cards (including `Latest Buy Probability`), dual-axis Price/MA/Volume chart, 20-day rolling volatility, `Financials` snapshot, and `Date` / `Signal` slicers.
8. **`streamlit_app.py`** — Browser-based interactive dashboard reading `powerbi_data/*.csv` with probability threshold charts and signal distribution breakdown.

---

## Latest Verified Snapshot (`2027-01-01` Close)

| Metric | Value |
| :--- | :--- |
| **Latest Close** | ₹1,230.70 |
| **ML Dataset Rows (`Predictions`)** | 938 trading days |
| **Out-of-Sample Test Accuracy (20% split)** | 54.79% |
| **Next-Day Up-Day Probability** | 45.0% |
| **Next-Day AI Signal** | `SELL` |
| **Historical Signal Breakdown** | `BUY`: 487 (51.92%) · `SELL`: 416 (44.35%) · `HOLD`: 35 (3.73%) |

### Excel DCF Valuation Summary (Static Fundamental Reference)

| Scenario | Intrinsic Value / Share | Implied vs. ₹1,230.70 |
| :--- | :--- | :--- |
| **Bear Case** | ₹554.52 | -54.94% |
| **Base Case** *(10% g, 11% WACC, 5% tg)* | **₹1,017.54** | **-17.32%** |
| **Bull Case** | ₹2,096.50 | +70.35% |

- **DCF Inputs:** FY26 Base FCF **₹69,197 Cr**; Q2 FY27 Net Debt **₹1,17,140 Cr** (simplified equity bridge).

---

## Notes & Limitations

- **Noisy short-term target:** Price-only next-day direction is inherently noisy; a ~54.79% chronological test score is meant strictly as a momentum/context overlay rather than a standalone trading signal.
- **In-sample probability concentration:** `predict_proba` scores the full dataset including the first 80% training split, where an unpruned Random Forest outputs sharper probabilities — leaving relatively fewer days in the `45%–55%` `HOLD` band (35 days / 3.73%).
- **Data source mismatch:** Yahoo Finance's `.info` snapshot (`Financials.csv`) reflects delayed/TTM/lease-inclusive estimates that differ from the reported annual/quarterly figures used in `Reliance_DCF_Model.xlsx`.
- **Static artifacts:** `Reliance_DCF_Model.xlsx`, this `README.md` snapshot, and `Screenshots/command_center.png` are updated manually; `equity_data.db` and `powerbi_data/` refresh automatically via GitHub Actions. The simplified DCF equity bridge omits minority interest, non-operating investments, and balance-sheet changes after Sep 30, 2026.

---

## Dashboard Preview

![Power BI Investment Command Center](Screenshots/command_center.png)