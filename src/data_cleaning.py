from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "serial_number",
    "batch_id",
    "product_model",
    "station_id",
    "station_name",
    "operator_id",
    "fixture_id",
    "software_version",
    "test_time",
    "voltage",
    "current",
    "temperature",
    "optical_value",
    "test_duration_sec",
    "result",
    "defect_code",
    "defect_desc",
    "severity",
    "retest_count",
}


def clean_records(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    df = df.drop_duplicates(subset=["serial_number", "station_id", "test_time"]).copy()
    df["test_time"] = pd.to_datetime(df["test_time"], errors="coerce")
    numeric_cols = ["voltage", "current", "temperature", "optical_value", "test_duration_sec", "severity", "retest_count"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=["test_time", *numeric_cols])
    df = df[df["result"].isin(["PASS", "FAIL"])]
    df = df[df["test_duration_sec"] > 0]
    df["test_date"] = df["test_time"].dt.date.astype(str)
    df["is_fail"] = df["result"].eq("FAIL").astype(int)
    df["is_retest"] = df["retest_count"].gt(0).astype(int)
    df["hour"] = df["test_time"].dt.hour
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean manufacturing test records.")
    parser.add_argument("--input", type=Path, default=Path("data/raw/test_records.csv"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/clean_test_records.csv"))
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    df = clean_records(args.input)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Cleaned {len(df)} records -> {args.output}")


if __name__ == "__main__":
    main()
