from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def first_pass_yield(group: pd.DataFrame) -> float:
    first_records = group.sort_values("test_time").drop_duplicates(["serial_number", "station_id"], keep="first")
    return 1 - first_records["is_fail"].mean()


def build_yield_tables(df: pd.DataFrame, output_dir: Path) -> dict[str, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)

    station_yield = (
        df.groupby(["station_id", "station_name"])
        .agg(
            tests=("serial_number", "count"),
            fail_count=("is_fail", "sum"),
            retest_rate=("is_retest", "mean"),
            avg_duration_sec=("test_duration_sec", "mean"),
        )
        .reset_index()
    )
    station_yield["yield_rate"] = 1 - station_yield["fail_count"] / station_yield["tests"]
    station_yield = station_yield.sort_values("yield_rate").round(4)

    daily_yield = (
        df.groupby("test_date")
        .agg(tests=("serial_number", "count"), fail_count=("is_fail", "sum"), retest_rate=("is_retest", "mean"))
        .reset_index()
    )
    daily_yield["yield_rate"] = 1 - daily_yield["fail_count"] / daily_yield["tests"]
    daily_yield = daily_yield.round(4)

    defect_pareto = (
        df[df["result"] == "FAIL"]
        .groupby(["defect_code", "defect_desc"])
        .agg(fail_count=("serial_number", "count"), avg_severity=("severity", "mean"))
        .reset_index()
        .sort_values("fail_count", ascending=False)
    )
    defect_pareto["cum_ratio"] = defect_pareto["fail_count"].cumsum() / defect_pareto["fail_count"].sum()
    defect_pareto = defect_pareto.round(4)

    fixture_yield = (
        df.groupby(["fixture_id", "station_id"])
        .agg(tests=("serial_number", "count"), fail_count=("is_fail", "sum"))
        .reset_index()
    )
    fixture_yield["yield_rate"] = 1 - fixture_yield["fail_count"] / fixture_yield["tests"]
    fixture_yield = fixture_yield.sort_values("yield_rate").round(4)

    version_yield = (
        df.groupby(["software_version", "station_id"])
        .agg(tests=("serial_number", "count"), fail_count=("is_fail", "sum"))
        .reset_index()
    )
    version_yield["yield_rate"] = 1 - version_yield["fail_count"] / version_yield["tests"]
    version_yield = version_yield.sort_values("yield_rate").round(4)

    tables = {
        "station_yield": station_yield,
        "daily_yield": daily_yield,
        "defect_pareto": defect_pareto,
        "fixture_yield": fixture_yield,
        "software_version_yield": version_yield,
    }
    for name, table in tables.items():
        table.to_csv(output_dir / f"{name}.csv", index=False, encoding="utf-8-sig")
    return tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze station yield and defect distribution.")
    parser.add_argument("--input", type=Path, default=Path("data/processed/clean_test_records.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/reports"))
    args = parser.parse_args()

    df = pd.read_csv(args.input, parse_dates=["test_time"])
    build_yield_tables(df, args.output_dir)
    print(f"Saved yield analysis tables -> {args.output_dir}")


if __name__ == "__main__":
    main()
