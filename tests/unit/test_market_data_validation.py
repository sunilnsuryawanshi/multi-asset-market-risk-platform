import pandas as pd
import pytest

from market_risk_platform.ingestion.market_data import validate_market_data


def test_valid_market_data_passes_validation(valid_market_data):
    validate_market_data(valid_market_data)


def test_empty_market_data_raises_error(valid_market_data):
    empty_data = valid_market_data.iloc[0:0].copy()

    with pytest.raises(ValueError, match="Market data is empty"):
        validate_market_data(empty_data)

def test_missing_required_column_raises_error(valid_market_data):
    invalid_data = valid_market_data.drop(columns=["close"])

    with pytest.raises(ValueError, match="Missing required columns"):
        validate_market_data(invalid_data)


def test_null_values_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = None

    with pytest.raises(ValueError, match="Null values found"):
        validate_market_data(invalid_data)


def test_duplicate_ticker_date_raises_error(valid_market_data):
    duplicate_record = valid_market_data.iloc[[0]].copy()

    invalid_data = pd.concat(
        [valid_market_data, duplicate_record],
        ignore_index=True,
    )

    with pytest.raises(
        ValueError,
        match="Duplicate ticker-date records found",
    ):
        validate_market_data(invalid_data)


def test_invalid_trading_date_dtype_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data["trading_date"] = (
        invalid_data["trading_date"].dt.strftime("%Y-%m-%d")
    )

    with pytest.raises(
        ValueError,
        match="Trading date must have a datetime data type",
    ):
        validate_market_data(invalid_data)


def test_non_numeric_market_value_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data["close"] = invalid_data["close"].astype(object)
    invalid_data.loc[0, "close"] = "invalid"

    with pytest.raises(
        ValueError,
        match="close must contain numeric values",
    ):
        validate_market_data(invalid_data)


def test_non_finite_market_value_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = float("inf")

    with pytest.raises(
        ValueError,
        match="Non-finite values found in close",
    ):
        validate_market_data(invalid_data)


def test_non_positive_market_price_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = 0.0

    with pytest.raises(
        ValueError,
        match="Non-positive market prices found",
    ):
        validate_market_data(invalid_data)


def test_high_lower_than_low_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "high"] = 90.0
    invalid_data.loc[0, "low"] = 95.0

    with pytest.raises(
        ValueError,
        match="High price cannot be lower than low price",
    ):
        validate_market_data(invalid_data)


def test_open_above_high_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "open"] = 110.0

    with pytest.raises(
        ValueError,
        match="Opening prices outside high-low range",
    ):
        validate_market_data(invalid_data)


def test_open_below_low_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "open"] = 90.0

    with pytest.raises(
        ValueError,
        match="Opening prices outside high-low range",
    ):
        validate_market_data(invalid_data)


def test_close_above_high_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = 110.0

    with pytest.raises(
        ValueError,
        match="Closing prices outside high-low range",
    ):
        validate_market_data(invalid_data)


def test_close_below_low_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = 90.0

    with pytest.raises(
        ValueError,
        match="Closing prices outside high-low range",
    ):
        validate_market_data(invalid_data)

def test_negative_volume_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "volume"] = -100

    with pytest.raises(ValueError, match="Negative trading volume found"):
        validate_market_data(invalid_data)


def test_negative_dividends_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "dividends"] = -1.0

    with pytest.raises(ValueError, match="Negative dividend values found"):
        validate_market_data(invalid_data)


def test_negative_stock_splits_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "stock_splits"] = -1.0

    with pytest.raises(ValueError, match="Negative stock split values found"):
        validate_market_data(invalid_data)


def test_unexpected_data_source_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data["source"] = "Unknown Source"

    with pytest.raises(ValueError, match="Unexpected data source"):
        validate_market_data(invalid_data)


def test_multiple_data_sources_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "source"] = "Another Source"

    with pytest.raises(ValueError, match="exactly one data source"):
        validate_market_data(invalid_data)


def test_multiple_run_ids_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "run_id"] = "another-run"

    with pytest.raises(ValueError, match="exactly one run ID"):
        validate_market_data(invalid_data)


def test_multiple_ingestion_timestamps_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "ingestion_timestamp"] = pd.Timestamp(
        "2026-12-10T09:00:00Z"
    )

    with pytest.raises(
        ValueError,
        match="exactly one ingestion timestamp",
    ):
        validate_market_data(invalid_data)


def test_missing_instrument_raises_error(valid_market_data):
    invalid_data = valid_market_data[
        valid_market_data["ticker"] != "HDFCBANK.NS"
    ].copy()

    with pytest.raises(ValueError, match="Instrument mismatch"):
        validate_market_data(invalid_data)


def test_unexpected_instrument_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "ticker"] = "UNKNOWN.NS"

    with pytest.raises(ValueError, match="Instrument mismatch"):
        validate_market_data(invalid_data)


def test_non_finite_volume_raises_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data["volume"] = invalid_data["volume"].astype(float)
    invalid_data.loc[0, "volume"] = float("inf")

    with pytest.raises(
        ValueError,
        match="Non-finite values found in volume",
    ):
        validate_market_data(invalid_data)


def test_non_finite_dividends_raise_error(valid_market_data):
    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "dividends"] = float("inf")

    with pytest.raises(
        ValueError,
        match="Non-finite values found in dividends",
    ):
        validate_market_data(invalid_data)