from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

st.set_page_config(
    page_title="Smart Equity Analyzer — RELIANCE.NS",
    page_icon="📈",
    layout="wide",
)

DATA_DIR = Path(__file__).resolve().parent / "powerbi_data"
SIGNAL_COLORS = {"BUY": "#16a34a", "HOLD": "#d97706", "SELL": "#dc2626"}


@st.cache_data(ttl=600)
def load_predictions() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "Predictions.csv")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    numeric_cols = [
        "Open", "High", "Low", "Close", "Volume",
        "Daily_Return", "MA_20", "MA_50", "Volatility_20",
        "Buy_Probability",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df.dropna(subset=["Date", "Close"]).sort_values("Date").reset_index(drop=True)


@st.cache_data(ttl=600)
def load_financials() -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / "Financials.csv")


pred_df = load_predictions()
fin_df = load_financials()

st.title("Smart Equity Analyzer — Reliance Industries (RELIANCE.NS)")
st.caption(
    "Automated pipeline using SQLite, Python (yfinance, scikit-learn), GitHub Actions, "
    "Excel DCF modelling, and Power BI. Educational project only — not investment advice."
)

# Sidebar filters
st.sidebar.header("Filters")
min_date = pred_df["Date"].min().date()
max_date = pred_df["Date"].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)
if not isinstance(date_range, (list, tuple)) or len(date_range) != 2:
    st.info("Select both a start date and an end date in the sidebar to view the dashboard.")
    st.stop()

signal_order = ["BUY", "HOLD", "SELL"]
available_signals = [s for s in signal_order if s in pred_df["Signal"].dropna().unique()]
extra_signals = sorted(set(pred_df["Signal"].dropna().unique()) - set(available_signals))
signal_options = available_signals + extra_signals

selected_signals = st.sidebar.multiselect(
    "Signal",
    options=signal_options,
    default=signal_options,
)

start_d, end_d = date_range
filtered = pred_df[
    (pred_df["Date"].dt.date >= start_d)
    & (pred_df["Date"].dt.date <= end_d)
    & (pred_df["Signal"].isin(selected_signals))
].copy()

if filtered.empty:
    st.warning("No rows match the selected filters. Adjust the date range or signal filter.")
    st.stop()

# KPI cards
latest_row = filtered.iloc[-1]
buy_share = (filtered["Signal"] == "BUY").mean() * 100
has_prob = "Buy_Probability" in filtered.columns and pd.notna(latest_row["Buy_Probability"])
base_dcf = 1017.54
implied_upside = (base_dcf / latest_row["Close"] - 1) * 100

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Latest Close", f"₹{latest_row['Close']:,.2f}", help=f"As of {latest_row['Date'].strftime('%Y-%m-%d')}")
col2.metric("Latest Signal", str(latest_row["Signal"]))
col3.metric(
    "Up-Day Probability",
    f"{latest_row['Buy_Probability'] * 100:.1f}%" if has_prob else "N/A",
    help="Random Forest probability of next-day close > today's close (≥55% BUY, ≤45% SELL, else HOLD).",
)
col4.metric("BUY Signal %", f"{buy_share:.2f}%")
col5.metric("Trading Days", f"{len(filtered):,}")

st.caption(
    f"Showing filtered data through **{latest_row['Date'].strftime('%Y-%m-%d')}** "
    f"({len(filtered):,} trading days)."
)

# Price, Moving Averages & Volume combo chart
fig_price = make_subplots(specs=[[{"secondary_y": True}]])
if "Volume" in filtered.columns:
    fig_price.add_trace(
        go.Bar(x=filtered["Date"], y=filtered["Volume"], name="Volume", opacity=0.3),
        secondary_y=False,
    )
fig_price.add_trace(
    go.Scatter(x=filtered["Date"], y=filtered["Close"], name="Close", mode="lines"),
    secondary_y=True,
)
if "MA_20" in filtered.columns:
    fig_price.add_trace(
        go.Scatter(x=filtered["Date"], y=filtered["MA_20"], name="MA 20", mode="lines"),
        secondary_y=True,
    )
if "MA_50" in filtered.columns:
    fig_price.add_trace(
        go.Scatter(x=filtered["Date"], y=filtered["MA_50"], name="MA 50", mode="lines"),
        secondary_y=True,
    )

fig_price.update_layout(
    title="Price, Moving Averages (20D/50D) & Volume",
    hovermode="x unified",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    height=420,
)
fig_price.update_yaxes(title_text="Volume", secondary_y=False)
fig_price.update_yaxes(title_text="Price (INR)", secondary_y=True)
st.plotly_chart(fig_price, width="stretch")

# Middle row: Up-Day Probability + Signal Distribution
mid_left, mid_right = st.columns([1.4, 1])

with mid_left:
    if "Buy_Probability" in filtered.columns:
        fig_prob = go.Figure()
        fig_prob.add_trace(
            go.Scatter(
                x=filtered["Date"],
                y=filtered["Buy_Probability"] * 100,
                name="Up-Day Prob (%)",
                mode="lines",
            )
        )
        fig_prob.add_hline(y=55, line_dash="dash", line_color="#16a34a", annotation_text="BUY ≥ 55%")
        fig_prob.add_hline(y=45, line_dash="dash", line_color="#dc2626", annotation_text="SELL ≤ 45%")
        fig_prob.update_layout(
            title="Model Up-Day Probability & Signal Thresholds",
            hovermode="x unified",
            yaxis_title="Probability (%)",
            yaxis_range=[0, 100],
            height=340,
        )
        st.plotly_chart(fig_prob, width="stretch")

with mid_right:
    counts = (
        filtered["Signal"]
        .value_counts()
        .reindex([s for s in signal_options if s in filtered["Signal"].unique()])
        .dropna()
    )
    pcts = counts / len(filtered) * 100
    fig_sig = go.Figure(
        go.Bar(
            x=counts.index,
            y=counts.values,
            marker_color=[SIGNAL_COLORS.get(s, "#64748b") for s in counts.index],
            text=[f"{int(c)} ({p:.1f}%)" for c, p in zip(counts.values, pcts.values)],
            textposition="outside",
        )
    )
    fig_sig.update_layout(
        title="Signal Distribution (Selected Range)",
        yaxis_title="Trading Days",
        yaxis_range=[0, max(counts.values) * 1.18],
        height=340,
        margin=dict(t=50, b=40),
    )
    st.plotly_chart(fig_sig, width="stretch")

# Bottom row: Volatility + Financials table
left, right = st.columns([1.15, 1])

with left:
    fig_vol = go.Figure()
    if "Volatility_20" in filtered.columns:
        fig_vol.add_trace(
            go.Scatter(
                x=filtered["Date"],
                y=filtered["Volatility_20"],
                name="20-Day Volatility",
                mode="lines",
            )
        )
    fig_vol.update_layout(
        title="20-Day Rolling Volatility",
        hovermode="x unified",
        yaxis_title="Volatility (Std Dev of Returns)",
        height=340,
    )
    st.plotly_chart(fig_vol, width="stretch")

with right:
    st.subheader("Key Financials (yfinance Snapshot)")
    st.dataframe(fin_df, width="stretch", hide_index=True)

st.divider()
st.subheader("Static Valuation Reference (Excel DCF Model)")
st.markdown(
    f"- **Base Case (10% g, 11% WACC, 5% tg):** ₹{base_dcf:,.2f} "
    f"(`{implied_upside:+.2f}%` vs. selected latest close)  \n"
    "- **Scenario Range (Bear / Base / Bull):** ₹554.52 / ₹1,017.54 / ₹2,096.50  \n"
    "- **Assumptions:** FY26 Base FCF ₹69,197 Cr; Q2 FY27 Net Debt ₹1,17,140 Cr "
    "(simplified equity bridge; see `Reliance_DCF_Model.xlsx` and `README.md`).  \n"
    "- **Note:** In-sample `predict_proba` scores on training rows tend toward sharper "
    "probabilities, leaving fewer days in the `HOLD` band (45%–55%)."
)