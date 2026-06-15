from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def pct(value: float) -> str:
    return f"{value:.2%}"


def build_report(data_path: Path, reports_dir: Path, output_path: Path) -> str:
    df = pd.read_csv(data_path)
    station_yield = pd.read_csv(reports_dir / "station_yield.csv")
    daily_yield = pd.read_csv(reports_dir / "daily_yield.csv")
    defect_pareto = pd.read_csv(reports_dir / "defect_pareto.csv")
    efficiency = pd.read_csv(reports_dir / "station_efficiency.csv")
    anomalies_path = reports_dir / "yield_anomalies.csv"
    anomalies = pd.read_csv(anomalies_path) if anomalies_path.exists() else pd.DataFrame()

    total_tests = len(df)
    fail_rate = df["is_fail"].mean()
    overall_yield = 1 - fail_rate
    worst_station = station_yield.sort_values("yield_rate").iloc[0]
    top_defect = defect_pareto.iloc[0]
    bottleneck = efficiency.iloc[0]
    worst_day = daily_yield.sort_values("yield_rate").iloc[0]

    anomaly_section = "未检测到异常的工站良率下降。"
    if not anomalies.empty:
        rows = [
            f"- {r.test_date} {r.station_id} {r.station_name}：良率 {pct(r.yield_rate)}，可疑治具 {r.suspected_fixture}，主要不良 {r.top_defect_code} {r.top_defect_desc}"
            for r in anomalies.itertuples()
        ]
        anomaly_section = "\n".join(rows)

    content = f"""# 制造测试良率分析报告

## 1. 项目概览

本项目模拟电子产品生产测试流程，并构建一个基于 Python 的测试数据分析工具，用于完成测试数据清洗、良率分析、异常检测、瓶颈识别、P-FMEA 生成和 SOP 输出。

## 2. 生产测试概况

- 工站测试记录总数：{total_tests:,}
- 产品 SN 数量：{df['serial_number'].nunique():,}
- 批次数量：{df['batch_id'].nunique():,}
- 工站数量：{df['station_id'].nunique()}
- 整体工站级良率：{pct(overall_yield)}
- 整体重测率：{pct(df['is_retest'].mean())}

## 3. 良率发现

- 最低良率工站：{worst_station['station_id']} {worst_station['station_name']}（{pct(worst_station['yield_rate'])}）
- 最低单日良率：{worst_day['test_date']}（{pct(worst_day['yield_rate'])}）
- 最高频不良：{top_defect['defect_code']} {top_defect['defect_desc']}（{int(top_defect['fail_count'])} 次）

## 4. 异常检测

{anomaly_section}

## 5. 效率发现

- 瓶颈工站：{bottleneck['station_id']} {bottleneck['station_name']}
- 平均测试耗时：{bottleneck['avg_duration_sec']:.1f} 秒
- P90 测试耗时：{bottleneck['p90_duration_sec']:.1f} 秒
- 瓶颈评分：{bottleneck['bottleneck_score']:.3f}

## 6. 建议处理动作

1. 优先检查异常工站对应治具的校准状态，并复核工站日志。
2. 针对 Pareto 中的高频不良代码复核测试限值。
3. 在调整测试程序前，对比不同软件版本的良率表现。
4. 在异常归档中记录 SN、工站、治具、软件版本、不良代码、责任人、处理动作和验证结果。
5. 当同一失效模式重复出现时，更新 SOP 和 P-FMEA。

## 7. 生成文件

- `outputs/reports/station_yield.csv`
- `outputs/reports/daily_yield.csv`
- `outputs/reports/defect_pareto.csv`
- `outputs/reports/yield_anomalies.csv`
- `outputs/reports/station_efficiency.csv`
- `outputs/charts/*.png`
- `outputs/fmea/p_fmea.xlsx`
- `outputs/sop/test_station_sop.md`
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return content


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate manufacturing test report.")
    parser.add_argument("--data", type=Path, default=Path("data/processed/clean_test_records.csv"))
    parser.add_argument("--reports", type=Path, default=Path("outputs/reports"))
    parser.add_argument("--output", type=Path, default=Path("outputs/reports/manufacturing_test_report.md"))
    args = parser.parse_args()

    build_report(args.data, args.reports, args.output)
    print(f"Generated report -> {args.output}")


if __name__ == "__main__":
    main()
