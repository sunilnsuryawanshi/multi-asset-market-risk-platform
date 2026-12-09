
import pandas as pd
import pytest

from market_risk_platform import main
from market_risk_platform.ingestion import market_data


def configure_temporary_storage(tmp_path, monkeypatch):
    """Keep integration tests isolated from real project data."""
    monkeypatch.setattr(main, "RAW_DATA_DIR", tmp_path)
    monkeypatch.setattr(market_data, "RAW_DATA_DIR", tmp_path)


def test_run_pipeline_successfully(
    valid_market_data,
    tmp_path,
    monkeypatch,
):
    configure_temporary_storage(tmp_path, monkeypatch)

    monkeypatch.setattr(
        main,
        "ingest_market_data",
        lambda: valid_market_data.copy(),
    )

    main.run_pipeline()

    parquet_files = list(tmp_path.glob("market_data_*.parquet"))
    assert len(parquet_files) == 1

    stored_data = pd.read_parquet(parquet_files[0])

    pd.testing.assert_frame_equal(
        valid_market_data.reset_index(drop=True),
        stored_data.reset_index(drop=True),
    )


def test_run_pipeline_stops_if_raw_data_already_exists(
    tmp_path,
    monkeypatch,
):
    configure_temporary_storage(tmp_path, monkeypatch)

    existing_file = tmp_path / "market_data_existing.parquet"
    existing_file.touch()

    def unexpected_ingestion():
        raise AssertionError("Ingestion should not run.")

    monkeypatch.setattr(
        main,
        "ingest_market_data",
        unexpected_ingestion,
    )

    with pytest.raises(
        FileExistsError,
        match="Historical data already exists",
    ):
        main.run_pipeline()


def test_run_pipeline_stops_if_validation_fails(
    valid_market_data,
    tmp_path,
    monkeypatch,
):
    configure_temporary_storage(tmp_path, monkeypatch)

    invalid_data = valid_market_data.copy()
    invalid_data.loc[0, "close"] = -10

    monkeypatch.setattr(
        main,
        "ingest_market_data",
        lambda: invalid_data,
    )

    with pytest.raises(ValueError):
        main.run_pipeline()

    assert list(tmp_path.glob("market_data_*.parquet")) == []


def test_run_pipeline_stops_if_parquet_readback_mismatches(
    valid_market_data,
    tmp_path,
    monkeypatch,
):
    configure_temporary_storage(tmp_path, monkeypatch)

    monkeypatch.setattr(
        main,
        "ingest_market_data",
        lambda: valid_market_data.copy(),
    )

    original_read_parquet = pd.read_parquet

    def modified_readback(file_path, *args, **kwargs):
        stored_data = original_read_parquet(file_path, *args, **kwargs)
        stored_data.loc[0, "close"] = 999
        return stored_data

    monkeypatch.setattr(
        main.pd,
        "read_parquet",
        modified_readback,
    )

    with pytest.raises(
        RuntimeError,
        match="Parquet verification failed",
    ):
        main.run_pipeline()


def test_run_pipeline_stops_if_extraction_fails(
    tmp_path,
    monkeypatch,
):
    configure_temporary_storage(tmp_path, monkeypatch)

    def failed_ingestion():
        raise RuntimeError("Simulated extraction failure.")

    monkeypatch.setattr(
        main,
        "ingest_market_data",
        failed_ingestion,
    )

    with pytest.raises(
        RuntimeError,
        match="Simulated extraction failure",
    ):
        main.run_pipeline()

    assert list(tmp_path.glob("market_data_*.parquet")) == []
