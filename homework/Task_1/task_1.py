# ============================================================
#  ASSIGNMENT 1: Stock Price Collection + KPI Assessment
#  Run in Jupyter Notebook or as a .py script
# ============================================================

# --- 1. INSTALL (run once) ---
# !pip install yfinance pandas matplotlib statsmodels

import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from statsmodels.tsa.stattools import adfuller
import os
from datetime import datetime

# ============================================================
#  CONFIGURATION — 5 companies with different time windows
# ============================================================
COMPANIES = {
    "AAPL":  {"name": "Apple",     "start": "2020-01-01", "end": "2024-12-31"},
    "MSFT":  {"name": "Microsoft", "start": "2021-01-01", "end": "2024-12-31"},
    "GOOGL": {"name": "Google",    "start": "2022-01-01", "end": "2024-12-31"},
    "AMZN":  {"name": "Amazon",    "start": "2023-01-01", "end": "2024-12-31"},
    "TSLA":  {"name": "Tesla",     "start": "2019-01-01", "end": "2024-12-31"},
}

OUTPUT_DIR = "stock_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ============================================================
#  KPI FUNCTIONS
# ============================================================

def kpi_completeness(df, column="Close"):
    """% of non-missing values."""
    total = len(df)
    missing = df[column].isnull().sum()
    score = round((1 - missing / total) * 100, 2)
    return {"total_rows": total, "missing": int(missing), "completeness_%": score}


def kpi_accuracy(df, column="Close"):
    """
    Proxy for accuracy: flag values more than 3 std devs from the mean
    as potential outliers / data errors.
    """
    mean = df[column].mean()
    std  = df[column].std()
    outliers = df[(df[column] < mean - 3*std) | (df[column] > mean + 3*std)]
    score = round((1 - len(outliers) / len(df)) * 100, 2)
    return {
        "mean": round(mean, 2),
        "std": round(std, 2),
        "outlier_count": len(outliers),
        "accuracy_%": score
    }


def kpi_data_latency(df, date_col="Date"):
    """Time gap between first and last record, and age of latest record."""
    df_sorted = df.sort_values(date_col)
    first = df_sorted[date_col].iloc[0]
    last  = df_sorted[date_col].iloc[-1]
    age_days = (datetime.today() - pd.to_datetime(last)).days
    return {
        "first_date": str(first.date()),
        "last_date":  str(last.date()),
        "span_days":  (last - first).days,
        "age_days":   age_days          # how stale is the latest record?
    }


def kpi_consistency(df, column="Close"):
    """
    Check for:
    - Duplicate dates
    - Negative prices (impossible for stock data)
    - Zero prices
    """
    duplicates = df.duplicated(subset=["Date"]).sum()
    negatives  = (df[column] < 0).sum()
    zeros      = (df[column] == 0).sum()
    issues     = int(duplicates + negatives + zeros)
    score      = round((1 - issues / len(df)) * 100, 2)
    return {
        "duplicate_dates": int(duplicates),
        "negative_prices": int(negatives),
        "zero_prices":     int(zeros),
        "consistency_%":   score
    }


def kpi_error_rate(df, column="Close"):
    """
    Combined error rate: missing + outliers + consistency issues
    as a % of total rows.
    """
    missing   = df[column].isnull().sum()
    mean, std = df[column].mean(), df[column].std()
    outliers  = len(df[(df[column] < mean - 3*std) | (df[column] > mean + 3*std)])
    dupes     = df.duplicated(subset=["Date"]).sum()
    total_errors = int(missing + outliers + dupes)
    rate = round(total_errors / len(df) * 100, 2)
    return {"total_errors": total_errors, "error_rate_%": rate}


def assess_all_kpis(df, ticker):
    """Run all 5 KPIs and return a summary dict."""
    print(f"\n{'='*55}")
    print(f"  KPI ASSESSMENT — {ticker}")
    print(f"{'='*55}")

    c  = kpi_completeness(df)
    a  = kpi_accuracy(df)
    l  = kpi_data_latency(df)
    co = kpi_consistency(df)
    e  = kpi_error_rate(df)

    print(f"  Completeness : {c['completeness_%']}%  (missing rows: {c['missing']})")
    print(f"  Accuracy     : {a['accuracy_%']}%  (outliers: {a['outlier_count']})")
    print(f"  Data Latency : last={l['last_date']}  age={l['age_days']} days  span={l['span_days']} days")
    print(f"  Consistency  : {co['consistency_%']}%  (dupes: {co['duplicate_dates']}, negatives: {co['negative_prices']})")
    print(f"  Error Rate   : {e['error_rate_%']}%  ({e['total_errors']} total errors)")

    return {"ticker": ticker, **c, **a, **l, **co, **e}


# ============================================================
#  MAIN: FETCH, SAVE, ASSESS, PLOT
# ============================================================
all_kpis = []
dataframes = {}

for ticker, info in COMPANIES.items():
    print(f"\nDownloading {info['name']} ({ticker})...")

    stock = yf.Ticker(ticker)
    data  = stock.history(start=info["start"], end=info["end"], interval="1d")

    # Keep only Close price, reset index so Date is a column
    df = pd.DataFrame({"Date": data.index, "Close": data["Close"].values})
    df["Date"] = pd.to_datetime(df["Date"]).dt.tz_localize(None)  # remove timezone
    df.reset_index(drop=True, inplace=True)

    # Save CSV
    path = os.path.join(OUTPUT_DIR, f"{ticker}_close.csv")
    df.to_csv(path, index=False)
    print(f"  Saved → {path}  ({len(df)} rows)")

    dataframes[ticker] = df

    # KPI assessment
    kpis = assess_all_kpis(df, ticker)
    kpis["name"] = info["name"]
    all_kpis.append(kpis)

    # Stationarity check (ADF)
    clean = df["Close"].dropna()
    adf_result = adfuller(clean)
    print(f"  ADF Statistic: {round(adf_result[0], 4)}  p-value: {round(adf_result[1], 4)}")
    print(f"  Trend: {'Stationary (no trend)' if adf_result[1] < 0.05 else 'Non-stationary (has trend)'}")


# ============================================================
#  PLOT — all 5 companies on one chart
# ============================================================
fig, axes = plt.subplots(3, 2, figsize=(16, 12))
axes = axes.flatten()

colors = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"]

for i, (ticker, info) in enumerate(COMPANIES.items()):
    df = dataframes[ticker]
    ax = axes[i]
    ax.plot(df["Date"], df["Close"], color=colors[i], linewidth=1.2, label=ticker)
    ax.set_title(f"{info['name']} ({ticker})\n{info['start']} → {info['end']}", fontsize=11)
    ax.set_xlabel("Date")
    ax.set_ylabel("Close Price (USD)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=9)

# Hide the 6th empty subplot
axes[5].set_visible(False)

plt.suptitle("Stock Close Prices — 5 Companies", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(os.path.join(OUTPUT_DIR, "all_stocks_plot.png"), dpi=150)
plt.show()
print("\nPlot saved → stock_data/all_stocks_plot.png")


# ============================================================
#  GENERATE README.md  (for GitHub)
# ============================================================
kpi_df = pd.DataFrame(all_kpis)

readme_lines = [
    "# Stock Price Dataset — KPI Report\n",
    "## Overview\n",
    "This repository contains daily closing prices for **5 companies** over different time periods.\n",
    "All KPIs were computed with Python (`yfinance`, `pandas`, `statsmodels`).\n\n",
    "---\n",
    "## Datasets\n",
]

for item in COMPANIES.items():
    ticker, info = item
    readme_lines.append(f"- `{ticker}_close.csv` — {info['name']} ({info['start']} to {info['end']})\n")

readme_lines += [
    "\n---\n",
    "## KPI Definitions\n",
    "| KPI | Definition |\n",
    "|---|---|\n",
    "| **Completeness** | % of rows with non-missing Close price |\n",
    "| **Accuracy** | % of rows within 3 std devs of the mean (non-outlier) |\n",
    "| **Data Latency** | Age of the most recent record (days); total time span |\n",
    "| **Consistency** | % of rows free of duplicates, negative prices, or zeros |\n",
    "| **Error Rate** | % of rows with any error (missing + outlier + duplicate) |\n\n",
    "---\n",
    "## KPI Results\n\n",
    "| Ticker | Name | Completeness% | Accuracy% | Last Date | Age (days) | Span (days) | Consistency% | Error Rate% |\n",
    "|---|---|---|---|---|---|---|---|---|\n",
]

for kpis in all_kpis:
    readme_lines.append(
        f"| {kpis['ticker']} | {kpis['name']} "
        f"| {kpis['completeness_%']} "
        f"| {kpis['accuracy_%']} "
        f"| {kpis['last_date']} "
        f"| {kpis['age_days']} "
        f"| {kpis['span_days']} "
        f"| {kpis['consistency_%']} "
        f"| {kpis['error_rate_%']} |\n"
    )

readme_lines += [
    "\n---\n",
    "## Visualisation\n",
    "![All stocks](all_stocks_plot.png)\n\n",
    "---\n",
    f"*Generated on {datetime.today().strftime('%Y-%m-%d')} with Python + yfinance*\n",
]

readme_path = os.path.join(OUTPUT_DIR, "README.md")
with open(readme_path, "w") as f:
    f.writelines(readme_lines)

print(f"\nREADME.md saved → {readme_path}")
print("\nAll done! Upload the 'stock_data/' folder to GitHub.")