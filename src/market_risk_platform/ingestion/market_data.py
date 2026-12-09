from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import numpy as np

import pandas as pd
import yfinance as yf

from market_risk_platform.common.instruments import INSTRUMENTS



# Historical extraction window
START_DATE = "2021-03-31"
END_DATE = "2026-04-01"


# Market data source
DATA_SOURCE = "Yahoo Finance"


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]


# Raw data storage location
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


def download_instrument_data(ticker: str) -> pd.DataFrame:
    """
    Download historical daily market data fr one instrument.
    """

    data = yf.download(
        ticker,
        start=START_DATE,
        end=END_DATE,
        interval="1d",
        auto_adjust=False,
        actions=True,
        progress=False,
        threads=False,
    )

    if data.empty:
        raise ValueError(f"No market data returned for {ticker}")


    # yfinance may return MultiIndex columns, even for one ticker.
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)


    # Convert the trading date index into a regular column.
    data = data.reset_index()


    # Standardize column names.
    data.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in data.columns
    ]


    # Standardize the trading date column.
    data = data.rename(columns={"date": "trading_date"})


    # Add the instrument identifier.
    data["ticker"] = ticker


    return data


def add_ingestion_metadata(
    data: pd.DataFrame,
    run_id: str,
    ingestion_timestamp: datetime,
) -> pd.DataFrame:
    """
    Add source and ingestion metadata to market data.
    """

    data = data.copy()

    data["source"] = DATA_SOURCE
    data["ingestion_timestamp"] = ingestion_timestamp
    data["run_id"] = run_id

    return data


def ingest_market_data() -> pd.DataFrame:
    """
    Download historical data for all configured instruments.
    """

    run_id = str(uuid4())
    ingestion_timestamp = datetime.now(timezone.utc)
    instrument_data = []

    for instrument in INSTRUMENTS:
        ticker = instrument["ticker"]

        print(f"Downloading data for {ticker}...")

        try:
            data = download_instrument_data(ticker)
            data = add_ingestion_metadata(
                data,
                run_id,
                ingestion_timestamp,
                )

            instrument_data.append(data)

            print(f"Successfully downloasws {len(data)} rows for {ticker}")

        except Exception as error:
            raise RuntimeError(
                f"Ingestion failed for {ticker}: {error}"
            ) from error

    combined_data = pd.concat(
        instrument_data,
        ignore_index=True,
    )

    print("\nIngestion completed.")
    print(f"Total instruments: {len(INSTRUMENTS)}")
    print(f"Total records: {len(combined_data)}")
    print(f"Run ID: {run_id}")

    return combined_data




def validate_market_data(data: pd.DataFrame) -> None:
    """
    Validate the structural and data quality integrity
    of combined market data.
    Raises ValueError when a critical check fails.
    """

    required_columns = {
        "ticker",
        "trading_date",
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "dividends",
        "stock_splits",
        "source",
        "ingestion_timestamp",
        "run_id",
    }

    # 1. Check required columns
    missing_columns = required_columns - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # 2. Check dataset is not empty
    if data.empty:
        raise ValueError("Market data is empty.")

    # 3. Check required fields for null values
    if data[list(required_columns)].isna().any().any():
        raise ValueError(
            "Null values found in required columns."
        )

    # 4. Check ticker and trading date uniqueness
    if data.duplicated(
        subset=["ticker", "trading_date"]
    ).any():
        raise ValueError(
            "Duplicate ticker-date records found."
        )

    # 5. Validate date values
    if not pd.api.types.is_datetime64_any_dtype(
        data["trading_date"]
    ):
        raise ValueError(
            "Trading date must have a datetime data type."
        )

    # 6. Validate numeric market data columns
    numeric_columns = [
        "open",
        "high",
        "low",
        "close",
        "adj_close",
        "volume",
        "dividends",
        "stock_splits",
    ]

    for column in numeric_columns:
        if not pd.api.types.is_numeric_dtype(data[column]):
            raise ValueError(
                f"{column} must contain numeric values."
            )

        if not np.isfinite(data[column]).all():
            raise ValueError(
                f"Non-finite values found in {column}."
            )

    # 7. Validate positive prices
    price_columns = [
        "open",
        "high",
        "low",
        "close",
        "adj_close",
    ]

    if (data[price_columns] <= 0).any().any():
        raise ValueError(
            "Non-positive market prices found."
        )

    # 8. Validate OHLC relationships
    if (data["high"] < data["low"]).any():
        raise ValueError(
            "High price cannot be lower than low price."
        )

    if (
        (data["open"] > data["high"])
        | (data["open"] < data["low"])
    ).any():
        raise ValueError(
            "Opening prices outside high-low range."
        )

    if (
        (data["close"] > data["high"])
        | (data["close"] < data["low"])
    ).any():
        raise ValueError(
            "Closing prices outside high-low range."
        )

    # 9. Validate volume, dividends and stock splits
    if (data["volume"] < 0).any():
        raise ValueError("Negative trading volume found.")

    if (data["dividends"] < 0).any():
        raise ValueError("Negative dividend values found.")

    if (data["stock_splits"] < 0).any():
        raise ValueError("Negative stock split values found.")

    # 10. Validate ingestion metadata
    if data["source"].nunique() != 1:
        raise ValueError(
            "Dataset must contain exactly one data source."
        )

    if data["source"].iloc[0] != DATA_SOURCE:
        raise ValueError(
            f"Unexpected data source: {data['source'].iloc[0]}"
        )

    if data["run_id"].nunique() != 1:
        raise ValueError(
            "Dataset must contain exactly one run ID."
        )

    if data["ingestion_timestamp"].nunique() != 1:
        raise ValueError(
            "Dataset must contain exactly one ingestion timestamp."
        )

    # 11. Validate expected instrument universe
    expected_tickers = {
        instrument["ticker"] for instrument in INSTRUMENTS
    }

    actual_tickers = set(data["ticker"].unique())

    if actual_tickers != expected_tickers:
        raise ValueError(
            f"Instrument mismatch. "
            f"Missing: {expected_tickers - actual_tickers}, "
            f"Unexpected: {actual_tickers - expected_tickers}"
        )

    print("Market data validation passed.")



def save_raw_data(data: pd.DataFrame) -> Path:
    """
    Save validated market data as a Parquet file.
    """

    if data.empty:
        raise ValueError("Cannot save an empty dataset.")

    run_ids = data["run_id"].dropna().unique()

    if len(run_ids) != 1 or data["run_id"].isna().any():
        raise ValueError("Dataset must contain exactly one valid run ID.")

    run_id = run_ids[0]

    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = RAW_DATA_DIR / f"market_data_{run_id}.parquet"

    if file_path.exists():
        raise FileExistsError(
            f"Parquet file already exists: {file_path}"
        )

    data.to_parquet(
        file_path,
        engine="pyarrow",
        compression="snappy",
        index=False,
    )

    print(f"Raw market data saved: {file_path}")

    return file_path
