
import pandas as pd
import pytest

from market_risk_platform.ingestion import market_data


def test_download_instrument_data_returns_standardized_data(monkeypatch):
    """Verify downloaded data is standardized and includes its ticker."""

    dates = pd.DatetimeIndex(
        ["2021-03-31", "2021-04-01"],
        name= "Date",
    )

    mock_data = pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [105.0, 106.0],
            "Low": [95.0, 99.0],
            "Close": [102.0, 104.0],
            "Adj Close": [101.0, 103.0],
            "Volume": [1000, 1200],
            "Dividends": [0.0, 1.0],
            "Stock Splits": [0.0, 0.0],
        },
        index=dates,
    )

    def mock_download(*args, **kwargs):
        return mock_data.copy()

    monkeypatch.setattr(market_data.yf, "download", mock_download)

    result = market_data.download_instrument_data("HDFCBANK.NS")

    assert len(result) == 2
    assert "trading_date" in result.columns
    assert "ticker" in result.columns
    assert result["ticker"].eq("HDFCBANK.NS").all()
    assert "adj_close" in result.columns
    assert "stock_splits" in result.columns


def test_download_instrument_data_uses_expected_download_parameters(monkeypatch):
    """Verify the historical extraction parameters."""

    captured = {}

    def mock_download(ticker, **kwargs):
        captured["ticker"] = ticker
        captured.update(kwargs)

        return pd.DataFrame(
            {
                "Open": [100.0],
                "High": [105.0],
                "Low": [95.0],
                "Close": [102.0],
                "Adj Close": [101.0],
                "Volume": [1000],
                "Dividends": [0.0],
                "Stock Splits": [0.0],
            },
            index=pd.DatetimeIndex(
                ["2021-03-31"],
                name="Date",
            ),
        )

    monkeypatch.setattr(market_data.yf, "download", mock_download)

    market_data.download_instrument_data("HDFCBANK.NS")

    assert captured["ticker"] == "HDFCBANK.NS"
    assert captured["start"] == market_data.START_DATE
    assert captured["end"] == market_data.END_DATE
    assert captured["interval"] == "1d"
    assert captured["auto_adjust"] is False
    assert captured["actions"] is True
    assert captured["progress"] is False
    assert captured["threads"] is False


def test_download_instrument_data_raises_error_for_empty_response(monkeypatch):
    """Verify empty Yahoo Finance responses are rejected."""

    monkeypatch.setattr(
        market_data.yf,
        "download",
        lambda *args, **kwargs: pd.DataFrame(),
    )

    with pytest.raises(
        ValueError,
        match="No market data returned for HDFCBANK.NS",
    ):
        market_data.download_instrument_data("HDFCBANK.NS")



from datetime import datetime, timezone


def test_add_ingestion_metadata_adds_expected_fields(valid_market_data):
    """Verify ingestion metadata is added correctly."""

    data = valid_market_data[
        ["ticker", "trading_date", "close"]
    ].copy()

    run_id = "test-run-002"
    ingestion_timestamp = datetime(
        2026, 12, 9, 9, 0, tzinfo=timezone.utc
    )

    result = market_data.add_ingestion_metadata(
        data,
        run_id,
        ingestion_timestamp,
    )

    assert result["source"].eq("Yahoo Finance").all()
    assert result["run_id"].eq(run_id).all()
    assert result["ingestion_timestamp"].eq(
        ingestion_timestamp
    ).all()


def test_add_ingestion_metadata_does_not_modify_original_data(
    valid_market_data,
):
    """Verify metadata addition preserves the original DataFrame."""

    data = valid_market_data[
        ["ticker", "trading_date", "close"]
    ].copy()

    original_data = data.copy()

    result = market_data.add_ingestion_metadata(
        data,
        "test-run-003",
        datetime(2026, 12, 9, 9, 0, tzinfo=timezone.utc),
    )

    pd.testing.assert_frame_equal(data, original_data)

    assert "source" not in data.columns
    assert "run_id" not in data.columns
    assert "ingestion_timestamp" not in data.columns

    assert "source" in result.columns



def test_ingest_market_data_combines_all_instruments(monkeypatch):
    """Verify data from all configured instruments is combined."""

    downloaded_tickers = []

    def mock_download(ticker):
        downloaded_tickers.append(ticker)

        return pd.DataFrame(
            {
                "trading_date": pd.to_datetime(["2021-03-31"]),
                "ticker": [ticker],
                "open": [100.0],
                "high": [105.0],
                "low": [95.0],
                "close": [102.0],
                "adj_close": [101.0],
                "volume": [1000],
                "dividends": [0.0],
                "stock_splits": [0.0],
            }
        )

    monkeypatch.setattr(
        market_data,
        "download_instrument_data",
        mock_download,
    )

    result = market_data.ingest_market_data()

    expected_tickers = {
        instrument["ticker"]
        for instrument in market_data.INSTRUMENTS
    }

    assert set(downloaded_tickers) == expected_tickers
    assert len(downloaded_tickers) == len(expected_tickers)
    assert set(result["ticker"].unique()) == expected_tickers
    assert len(result) == len(expected_tickers)
    assert result["run_id"].nunique() == 1
    assert result["source"].eq("Yahoo Finance").all()
    assert result["ingestion_timestamp"].nunique() == 1


def test_ingest_market_data_raises_error_when_download_fails(
    monkeypatch,
):
    """Verify a download failure identifies the affected instrument."""

    first_ticker = market_data.INSTRUMENTS[0]["ticker"]

    def mock_download(ticker):
        raise ValueError("Simulated download failure")

    monkeypatch.setattr(
        market_data,
        "download_instrument_data",
        mock_download,
    )

    with pytest.raises(
        RuntimeError,
        match=f"Ingestion failed for {first_ticker}",
    ):
        market_data.ingest_market_data()



def test_save_raw_data_saves_parquet_file(
    valid_market_data,
    monkeypatch,
    tmp_path,
):
    """Verify data is saved and can be read back from Parquet."""

    monkeypatch.setattr(
        market_data,
        "RAW_DATA_DIR",
        tmp_path,
    )

    result_path = market_data.save_raw_data(valid_market_data)

    assert result_path.exists()
    assert result_path.name == (
        f"market_data_{valid_market_data['run_id'].iloc[0]}.parquet"
    )

    saved_data = pd.read_parquet(result_path)

    pd.testing.assert_frame_equal(
        saved_data,
        valid_market_data,
    )


def test_save_raw_data_creates_directory(
    valid_market_data,
    monkeypatch,
    tmp_path,
):
    """Verify the raw data directory is created when missing."""

    raw_data_dir = tmp_path / "new_raw_directory"

    monkeypatch.setattr(
        market_data,
        "RAW_DATA_DIR",
        raw_data_dir,
    )

    result_path = market_data.save_raw_data(valid_market_data)

    assert raw_data_dir.exists()
    assert result_path.exists()


def test_save_raw_data_rejects_empty_dataset(
    valid_market_data,
    monkeypatch,
    tmp_path,
):
    """Verify empty datasets cannot be saved."""

    monkeypatch.setattr(
        market_data,
        "RAW_DATA_DIR",
        tmp_path,
    )

    empty_data = valid_market_data.iloc[0:0].copy()

    with pytest.raises(
        ValueError,
        match="Cannot save an empty dataset",
    ):
        market_data.save_raw_data(empty_data)



@pytest.mark.parametrize(
    "run_ids",
    [
        ["run-001", "run-002"] + ["run-001"] * 10,
        [None] + ["run-001"] * 11,
    ],
)
def test_save_raw_data_rejects_invalid_run_ids(
    valid_market_data,
    monkeypatch,
    tmp_path,
    run_ids,
):
    """Verify datasets with multiple or null run IDs are rejected."""

    monkeypatch.setattr(
        market_data,
        "RAW_DATA_DIR",
        tmp_path,
    )

    invalid_data = valid_market_data.copy()
    invalid_data["run_id"] = run_ids

    with pytest.raises(
        ValueError,
        match="Dataset must contain exactly one valid run ID",
    ):
        market_data.save_raw_data(invalid_data)



def test_save_raw_data_rejects_existing_file(
    valid_market_data,
    monkeypatch,
    tmp_path,
):
    """Verify an existing Parquet file is not overwritten."""

    monkeypatch.setattr(
        market_data,
        "RAW_DATA_DIR",
        tmp_path,
    )

    first_path = market_data.save_raw_data(valid_market_data)

    with pytest.raises(FileExistsError, match="Parquet file already exists"):
        market_data.save_raw_data(valid_market_data)

    assert first_path.exists()


