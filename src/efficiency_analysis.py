from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def analyze_efficiency(df: pd.DataFrame, output_dir: Path) -> pd.DataFrame:
    output_dir.mkdir(parents=True, exist_ok=True)
    station = (
        df.groupby(["station_id", "station_name"])
        .agg(
            tests=("serial_number", "count"),
            avg_duration_sec=("test_duration_sec", "mean"),
            p90_duration_sec=("test_duration_sec", lambda s: s.quantile(0.90)),
            fail_rate=("is_fail", "mean"),
            retest_rate=("is_retest", "mean"),
        )
        .reset_index()
    )

    def norm(col: str) -> pd.Series:
        span = station[col].max() - station[col].min()
        if span == 0:
            return pd.Series([0] * len(station), index=station.index)
        return (station[col] - station[col].min()) / span

    station["bottleneck_score"] = 0.45 * norm("avg_duration_sec") + 0.25 * norm("p90_duration_sec") + 0.2 * norm("fail_rate") + 0.1 * norm("retest_rate")
    station = station.sort_values("bottleneck_score", ascending=False).round(4)
    station.to_csv(output_dir / "station_efficiency.csv", index=False, encoding="utf-8-sig")
    return station


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze station efficiency and bottlenecks.")
    parser.add_argument("--input", type=Path, default=Path("data/processed/clean_test_records.csv"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/reports"))
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    analyze_efficiency(df, args.output_dir)
    print(f"Saved efficiency analysis -> {args.output_dir}")


if __name__ == "__main__":
    main()
