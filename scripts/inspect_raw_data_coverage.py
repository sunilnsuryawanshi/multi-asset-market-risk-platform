
from pathlib import Path

import pandas as pd


RAW_FILE = Path(
    "data/raw/market_data_72f27e44-7149-4a89-a1b3-c3b947e639ef.parquet"
)


def inspect_coverage():
    if not RAW_FILE.exists():
        raise FileNotFoundError(RAW_FILE)

    data = pd.read_parquet(RAW_FILE)
    data["trading_date"] = pd.to_datetime(data["trading_date"])

    print("\n========== DATASET SUMMARY ==========")
    print("Total records:", len(data))
    print("Unique instruments:", data["ticker"].nunique())
    print("Unique trading dates:", data["trading_date"].nunique())

    print("\n========== TICKER-WISE COVERAGE ==========")

    coverage = (
        data.groupby("ticker")
        .agg(
            first_date=("trading_date", "min"),
            last_date=("trading_date", "max"),
            trading_days=("trading_date", "nunique"),
            duplicate_dates=("trading_date", lambda x: x.duplicated().sum()),
        )
        .sort_index()
    )

    print(coverage.to_string())

    print("\n========== DATE RANGE CHECK ==========")

    for ticker, group in data.groupby("ticker"):
        dates = group["trading_date"].sort_values()

        if dates.iloc[0] > pd.Timestamp("2021-03-31"):
            print(f"WARNING: {ticker} starts later than expected.")

        if dates.iloc[-1] < pd.Timestamp("2026-03-30"):
            print(f"WARNING: {ticker} ends earlier than expected.")

    print("\nCoverage inspection completed.")


if __name__ == "__main__":
    inspect_coverage()
