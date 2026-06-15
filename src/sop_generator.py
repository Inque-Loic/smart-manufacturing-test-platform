from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def generate_sop(station_yield_path: Path, anomaly_path: Path, output_path: Path) -> str:
    stations = pd.read_csv(station_yield_path)
    anomalies = pd.read_csv(anomaly_path) if anomaly_path.exists() else pd.DataFrame()
    worst_station = stations.sort_values("yield_rate").iloc[0]

    anomaly_text = "滚动 3σ 规则未检测到工站良率异常。"
    if not anomalies.empty:
        top = anomalies.sort_values("yield_drop", ascending=False).iloc[0]
        anomaly_text = (
            f"优先检查：{top['test_date']} 的 {top['station_id']} {top['station_name']}，"
            f"可疑治具 {top['suspected_fixture']}，主要不良 {top['top_defect_code']} {top['top_defect_desc']}。"
        )

    content = f"""# 测试工站 SOP 模板

## 1. 目的

规范生产测试工站操作、异常处理和测试数据记录，提高一次通过率和测试效率。

## 2. 适用范围

适用于电子产品从外观检测到终检的装配与生产测试流程。

## 3. 重点控制工站

- 当前最低良率工站：{worst_station['station_id']} {worst_station['station_name']}
- 当前工站良率：{worst_station['yield_rate']:.2%}
- 重测率：{worst_station['retest_rate']:.2%}
- 平均测试耗时：{worst_station['avg_duration_sec']:.1f} 秒

## 4. 操作步骤

1. 扫描产品序列号，并确认批次号。
2. 确认治具编号、测试程序版本和工站状态。
3. 根据产品型号加载正确的测试程序。
4. 执行自动化测试流程，并等待 PASS/FAIL 结果。
5. 如出现 FAIL，记录不良代码，保存工站日志，并按重测规则处理。
6. 如同一不良重复出现，暂停工站并通知相关工程人员。

## 5. 异常处理

- {anomaly_text}
- 检查治具校准状态。
- 检查测试限值配置和测试程序版本。
- 复核近期维护记录、操作人员变更和物料批次变更。
- 归档异常记录，包括 SN、工站、不良代码、日志文件和责任人。

## 6. 质量记录

- 测试记录 CSV 或数据库
- 工站每日良率表
- 不良 Pareto 表
- P-FMEA 行动项清单
- 异常处理闭环记录
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return content


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate SOP markdown template.")
    parser.add_argument("--station-yield", type=Path, default=Path("outputs/reports/station_yield.csv"))
    parser.add_argument("--anomalies", type=Path, default=Path("outputs/reports/yield_anomalies.csv"))
    parser.add_argument("--output", type=Path, default=Path("outputs/sop/test_station_sop.md"))
    args = parser.parse_args()

    generate_sop(args.station_yield, args.anomalies, args.output)
    print(f"Generated SOP -> {args.output}")


if __name__ == "__main__":
    main()
