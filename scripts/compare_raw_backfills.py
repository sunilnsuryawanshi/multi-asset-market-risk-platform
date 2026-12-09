
from pathlib import Path

import pandas as pd


RAW_DATA_DIR = Path("data/raw")

FILE_A = RAW_DATA_DIR / (
    "market_data_72f27e44-7149-4a89-a1b3-c3b947e639ef.parquet"
)

FILE_B = RAW_DATA_DIR / (
    "market_data_7be435d5-4360-4494-9859-ec5afb5f3af2.parquet"
)

METADATA_COLUMNS = {"run_id", "ingestion_timestamp"}
KEY_COLUMNS = ["ticker", "trading_date"]


def compare_backfills():
    if not FILE_A.exists() or not FILE_B.exists():
        raise FileNotFoundError("One or both Parquet files were not found.")

    data_a = pd.read_parquet(FILE_A)
    data_b = pd.read_parquet(FILE_B)

    print("\n========== FILE SUMMARY ==========")
    print(f"File A: {FILE_A.name}")
    print(f"File B: {FILE_B.name}")
    print(f"Rows A: {len(data_a):,}")
    print(f"Rows B: {len(data_b):,}")
    print(f"Columns A: {len(data_a.columns)}")
    print(f"Columns B: {len(data_b.columns)}")

    if set(data_a.columns) != set(data_b.columns):
        print("\nERROR: Column sets differ.")
        print("Only in A:", sorted(set(data_a.columns) - set(data_b.columns)))
        print("Only in B:", sorted(set(data_b.columns) - set(data_a.columns)))
        return

    for data in (data_a, data_b):
        data["trading_date"] = pd.to_datetime(data["trading_date"])

    print("\n========== DATE COVERAGE ==========")
    for name, data in [("A", data_a), ("B", data_b)]:
        print(
            f"{name}: {data['trading_date'].min().date()} "
            f"to {data['trading_date'].max().date()}"
        )

    print("\n========== TICKER RECORD COUNTS ==========")
    counts_a = data_a.groupby("ticker").size().rename("rows_A")
    counts_b = data_b.groupby("ticker").size().rename("rows_B")
    print(pd.concat([counts_a, counts_b], axis=1).fillna(0).astype(int))

    business_columns = [
        column
        for column in data_a.columns
        if column not in METADATA_COLUMNS
    ]

    print("\n========== DUPLICATE KEY CHECK ==========")
    print("Duplicates A:", data_a.duplicated(KEY_COLUMNS).sum())
    print("Duplicates B:", data_b.duplicated(KEY_COLUMNS).sum())

    print("\n========== BUSINESS DATA COMPARISON ==========")

    merged = data_a[business_columns].merge(
        data_b[business_columns],
        on=KEY_COLUMNS,
        how="outer",
        suffixes=("_A", "_B"),
        indicator=True,
    )

    print("Rows present in both:", (merged["_merge"] == "both").sum())
    print("Rows only in A:", (merged["_merge"] == "left_only").sum())
    print("Rows only in B:", (merged["_merge"] == "right_only").sum())

    common_rows = merged[merged["_merge"] == "both"].copy()

    differing_columns = []

    for column in business_columns:
        if column in KEY_COLUMNS:
            continue

        left = common_rows[f"{column}_A"]
        right = common_rows[f"{column}_B"]

        equal = left.eq(right) | (left.isna() & right.isna())

        if not equal.all():
            differing_columns.append(column)
            print(
                f"{column}: {(~equal).sum():,} differing values"
            )

    print("\nDiffering business columns:", differing_columns)


    if "adj_close" in differing_columns:
        adj_a = common_rows["adj_close_A"]
        adj_b = common_rows["adj_close_B"]

        absolute_diff = (adj_a - adj_b).abs()

        print("\n========== ADJ_CLOSE DIFFERENCE ANALYSIS ==========")
        print("Maximum absolute difference:", absolute_diff.max())
        print("Mean absolute difference:", absolute_diff.mean())
        print("Median absolute difference:", absolute_diff.median())
        print("95th percentile difference:", absolute_diff.quantile(0.95))
        print("99th percentile difference:", absolute_diff.quantile(0.99))

        print("\nData types:")
        print("File A:", adj_a.dtype)
        print("File B:", adj_b.dtype)

        print("\nOther market columns:")
        for column in [
            "open",
            "high",
            "low",
            "close",
            "volume",
            "dividends",
            "stock_splits",
        ]:
            left = common_rows[f"{column}_A"]
            right = common_rows[f"{column}_B"]

            equal = left.eq(right) | (left.isna() & right.isna())

            print(f"{column}: identical = {equal.all()}")


    if differing_columns:
        print("\n========== FIRST 10 DIFFERENCES ==========")

        difference_mask = pd.Series(
            False,
            index=common_rows.index,
        )

        for column in differing_columns:
            left = common_rows[f"{column}_A"]
            right = common_rows[f"{column}_B"]

            difference_mask |= ~(left.eq(right) | (left.isna() & right.isna()))

        display_columns = KEY_COLUMNS.copy()

        for column in differing_columns:
            display_columns.extend([f"{column}_A", f"{column}_B"])

        print(common_rows.loc[difference_mask, display_columns].head(10))

    print("\n========== FINAL RESULT ==========")

    if (
        (merged["_merge"] == "both").all()
        and not differing_columns
    ):
        print("PASS: Business data is identical.")
    else:
        print("DIFFERENCES FOUND: Further investigation required.")


if __name__ == "__main__":
    compare_backfills()
