from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def detect_yield_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    daily_station = (
        df.groupby(["test_date", "station_id", "station_name"])
        .agg(tests=("serial_number", "count"), fail_count=("is_fail", "sum"))
        .reset_index()
    )
    daily_station["yield_rate"] = 1 - daily_station["fail_count"] / daily_station["tests"]
    daily_station = daily_station.sort_values(["station_id", "test_date"])
    daily_station["rolling_mean"] = daily_station.groupby("station_id")["yield_rate"].transform(
        lambda s: s.shift(1).rolling(7, min_periods=5).mean()
    )
    daily_station["rolling_std"] = daily_station.groupby("station_id")["yield_rate"].transform(
        lambda s: s.shift(1).rolling(7, min_periods=5).std()
    )
    daily_station["lower_limit"] = daily_station["rolling_mean"] - 3 * daily_station["rolling_std"].fillna(0)
    daily_station["is_anomaly"] = (
        daily_station["rolling_mean"].notna()
        & (daily_station["yield_rate"] < daily_station["lower_limit"])
        & (daily_station["tests"] >= 50)
    )
    anomalies = daily_station[daily_station["is_anomaly"]].copy()
    anomalies["yield_drop"] = anomalies["rolling_mean"] - anomalies["yield_rate"]

    if anomalies.empty:
        return anomalies

    root_causes = []
    for _, row in anomalies.iterrows():
        subset = df[(df["test_date"] == row["test_date"]) & (df["station_id"] == row["station_id"])]
        fixture = (
            subset.groupby("fixture_id")
            .agg(tests=("serial_number", "count"), fail_count=("is_fail", "sum"))
            .reset_index()
        )
        fixture["fail_rate"] = fixture["fail_count"] / fixture["tests"]
        worst_fixture = fixture.sort_values("fail_rate", ascending=False).iloc[0]
        defect = (
            subset[subset["result"] == "FAIL"]
            .groupby(["defect_code", "defect_desc"])
            .size()
            .reset_index(name="fail_count")
            .sort_values("fail_count", ascending=False)
        )
        top_defect = defect.iloc[0].to_dict() if not defect.empty else {"defect_code": "", "defect_desc": "", "fail_count": 0}
        root_causes.append(
            {
                "test_date": row["test_date"],
                "station_id": row["station_id"],
                "station_name": row["station_name"],
                "yield_rate": row["yield_rate"],
                "baseline_yield": row["rolling_mean"],
                "yield_drop": row["yield_drop"],
                "suspected_fixture": worst_fixture["fixture_id"],
                "fixture_fail_rate": worst_fixture["fail_rate"],
                "top_defect_code": top_defect["defect_code"],
                "top_defect_desc": top_defect["defect_desc"],
                "top_defect_count": top_defect["fail_count"],
            }
        )
    return pd.DataFrame(root_causes).round(4)


def main() -> None:
    parser = argparse.ArgumentParser(description="Detect station yield anomalies.")
    parser.add_argument("--input", type=Path, default=Path("data/processed/clean_test_records.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs/reports/yield_anomalies.csv"))
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    anomalies = detect_yield_anomalies(df)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    anomalies.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Detected {len(anomalies)} yield anomalies -> {args.output}")


if __name__ == "__main__":
    main()
