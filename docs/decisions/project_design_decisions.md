# Project Design Decisions

## 1. Purpose

This document records the key design decisions and analytical assumptions used in the Multi-Asset Market Risk & Portfolio Analytics Platform.

These decisions establish consistent rules for market data processing, portfolio construction, financial calculations, and risk measurement.

## 2. Portfolio Construction

**Decision:** Use a simulated ₹1 Crore buy-and-hold investment portfolio.

| Sector / Asset Class | Allocation |
|---|---:|
| Banking | 20% |
| Information Technology | 15% |
| Pharma | 15% |
| Energy | 15% |
| Automobile | 15% |
| Gold ETF | 20% |
| **Total** | **100%** |

Additional assumptions:

- Initial capital: ₹10,000,000.
- Investment period: 1 April 2021 to 31 March 2026.
- No periodic portfolio rebalancing.
- No leverage or short selling.
- Whole-share purchases only.
- Uninvested residual cash is retained.
- Dividends are accumulated as cash and are not reinvested.

**Rationale:** A buy-and-hold strategy provides a consistent basis for evaluating asset performance and portfolio risk without introducing periodic rebalancing effects.

## 3. Market Data Source and Historical Coverage

**Decision:** Use Yahoo Finance through the `yfinance` Python library as the historical market data source.

The ingestion pipeline retrieves:

- Open, High, Low and Close prices.
- Adjusted Close.
- Trading Volume.
- Dividends.
- Stock Splits.

The extraction begins on 31 March 2021 to provide the preceding market observation required for the analysis period beginning 1 April 2021.

The final available market observation in the dataset is 30 March 2026.

**Rationale:** A consistent historical data source and a preceding price observation support daily return calculations and portfolio valuation.

## 4. Price and Corporate Action Treatment

**Decision:** Use the Yahoo Finance `Close` field for portfolio valuation.

The downloaded `Close` series is retrospectively adjusted for stock splits by the data provider. Therefore, share quantities are not adjusted again for the same splits.

The `Adj Close` field incorporates dividend adjustments. It is not used alongside separately accrued dividend cash in portfolio valuation, as doing so would risk double-counting dividend benefits.

**Rationale:** Separating market valuation from dividend cash accrual provides a consistent total portfolio value calculation.

## 5. Dividend Treatment

**Decision:** Dividends are accrued as cash on their respective ex-dividend dates and are not reinvested.

Dividend events are normalized to the retrospectively split-adjusted share basis before calculating dividend cash accrual.

Portfolio value includes:

- Market value of holdings.
- Residual uninvested cash.
- Cumulative dividend cash accrual.

**Rationale:** This approach reflects the selected buy-and-hold strategy while accounting for dividend income separately from market price movements.

## 6. Missing Market Observations

**Decision:** Missing observations are handled explicitly rather than automatically treated as genuine market prices or returns.

### Gold ETF

One missing Gold ETF observation was identified on 24 October 2025.

The previous observed closing price is carried forward for portfolio valuation only.

The carried observation is identified using the `STALE_CARRIED` data quality status.

It is not treated as a genuine market return observation.

### NIFTY 50

One missing NIFTY 50 observation was identified on 15 January 2026.

The benchmark price remains null for that observation.

It is not forward-filled and is not interpreted as a zero return.

**Rationale:** Explicit missing-data handling prevents artificial returns and misleading benchmark performance calculations.

## 7. Return and Risk Calculation Methodology

The platform uses daily market returns as the basis for portfolio performance and risk measurement.

### Daily Return

\[
R_t = \frac{P_t}{P_{t-1}} - 1
\]

Where:

- \(R_t\) = Daily return.
- \(P_t\) = Current observed price.
- \(P_{t-1}\) = Previous valid observed price.

### Annualized Volatility

\[
\sigma_{\text{annual}} = \sigma_{\text{daily}}\sqrt{252}
\]

A 252-trading-day convention is used for annualization.

### Value at Risk

The 95% loss-positive historical VaR is calculated as:

\[
VaR_{95} = -Q_{0.05}(R)
\]

Where \(Q_{0.05}\) represents the fifth percentile of the return distribution.

### Conditional Value at Risk

CVaR represents the average loss among observations in the lower five percent tail of the return distribution.

### Maximum Drawdown

\[
MDD = \min\left(\frac{V_t}{\max(V_1,\ldots,V_t)}-1\right)
\]

Where \(V_t\) represents portfolio or benchmark value at time \(t\).

## 8. Risk-Free Rate Reference

**Decision:** Use monthly RBI 15–91 day Treasury Bill yields as a proxy for the risk-free rate.

The reference observations are extracted from the RBI source document and processed through a separate Bronze and Silver ingestion path.

Monthly yields become effective from the following month when aligned with daily market dates, avoiding look-ahead bias.

The annualized quoted yield is converted into a daily rate using:

\[
r_{\text{daily}} =
\left(1+\frac{r_{\text{annual}}}{100}\right)^{1/252}-1
\]

The aligned risk-free rate supports excess return and risk-adjusted performance calculations.

**Rationale:** A Treasury Bill yield proxy provides a consistent reference for evaluating portfolio returns above a low-risk rate.

## 9. Risk-Adjusted Performance

The platform calculates Sharpe and Sortino ratios using excess returns relative to the aligned risk-free rate.

The Sharpe Ratio evaluates annualized excess returns relative to annualized excess return volatility.

The Sortino Ratio evaluates annualized excess returns relative to annualized downside deviation.

Observations without an eligible aligned risk-free rate are excluded from risk-adjusted calculations.

## 10. Data Engineering Architecture

**Decision:** Use a hybrid ETL/ELT approach with a Databricks Medallion Architecture.

The market data workflow is:

1. Extract historical data using Python and yfinance.
2. Standardize and validate records in Python.
3. Persist the validated output in local Parquet files.
4. Upload the Parquet file to a Databricks Unity Catalog Volume.
5. Load the file into a Bronze Delta table.
6. Transform and validate data in Silver.
7. Generate analytical datasets in Gold.

The RBI reference data follows a separate PDF-to-CSV ingestion path before entering the Databricks Bronze layer.

**Rationale:** Separating extraction, file-based transfer, lakehouse processing, and analytical modeling keeps the pipeline modular and independently testable.

## 11. Infrastructure and Storage

**Decision:** Use local development infrastructure and Databricks Free Edition for the analytical lakehouse environment.

- Local Parquet files are used for intermediate data persistence.
- Databricks Unity Catalog Volumes provide file storage for ingestion handoff.
- Delta Lake is used for Bronze, Silver, and Gold tables.
- Git and GitHub are used for source code and project version control.

Cloud object storage migration and additional paid infrastructure are outside the current project scope.

**Rationale:** The selected infrastructure demonstrates data engineering concepts without requiring additional cloud infrastructure expenditure.

## 12. Scope Boundaries

The completed project focuses on:

- Historical batch ingestion.
- Data quality and standardization.
- Medallion-based data processing.
- Portfolio performance analytics.
- Asset and sector analysis.
- Quantitative market risk measurement.
- Automated validation and testing.

Production orchestration, scheduled automated ingestion, cloud deployment, and Power BI dashboards are future enhancements rather than completed deliverables.

## 13. Decision Summary

| Area | Selected Decision |
|---|---|
| Portfolio strategy | Buy and hold |
| Initial capital | ₹1 Crore |
| Market data source | Yahoo Finance |
| Initial ingestion | Python and yfinance |
| Intermediate storage | Local Parquet |
| Lakehouse platform | Databricks |
| Table storage | Delta Lake |
| Data architecture | Bronze–Silver–Gold |
| Processing methodology | Hybrid ETL/ELT |
| Valuation price | Split-adjusted Close |
| Dividend treatment | Separate cash accrual |
| Missing Gold ETF price | Carry for valuation with quality flag |
| Missing benchmark price | Preserve as null |
| Risk-free rate | RBI Treasury Bill yield proxy |
| Infrastructure | Local development and Databricks Free Edition |