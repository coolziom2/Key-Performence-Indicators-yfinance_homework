# Stock Price Dataset — KPI Report
## Overview
This repository contains daily closing prices for **5 companies** over different time periods.
All KPIs were computed with Python (`yfinance`, `pandas`, `statsmodels`).

---
## Datasets
- `AAPL_close.csv` — Apple (2020-01-01 to 2024-12-31)
- `MSFT_close.csv` — Microsoft (2021-01-01 to 2024-12-31)
- `GOOGL_close.csv` — Google (2022-01-01 to 2024-12-31)
- `AMZN_close.csv` — Amazon (2023-01-01 to 2024-12-31)
- `TSLA_close.csv` — Tesla (2019-01-01 to 2024-12-31)

---
## KPI Definitions
| KPI | Definition |
|---|---|
| **Completeness** | % of rows with non-missing Close price |
| **Accuracy** | % of rows within 3 std devs of the mean (non-outlier) |
| **Data Latency** | Age of the most recent record (days); total time span |
| **Consistency** | % of rows free of duplicates, negative prices, or zeros |
| **Error Rate** | % of rows with any error (missing + outlier + duplicate) |

---
## KPI Results

| Ticker | Name | Completeness% | Accuracy% | Last Date | Age (days) | Span (days) | Consistency% | Error Rate% |
|---|---|---|---|---|---|---|---|---|
| AAPL | Apple | 100.0 | 100.0 | 2024-12-30 | 473 | 1824 | 100.0 | 0.0 |
| MSFT | Microsoft | 100.0 | 100.0 | 2024-12-30 | 473 | 1456 | 100.0 | 0.0 |
| GOOGL | Google | 100.0 | 100.0 | 2024-12-30 | 473 | 1092 | 100.0 | 0.0 |
| AMZN | Amazon | 100.0 | 100.0 | 2024-12-30 | 473 | 727 | 100.0 | 0.0 |
| TSLA | Tesla | 100.0 | 100.0 | 2024-12-30 | 473 | 2189 | 100.0 | 0.0 |

---
## Visualisation
![All stocks](all_stocks_plot.png)

---
*Generated on 2026-04-17 with Python + yfinance*
