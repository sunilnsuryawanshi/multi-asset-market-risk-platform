import pandas as pd
import pytest

from market_risk_platform.common.instruments import INSTRUMENTS


@pytest.fixture
def valid_market_data():
    """Return a minimal valid market dataset for all configured instruments."""

    records = []

    for instrument in INSTRUMENTS:
        records.append(
            {
                "ticker": instrument["ticker"],
                "trading_date": pd.Timestamp("2021-03-31"),
                "open": 100.0,
                "high": 105.0,
                "low": 95.0,
                "close": 102.0,
                "adj_close": 101.0,
                "volume": 1000,
                "dividends": 0.0,
                "stock_splits": 0.0,
                "source": "Yahoo Finance",
                "ingestion_timestamp": pd.Timestamp(
                    "2026-12-09T09:00:00Z"
                ),
                "run_id": "test-run-001",
            }
        )

    return pd.DataFrame(records)