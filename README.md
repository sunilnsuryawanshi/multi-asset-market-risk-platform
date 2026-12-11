# Multi-Asset Market Risk & Portfolio Analytics Platform

**An end-to-end data engineering and quantitative analytics platform for evaluating multi-asset portfolio performance and market risk.**

## Overview

The Multi-Asset Market Risk & Portfolio Analytics Platform is a financial data engineering and analytics project designed to simulate and evaluate an institutional investment portfolio of ₹1 Crore across Indian equities, Gold ETFs, and the NIFTY 50 benchmark.

The platform processes five years of historical market data to evaluate portfolio performance, measure investment risk, understand asset and sector contributions, and compare risk-adjusted returns against a broad market benchmark.

It combines Python-based market data ingestion, a Parquet-based data exchange layer, and a Databricks lakehouse architecture to build a structured and reusable foundation for financial analytics.

The project brings together concepts from data engineering, financial analytics, portfolio management, and quantitative risk measurement.

## Business Problem

Investment performance cannot be evaluated through returns alone. A portfolio may generate attractive returns while also exposing investors to significant volatility, concentration, and downside risk.

For institutional investors and portfolio risk teams, understanding the relationship between investment performance and the risks undertaken is essential for evaluating portfolio quality.

This project addresses the following business questions:

- How has a diversified multi-asset portfolio performed over a five-year investment horizon?
- Which assets and sectors have contributed most to portfolio returns?
- How does portfolio volatility compare with the NIFTY 50 benchmark?
- What is the portfolio's exposure to downside risk and potential losses?
- How deep and prolonged have portfolio drawdowns been?
- Has the portfolio generated sufficient returns relative to the risk-free rate?
- Does the portfolio demonstrate better risk-adjusted performance than the benchmark?

## Project Objectives

The primary objectives are to:

1. Develop a reliable historical market data ingestion and processing pipeline.
2. Establish a structured lakehouse architecture for financial market data.
3. Simulate a diversified investment portfolio with a defined capital allocation strategy.
4. Evaluate asset-level and sector-level performance.
5. Measure portfolio risk using established quantitative risk metrics.
6. Compare portfolio performance and risk against the NIFTY 50.
7. Integrate RBI Treasury Bill yields as a proxy for the risk-free rate.
8. Produce structured analytical datasets suitable for downstream financial reporting.

## Portfolio Configuration

The platform simulates an initial investment capital of **₹1 Crore**, allocated across five equity sectors and a Gold ETF.

| Asset Class / Sector | Allocation |
|---|---:|
| Banking | 20% |
| Information Technology | 15% |
| Pharma | 15% |
| Energy | 15% |
| Automobile | 15% |
| Gold ETF | 20% |
| **Total** | **100%** |

### Investment Universe

The simulated portfolio contains 11 holdings:

- **Banking:** HDFCBANK, ICICIBANK
- **Information Technology:** TCS, INFY
- **Pharma:** SUNPHARMA, DRREDDY
- **Energy:** RELIANCE, ONGC
- **Automobile:** MARUTI, M&M
- **Gold ETF:** GOLDBEES

The NIFTY 50 serves as the market benchmark and is evaluated separately from the portfolio holdings.

### Investment Assumptions

| Parameter | Configuration |
|---|---|
| Initial capital | ₹1 Crore |
| Historical period | April 2021 – March 2026 |
| Investment strategy | Buy and hold |
| Portfolio rebalancing | None |
| Leverage | Not used |
| Short selling | Not used |
| Share allocation | Whole shares |
| Residual cash | Retained in the portfolio |
| Dividend treatment | Accumulated as cash, not reinvested |
| Benchmark | NIFTY 50 |

## Key Analytical Capabilities

### 1. Market Data Engineering

Builds a historical market data pipeline that collects, standardizes, validates, and stores market information for the selected investment universe.

### 2. Portfolio Performance Analytics

Evaluates overall portfolio performance and identifies how individual holdings and sectors contribute to investment returns.

### 3. Market Risk Measurement

Measures portfolio risk and downside exposure through quantitative financial metrics.

### 4. Benchmark Comparison

Compares portfolio performance, volatility, drawdowns, and risk-adjusted returns against the NIFTY 50.

### 5. Risk-Adjusted Performance Analysis

Incorporates RBI 15–91 day Treasury Bill yields as a risk-free rate proxy to calculate risk-adjusted performance measures.

## Analytical Methodology

The platform uses established financial and quantitative methods to evaluate portfolio performance and risk.

| Metric | Purpose |
|---|---|
| Total Return | Measures cumulative portfolio performance |
| Annualized Return | Measures annualized investment growth |
| Annualized Volatility | Measures variability in daily returns |
| Value at Risk (VaR) | Estimates a loss threshold at a selected confidence level |
| Conditional Value at Risk (CVaR) | Measures the average loss beyond the VaR threshold |
| Maximum Drawdown | Measures the largest peak-to-trough portfolio decline |
| Sharpe Ratio | Evaluates annualized excess return relative to annualized excess return volatility |
| Sortino Ratio | Evaluates annualized excess return relative to annualized downside deviation |
| Asset Contribution | Measures individual asset contributions to portfolio performance |
| Sector Performance | Evaluates returns across portfolio sectors |

The methodology also accounts for corporate actions, dividend cash accrual, residual cash, missing observations, and the alignment of risk-free rates with daily market dates.

## Data Engineering Architecture

The platform follows a **hybrid ETL/ELT approach**, with ELT-oriented transformations inside a Databricks Medallion Architecture.

The market data pipeline begins with historical data extraction from Yahoo Finance using Python. Extracted and validated records are persisted locally in Parquet format, transferred to Databricks, and loaded into the Bronze layer.

The data then progresses through Silver and Gold layers, where it is standardized, validated, transformed, and prepared for financial analytics.

### High-Level Data Flow

```text
Yahoo Finance
      |
      v
Python Market Data Ingestion
      |
      v
Data Standardization & Validation
      |
      v
Local Parquet Storage
      |
      v
Databricks Unity Catalog Volume
      |
      v
Bronze Layer
      |
      v
Silver Layer
      |
      v
Gold Analytics Layer
      |
      v
Portfolio & Market Risk Analytics
```

RBI Treasury Bill reference data follows a separate ingestion path and is integrated into the analytical pipeline for risk-adjusted performance calculations.

### Medallion Architecture

- **Bronze:** Preserves ingested market and reference data in Delta format.
- **Silver:** Contains standardized and validated datasets.
- **Gold:** Contains analytical datasets for asset performance, sector performance, portfolio contribution, and risk measurement.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Market Data Extraction | yfinance |
| Data Storage | Parquet |
| Data Engineering | Databricks, PySpark |
| Lakehouse Storage | Delta Lake |
| Data Organization | Unity Catalog |
| Testing | pytest |
| Environment Management | uv |
| Version Control | Git and GitHub |

## Selected Analytical Findings

The completed historical simulation produced the following results:

| Performance Metric | Portfolio | NIFTY 50 |
|---|---:|---:|
| Total Return | 117.91% | 50.04% |
| Annualized Return | 17.27% | 8.65% |
| Annualized Volatility | 11.77% | 13.77% |
| Maximum Drawdown | -12.89% | -17.23% |
| Sharpe Ratio | 0.97 | 0.31 |
| Sortino Ratio | 1.37 | 0.43 |

These results indicate that, under the defined historical simulation assumptions, the portfolio delivered higher returns with lower measured volatility and drawdown than the NIFTY 50 benchmark.

The results are specific to the selected instruments, historical period, portfolio construction, and calculation methodology. They should not be interpreted as evidence of guaranteed future outperformance.

## Project Scope and Future Development

### Completed

- Historical market data ingestion and validation.
- Local Parquet-based data persistence.
- Databricks Bronze, Silver, and Gold data processing.
- RBI Treasury Bill reference data integration.
- Portfolio performance and risk calculations.
- Asset, sector, and benchmark analytics.
- Automated Python tests and Databricks pipeline validation.

### Planned Enhancements

- Power BI dashboards for portfolio performance and risk monitoring.
- Additional risk and scenario analysis.
- Further pipeline execution automation.

## Project Documentation

Detailed technical documentation is maintained separately:

- Architecture and data flow
- Data dictionary and analytical datasets
- Project design decisions and methodology

## Disclaimer

This project is developed for educational, analytical, and portfolio demonstration purposes. It uses historical market data and a simulated investment portfolio. The results do not represent actual investment performance and should not be considered investment advice or a recommendation to buy or sell financial securities.