
import pandas as pd

from market_risk_platform.ingestion.market_data import (
    ingest_market_data,
    validate_market_data,
    save_raw_data,
)

from market_risk_platform.ingestion.market_data import RAW_DATA_DIR



def run_pipeline():
    print("\nStarting market data pipeline...\n")

    existing_files = list(RAW_DATA_DIR.glob("market_data_*.parquet"))

    if existing_files:
        raise FileExistsError(
            "Historical data already exists. "
            "Backfill has already been performed."
        )

    # Step 1: Extract market data
    market_data = ingest_market_data()

    # Step 2: Validate market data
    validate_market_data(market_data)

    # Step 3: Save validated data
    file_path = save_raw_data(market_data)

    
    # Step 4: Read back and verify stored data
    stored_data = pd.read_parquet(file_path)

    columns_match = list(market_data.columns) == list(stored_data.columns)
    data_matches = market_data.equals(stored_data)

    print("\nParquet verification:")
    print("Original records:", len(market_data))
    print("Stored records:", len(stored_data))
    print("Columns match:", columns_match)
    print("Data matches:", data_matches)

    if not columns_match or not data_matches:
        raise RuntimeError(
            "Parquet verification failed. "
            "Stored data does not match the original dataset."
        )


    print("\nPipeline completed successfully.")
    print(f"Output file: {file_path}")


if __name__ == "__main__":
    run_pipeline()
