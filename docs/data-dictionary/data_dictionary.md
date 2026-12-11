# Data Dictionary

## 1. Overview

This document describes the datasets stored in the Multi-Asset Market Risk & Portfolio Analytics Platform.

It defines the purpose, structure, data types, and business meaning of the columns maintained across the Bronze, Silver, and Gold layers of the Databricks lakehouse.

The project contains three data layers:

- **Bronze:** Ingested market and reference data.
- **Silver:** Standardized and validated datasets.
- **Gold:** Portfolio performance, asset contribution, sector performance, and risk analytics.

**Catalog:** `workspace`

## 2. Data Asset Summary

| Layer | Table | Description |
|---|---|---|
| Bronze | `market_data_bronze` | Historical market data |
| Bronze | `rbi_tbill_yields_bronze` | Monthly RBI Treasury Bill yields |
| Silver | `market_data_silver` | Standardized market data |
| Silver | `rbi_tbill_yields_silver` | Standardized RBI yield reference data |
| Gold | `asset_performance_gold` | Asset-level performance metrics |
| Gold | `sector_performance_gold` | Sector-level performance metrics |
| Gold | `asset_contribution_gold` | Asset contribution to portfolio profit or loss |
| Gold | `asset_risk_gold` | Asset-level risk comparison |
| Gold | `portfolio_risk_summary_gold` | Portfolio and benchmark risk summary |

All tables are stored in Delta format.

## 3. Bronze Layer

### 3.1 market_data_bronze

**Fully qualified name:** `workspace.market_risk_platform_bronze.market_data_bronze`

**Purpose:** Stores historical market data ingested through the Python market data pipeline and loaded from Parquet into Databricks.

**Data grain:** One instrument per trading date.

| Column | Data Type | Description |
|---|---|---|
| `trading_date` | TIMESTAMP_NTZ | Trading date associated with the market observation. |
| `adj_close` | DOUBLE | Adjusted closing price, including dividend adjustments. |
| `close` | DOUBLE | Closing price retrospectively adjusted for stock splits by Yahoo Finance and used for the project's market valuation methodology. |
| `dividends` | DOUBLE | Dividend amount associated with the instrument and observation date. |
| `high` | DOUBLE | Highest recorded trading price. |
| `low` | DOUBLE | Lowest recorded trading price. |
| `open` | DOUBLE | Opening trading price. |
| `stock_splits` | DOUBLE | Stock split information recorded for the instrument. |
| `volume` | LONG | Number of shares or units traded. |
| `ticker` | STRING | Instrument identifier from Yahoo Finance. |
| `source` | STRING | Origin of the market data. |
| `ingestion_timestamp` | TIMESTAMP | Timestamp when the data was ingested. |
| `run_id` | STRING | Identifier for the ingestion execution. |

### 3.2 rbi_tbill_yields_bronze

**Fully qualified name:** `workspace.market_risk_platform_bronze.rbi_tbill_yields_bronze`

**Purpose:** Stores monthly RBI Treasury Bill yield observations extracted from the reference document.

**Data grain:** One monthly observation for the selected maturity bucket.

| Column | Data Type | Description |
|---|---|---|
| `observation_month` | DATE | Month associated with the yield observation. |
| `fiscal_year` | STRING | RBI reference fiscal year. |
| `maturity_bucket` | STRING | Treasury Bill maturity category. |
| `annualized_yield_pct` | DOUBLE | Annualized yield expressed as a percentage. |
| `source` | STRING | Origin of the reference data. |
| `source_table` | STRING | Reference table from which the observation was extracted. |
| `source_file` | STRING | Source document or file name. |
| `ingestion_timestamp` | TIMESTAMP | Timestamp when the reference data was ingested. |

## 4. Silver Layer

### 4.1 market_data_silver

**Fully qualified name:** `workspace.market_risk_platform_silver.market_data_silver`

**Purpose:** Stores standardized and quality-checked historical market data prepared for portfolio calculations and downstream analytics.

**Data grain:** One instrument per trading date.

The table retains the market data fields from Bronze and adds processing and quality metadata.

| Column | Data Type | Description |
|---|---|---|
| `trading_date` | DATE | Standardized trading date. |
| `adj_close` | DOUBLE | Adjusted closing price. |
| `close` | DOUBLE | Closing price retrospectively adjusted for stock splits by Yahoo Finance and used for market valuation. |
| `dividends` | DOUBLE | Dividend amount associated with the observation. |
| `high` | DOUBLE | Highest trading price. |
| `low` | DOUBLE | Lowest trading price. |
| `open` | DOUBLE | Opening trading price. |
| `stock_splits` | DOUBLE | Stock split information. |
| `volume` | LONG | Trading volume. |
| `ticker` | STRING | Instrument identifier. |
| `source` | STRING | Original data source. |
| `ingestion_timestamp` | TIMESTAMP | Original ingestion timestamp. |
| `run_id` | STRING | Original ingestion run identifier. |
| `processed_timestamp` | TIMESTAMP | Timestamp when the record was processed into Silver. |
| `data_quality_status` | STRING | Quality status assigned during Silver processing. |

### 4.2 rbi_tbill_yields_silver

**Fully qualified name:** `workspace.market_risk_platform_silver.rbi_tbill_yields_silver`

**Purpose:** Stores standardized monthly RBI Treasury Bill yield observations for risk-free rate alignment and risk-adjusted portfolio calculations.

**Data grain:** One monthly observation for the selected maturity bucket.

| Column | Data Type | Description |
|---|---|---|
| `observation_month` | DATE | Month associated with the yield observation. |
| `fiscal_year` | STRING | RBI reference fiscal year. |
| `maturity_bucket` | STRING | Treasury Bill maturity category. |
| `annualized_yield_pct` | DOUBLE | Annualized yield percentage. |
| `source` | STRING | Original reference data source. |
| `source_table` | STRING | Source reference table. |
| `source_file` | STRING | Source document or file name. |
| `ingestion_timestamp` | TIMESTAMP | Original ingestion timestamp. |
| `rate_unit` | STRING | Unit in which the yield is represented. |
| `processing_timestamp` | TIMESTAMP | Timestamp when the reference data was processed into Silver. |

## 5. Gold Layer

Gold contains analytical datasets designed for portfolio performance evaluation and risk measurement.

### 5.1 asset_performance_gold

**Fully qualified name:** `workspace.market_risk_platform_gold.asset_performance_gold`

**Expected records:** 11

**Purpose:** Stores performance and risk metrics for individual portfolio holdings.

**Data grain:** One record per portfolio instrument.

| Column | Data Type | Description |
|---|---|---|
| `ticker` | STRING | Instrument identifier. |
| `asset_class` | STRING | Asset classification. |
| `sector` | STRING | Sector associated with the instrument. |
| `invested_amount` | DOUBLE | Initial amount invested in the instrument. |
| `valid_return_observations` | LONG | Number of valid daily return observations. |
| `total_return` | DOUBLE | Cumulative return over the analysis period. |
| `annualized_return` | DOUBLE | Annualized investment return. |
| `annualized_volatility` | DOUBLE | Annualized standard deviation of daily returns. |
| `value_at_risk_95` | DOUBLE | Loss-positive Value at Risk at 95% confidence. |
| `conditional_value_at_risk_95` | DOUBLE | Average loss beyond the 95% VaR threshold. |
| `maximum_drawdown` | DOUBLE | Largest peak-to-trough decline in the individual asset's value. |

### 5.2 sector_performance_gold

**Fully qualified name:** `workspace.market_risk_platform_gold.sector_performance_gold`

**Expected records:** 6

**Purpose:** Provides aggregated performance and risk metrics for the portfolio's sector and asset-class allocation groups.

**Data grain:** One record per portfolio sector or allocation group.

| Column | Data Type | Description |
|---|---|---|
| `sector` | STRING | Sector or allocation group identifier. |
| `sector_invested_amount` | DOUBLE | Initial capital allocated to the group. |
| `valid_return_observations` | LONG | Number of valid return observations. |
| `initial_sector_value` | DOUBLE | Initial value of the sector allocation. |
| `ending_sector_value` | DOUBLE | Ending value of the sector allocation. |
| `total_return` | DOUBLE | Cumulative sector return. |
| `annualized_return` | DOUBLE | Annualized sector return. |
| `annualized_volatility` | DOUBLE | Annualized sector return volatility. |
| `value_at_risk_95` | DOUBLE | Sector-level loss-positive VaR at 95% confidence. |
| `conditional_value_at_risk_95` | DOUBLE | Sector-level average loss beyond the VaR threshold. |
| `maximum_drawdown` | DOUBLE | Maximum sector-level peak-to-trough decline. |

### 5.3 asset_contribution_gold

**Fully qualified name:** `workspace.market_risk_platform_gold.asset_contribution_gold`

**Expected records:** 11

**Purpose:** Measures the contribution of individual holdings to overall portfolio profit or loss.

**Data grain:** One record per portfolio instrument.

| Column | Data Type | Description |
|---|---|---|
| `ticker` | STRING | Instrument identifier. |
| `asset_class` | STRING | Asset classification. |
| `sector` | STRING | Sector associated with the instrument. |
| `initial_holding_value` | DOUBLE | Initial market value of the holding. |
| `ending_market_value` | DOUBLE | Ending market value excluding dividend accrual. |
| `ending_dividend_accrual` | DOUBLE | Cumulative dividend cash accrued by the end of the analysis period. |
| `ending_total_value` | DOUBLE | Ending value including dividend accrual. |
| `profit_loss` | DOUBLE | Absolute profit or loss generated by the holding. |
| `profit_loss_percentage` | DOUBLE | Profit or loss expressed as a percentage of initial holding value. |
| `contribution_to_portfolio_profit_loss` | DOUBLE | Holding's contribution to total portfolio profit or loss. |

### 5.4 asset_risk_gold

**Fully qualified name:** `workspace.market_risk_platform_gold.asset_risk_gold`

**Expected records:** 11

**Purpose:** Provides a comparative view of individual instrument risk measures and risk classifications.

**Data grain:** One record per portfolio instrument.

| Column | Data Type | Description |
|---|---|---|
| `ticker` | STRING | Instrument identifier. |
| `asset_class` | STRING | Asset classification. |
| `sector` | STRING | Sector associated with the instrument. |
| `annualized_volatility` | DOUBLE | Annualized standard deviation of daily returns. |
| `value_at_risk_95` | DOUBLE | Loss-positive VaR at 95% confidence. |
| `conditional_value_at_risk_95` | DOUBLE | Average loss beyond the VaR threshold. |
| `maximum_drawdown` | DOUBLE | Maximum peak-to-trough decline. |
| `total_return` | DOUBLE | Cumulative return over the analysis period. |
| `volatility_category` | STRING | Volatility classification assigned to the instrument. |
| `drawdown_category` | STRING | Drawdown classification assigned to the instrument. |

### 5.5 portfolio_risk_summary_gold

**Fully qualified name:** `workspace.market_risk_platform_gold.portfolio_risk_summary_gold`

**Expected records:** 2

**Purpose:** Stores consolidated performance and risk measures for the simulated portfolio and the NIFTY 50 benchmark.

**Data grain:** One record per analytical entity: portfolio or benchmark.

| Column | Data Type | Description |
|---|---|---|
| `portfolio` | STRING | Identifier for the portfolio or benchmark being evaluated. |
| `total_return` | DOUBLE | Cumulative return over the analysis period. |
| `annualized_return` | DOUBLE | Annualized return. |
| `annualized_volatility` | DOUBLE | Annualized return volatility. |
| `var_95` | DOUBLE | Loss-positive Value at Risk at 95% confidence. |
| `cvar_95` | DOUBLE | Conditional Value at Risk at 95% confidence. |
| `maximum_drawdown` | DOUBLE | Maximum peak-to-trough decline. |
| `valid_daily_returns` | LONG | Number of valid daily return observations. |
| `risk_adjusted_observations` | LONG | Number of observations eligible for risk-adjusted calculations. |
| `annualized_mean_excess_return` | DOUBLE | Annualized mean return in excess of the risk-free rate. |
| `annualized_excess_volatility` | DOUBLE | Annualized volatility of excess returns. |
| `annualized_downside_deviation` | DOUBLE | Annualized downside deviation of excess returns. |
| `sharpe_ratio` | DOUBLE | Annualized mean excess return divided by annualized excess return volatility. |
| `sortino_ratio` | DOUBLE | Annualized mean excess return divided by annualized downside deviation. |

## 6. Data Types and Nullability

The documented data types reflect the Unity Catalog schemas retrieved from the project environment.

All columns are reported as nullable in the catalog metadata.

This describes the declared table schema, not necessarily the business-level validation rules. The ingestion and transformation pipeline applies additional quality checks for required fields, duplicate keys, valid prices, and other constraints.

## 7. Key Data Definitions

| Term | Definition |
|---|---|
| Trading Date | Date on which an instrument's market observation is recorded. |
| Ticker | Market identifier for an instrument. |
| Adjusted Close | Closing price adjusted for distributions and corporate actions by the data provider. |
| Total Return | Cumulative investment return over the selected analysis period. |
| Annualized Return | Return expressed on an annualized basis. |
| Annualized Volatility | Standard deviation of daily returns scaled by the square root of 252. |
| VaR 95 | Negative of the fifth percentile of daily returns, expressed as a positive loss threshold. |
| CVaR 95 | Average loss among observations beyond the VaR threshold. |
| Maximum Drawdown | Largest decline from a running peak in portfolio value. |
| Risk-Free Rate | RBI 15–91 day Treasury Bill yield proxy used for excess return calculations. |
| Excess Return | Portfolio or benchmark return less the corresponding risk-free return. |
| Sharpe Ratio | Risk-adjusted return measured using excess return volatility. |
| Sortino Ratio | Risk-adjusted return measured using downside deviation. |
| Dividend Accrual | Dividend cash accumulated without reinvestment. |
| Data Quality Status | Processing status assigned to market observations during Silver transformation. |

## 8. Data Quality Considerations

The data dictionary should be interpreted alongside the project's validation and methodology rules.

Important considerations include:

- Missing Gold ETF observations are carried forward for valuation only and flagged as `STALE_CARRIED`.
- Missing NIFTY 50 observations are preserved as missing benchmark prices rather than being forward-filled.
- Dividend cash accrual is accounted for separately from market value.
- Monthly Treasury Bill yields become effective from the following month when aligned with daily observations.
- Portfolio and benchmark metrics use the same analysis period and defined return methodology.

These rules are important for interpreting the analytical datasets correctly.

## 9. Related Documentation

- [Project README](../../README.md)
- [System Architecture](../architecture/architecture.md)