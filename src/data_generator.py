from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


STATIONS = [
    {"station_id": "ST01", "station_name": "外观检测", "base_fail": 0.012, "cycle": 18},
    {"station_id": "ST02", "station_name": "电性能测试", "base_fail": 0.018, "cycle": 32},
    {"station_id": "ST03", "station_name": "光学校准", "base_fail": 0.024, "cycle": 45},
    {"station_id": "ST04", "station_name": "固件烧录", "base_fail": 0.011, "cycle": 28},
    {"station_id": "ST05", "station_name": "老化测试", "base_fail": 0.021, "cycle": 70},
    {"station_id": "ST06", "station_name": "终检", "base_fail": 0.009, "cycle": 24},
]

DEFECTS = {
    "ST01": [("D101", "外观划伤或脏污", 7), ("D102", "装配间隙超差", 8)],
    "ST02": [("D201", "电压超出规格", 8), ("D202", "漏电流偏高", 9)],
    "ST03": [("D301", "光学值漂移", 8), ("D302", "校准超时", 6)],
    "ST04": [("D401", "固件烧录失败", 7), ("D402", "版本不匹配", 6)],
    "ST05": [("D501", "温漂异常", 9), ("D502", "间歇性关机", 10)],
    "ST06": [("D601", "标签或 SN 不匹配", 5), ("D602", "终检功能失败", 9)],
}

FIXTURES = ["FX-A01", "FX-A02", "FX-B01", "FX-B02", "FX-C01", "FX-C02"]
OPERATORS = ["OP1001", "OP1002", "OP1003", "OP1004", "OP1005"]
PROGRAMS = ["TP-1.4.0", "TP-1.4.1", "TP-1.5.0"]
PRODUCT_MODELS = ["CAM-M1", "CAM-M2"]


def generate_records(days: int = 45, units_per_day: int = 180, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    start = pd.Timestamp("2026-04-01 08:00:00")
    records = []

    for day in range(days):
        date = start + pd.Timedelta(days=day)
        batch_id = f"B{date:%Y%m%d}"
        daily_shift = rng.normal(0, 0.002)
        abnormal_station = "ST03" if 24 <= day <= 29 else None
        abnormal_fixture = "FX-B02" if 24 <= day <= 29 else None

        for unit in range(units_per_day):
            serial_number = f"SN{date:%Y%m%d}{unit + 1:04d}"
            product_model = rng.choice(PRODUCT_MODELS, p=[0.62, 0.38])
            product_failed = False

            for station_idx, station in enumerate(STATIONS):
                fixture_id = rng.choice(FIXTURES)
                operator_id = rng.choice(OPERATORS)
                program = rng.choice(PROGRAMS, p=[0.22, 0.48, 0.30])
                test_time = date + pd.Timedelta(minutes=unit * 2 + station_idx * 8 + rng.integers(0, 5))

                fail_rate = station["base_fail"] + daily_shift
                if station["station_id"] == abnormal_station and fixture_id == abnormal_fixture:
                    fail_rate += 0.12
                if product_model == "CAM-M2" and station["station_id"] in {"ST03", "ST05"}:
                    fail_rate += 0.006
                if program == "TP-1.4.0" and station["station_id"] == "ST04":
                    fail_rate += 0.010
                if product_failed:
                    fail_rate += 0.02

                result = "FAIL" if rng.random() < max(fail_rate, 0.001) else "PASS"
                if result == "FAIL":
                    defect_code, defect_desc, severity = DEFECTS[station["station_id"]][rng.integers(0, 2)]
                    product_failed = True
                    retest_count = int(rng.choice([0, 1, 2], p=[0.55, 0.35, 0.10]))
                else:
                    defect_code, defect_desc, severity = "", "", 0
                    retest_count = int(rng.choice([0, 1], p=[0.94, 0.06]))

                voltage = rng.normal(3.72, 0.045)
                current = rng.normal(1.15, 0.11)
                temperature = rng.normal(38.0, 3.2)
                optical_value = rng.normal(520, 18)
                if result == "FAIL" and station["station_id"] == "ST02":
                    voltage += rng.choice([-0.22, 0.20])
                    current += rng.choice([0.35, -0.25])
                if result == "FAIL" and station["station_id"] == "ST03":
                    optical_value += rng.choice([-85, 80])
                if result == "FAIL" and station["station_id"] == "ST05":
                    temperature += rng.choice([12, -8])

                duration = max(5, rng.normal(station["cycle"], station["cycle"] * 0.18) + retest_count * station["cycle"] * 0.6)
                if station["station_id"] == "ST05" and day >= 20:
                    duration += rng.normal(6, 2)

                records.append(
                    {
                        "serial_number": serial_number,
                        "batch_id": batch_id,
                        "product_model": product_model,
                        "station_id": station["station_id"],
                        "station_name": station["station_name"],
                        "operator_id": operator_id,
                        "fixture_id": fixture_id,
                        "software_version": program,
                        "test_time": test_time,
                        "voltage": round(float(voltage), 3),
                        "current": round(float(current), 3),
                        "temperature": round(float(temperature), 2),
                        "optical_value": round(float(optical_value), 2),
                        "test_duration_sec": round(float(duration), 2),
                        "result": result,
                        "defect_code": defect_code,
                        "defect_desc": defect_desc,
                        "severity": severity,
                        "retest_count": retest_count,
                    }
                )

    return pd.DataFrame(records)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simulated manufacturing test records.")
    parser.add_argument("--days", type=int, default=45)
    parser.add_argument("--units-per-day", type=int, default=180)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=Path("data/raw/test_records.csv"))
    args = parser.parse_args()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    df = generate_records(args.days, args.units_per_day, args.seed)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Generated {len(df)} station test records -> {args.output}")


if __name__ == "__main__":
    main()
