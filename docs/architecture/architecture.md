# System Architecture

## 1. Architecture Overview

The Multi-Asset Market Risk & Portfolio Analytics Platform follows a hybrid ETL/ELT data engineering approach built around a Databricks Medallion Architecture.

The system separates market data extraction and initial validation from data transformation and analytical processing inside Databricks.

Python handles historical market data extraction, standardization, validation, and local persistence. Databricks provides the lakehouse environment for data ingestion, transformation, quality checks, and analytical data preparation.

The architecture consists of three primary components:

1. **Python ingestion layer:** Extracts and prepares historical market data.
2. **Local file storage and transfer layer:** Uses Parquet files as the data exchange format between Python and Databricks.
3. **Databricks lakehouse layer:** Processes data through Bronze, Silver, and Gold layers.

A separate RBI reference data pipeline supplies risk-free rate information to the portfolio analytics process.

## 2. High-Level Architecture

```text
                   MARKET DATA SOURCE
                    Yahoo Finance
                         |
                         v
               Python Ingestion Pipeline
                         |
                         v
              Standardization & Validation
                         |
                         v
                   Local Parquet
                         |
                         v
              Databricks Unity Catalog
                   Volume Storage
                         |
                         v
                  BRONZE LAYER
                    Delta Tables
                         |
                         v
                  SILVER LAYER
           Validated & Standardized Data
                         |
                         v
                   GOLD LAYER
                Financial Analytics
                         |
                         v
           Portfolio & Market Risk Outputs
```

### RBI Reference Data Flow

```text
         RBI Treasury Bill Reference PDF
                         |
                         v
               Monthly Data Extraction
                         |
                         v
                    Local CSV
                         |
                         v
              Unity Catalog Volume
                         |
                         v
                  BRONZE LAYER
                         |
                         v
                  SILVER LAYER
                         |
                         v
             Risk-Free Rate Integration
                         |
                         v
                   GOLD ANALYTICS
```

## 3. Python Market Data Ingestion Layer

### Purpose

The Python ingestion layer collects historical market data for the selected portfolio instruments and benchmark.

### Data Source

Yahoo Finance is accessed through the `yfinance` Python library.

The extraction process retrieves:

- Open
- High
- Low
- Close
- Adjusted Close
- Volume
- Dividends
- Stock splits

The historical extraction covers the period required for the five-year portfolio simulation, including the preceding market observation needed for return calculations.

### Processing Responsibilities

The ingestion pipeline performs:

1. Historical data extraction for the configured instrument universe.
2. Column standardization.
3. Trading date normalization.
4. Instrument identification through ticker values.
5. Ingestion metadata assignment.
6. Required field and data type validation.
7. Duplicate ticker-date validation.
8. Price, OHLC, volume, dividend, and stock split validation.
9. Instrument universe validation.

The validated combined dataset is persisted in Parquet format.

### Ingestion Metadata

The pipeline maintains operational metadata such as:

- Data source
- Ingestion timestamp
- Run identifier

This supports traceability and comparison of separate ingestion runs.

## 4. Local Parquet Storage and Data Transfer

Parquet acts as the intermediate storage and data exchange format between the Python ingestion environment and Databricks.

The ingestion output is stored locally under the project's raw data directory.

The file is subsequently uploaded to a Databricks Unity Catalog Volume.

The Bronze ingestion notebook reads the uploaded Parquet file and persists its contents as a Delta table.

This approach separates source extraction from lakehouse processing and allows the Python pipeline to be tested independently.

## 5. Databricks Lakehouse Architecture

The Databricks environment uses Unity Catalog to organize the project's data assets.

**Catalog:** `workspace`

The project uses three schemas:

- `market_risk_platform_bronze`
- `market_risk_platform_silver`
- `market_risk_platform_gold`

### 5.1 Bronze Layer

**Purpose:** Store ingested source datasets in Delta format.

The Bronze layer receives data from the Unity Catalog Volume and persists it as Delta tables.

Tables:

| Table | Description |
|---|---|
| `market_data_bronze` | Ingested historical market data |
| `rbi_tbill_yields_bronze` | Ingested monthly RBI Treasury Bill yield data |

The Bronze layer provides the initial structured storage point inside the Databricks lakehouse.

### 5.2 Silver Layer

**Purpose:** Produce standardized and validated datasets for downstream processing.

Market data processing includes:

- Data type standardization.
- Required field validation.
- Duplicate record checks.
- OHLC consistency checks.
- Volume and corporate action validation.
- Instrument and date coverage checks.
- Data quality status assignment.

Reference data is separately transformed and validated before it is used in financial calculations.

Tables:

| Table | Description |
|---|---|
| `market_data_silver` | Standardized historical market data |
| `rbi_tbill_yields_silver` | Standardized monthly risk-free rate reference data |

### 5.3 Gold Layer

**Purpose:** Store analytical datasets prepared for portfolio performance and risk evaluation.

The Gold layer contains five analytical tables:

| Table | Expected Records | Description |
|---|---:|---|
| `asset_performance_gold` | 11 | Asset-level performance |
| `sector_performance_gold` | 6 | Sector-level performance |
| `asset_contribution_gold` | 11 | Individual asset contribution |
| `asset_risk_gold` | 11 | Asset-level risk measures |
| `portfolio_risk_summary_gold` | 2 | Portfolio and benchmark risk summary |

The portfolio risk summary contains the two analytical entities: the simulated portfolio and the NIFTY 50 benchmark.

Gold tables are persisted as Delta tables and checked for expected record counts, null keys, duplicate keys, and successful persistence.

## 6. RBI Risk-Free Rate Integration

The project incorporates monthly RBI 15–91 day Treasury Bill yields as a proxy for the risk-free rate.

The reference data is extracted from the RBI source document and stored as a monthly CSV file.

It is then uploaded to the Unity Catalog Volume and processed through Bronze and Silver.

The Silver reference data is aligned with daily market observations. Monthly yields become effective from the following month to avoid look-ahead bias.

The annualized quoted rate is converted into a daily rate for risk-adjusted performance calculations.

This reference data supports the calculation of excess returns, Sharpe Ratio, and Sortino Ratio.

## 7. Data Quality and Reliability

Data quality is addressed at multiple stages.

| Pipeline Stage | Validation Responsibility |
|---|---|
| Python ingestion | Schema, data types, nulls, duplicates, prices, OHLC, instrument universe |
| Bronze | Source availability and successful data persistence |
| Silver | Standardization, market data quality, coverage and validation status |
| Gold | Expected row counts, key uniqueness, null keys and persistence verification |
| Final pipeline | Cross-layer availability and analytical consistency checks |

Special handling is applied to known missing observations:

- Missing Gold ETF observation: the previous observed price is carried forward for valuation only and identified using `STALE_CARRIED`.
- Missing NIFTY 50 observation: the benchmark price remains null; it is not forward-filled or interpreted as a zero return.

These rules prevent missing observations from being silently treated as genuine market data.

## 8. Technology Responsibilities

| Technology | Responsibility |
|---|---|
| Python | Market data ingestion and initial validation |
| yfinance | Historical market data extraction |
| Pandas | Data standardization and local processing |
| Parquet | Local analytical data persistence and transfer |
| Databricks | Lakehouse processing environment |
| PySpark | Distributed data transformations and analytics |
| Delta Lake | Structured storage across Medallion layers |
| Unity Catalog | Data organization and managed access |
| NumPy | Numerical calculations |
| pytest | Automated Python testing |

## 9. Design Decisions

The architecture follows several deliberate design choices:

- Local infrastructure is used to avoid cloud service costs for this portfolio project.
- Parquet provides a structured intermediate format between Python and Databricks.
- Delta Lake provides the managed analytical storage format inside Databricks.
- Bronze, Silver, and Gold layers separate ingestion, data quality processing, and analytics.
- Market data and RBI reference data use separate ingestion paths.
- The portfolio uses a buy-and-hold investment strategy without rebalancing.
- Historical corporate actions and dividend treatment are handled explicitly in the analytical methodology.

## 10. Current Architecture Scope

The current implementation focuses on historical batch ingestion, data processing, and analytical data preparation.

Automated scheduling, production orchestration, cloud object storage, and Power BI dashboards are not part of the completed implementation.

The Gold datasets provide a structured foundation for future business intelligence and portfolio monitoring applications.