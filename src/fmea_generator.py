from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd


def score_occurrence(fail_count: int, max_fail: int) -> int:
    if max_fail <= 0:
        return 1
    ratio = fail_count / max_fail
    return min(10, max(1, int(round(1 + ratio * 9))))


def score_detection(defect_code: str) -> int:
    if defect_code.startswith(("D2", "D3", "D5")):
        return 6
    if defect_code.startswith("D4"):
        return 4
    return 5


def generate_fmea(defect_path: Path, output_csv: Path, output_xlsx: Path) -> pd.DataFrame:
    defects = pd.read_csv(defect_path)
    max_fail = int(defects["fail_count"].max()) if not defects.empty else 0
    rows = []
    for _, row in defects.iterrows():
        severity = int(round(row["avg_severity"]))
        occurrence = score_occurrence(int(row["fail_count"]), max_fail)
        detection = score_detection(str(row["defect_code"]))
        rpn = severity * occurrence * detection
        rows.append(
            {
                "过程步骤": "生产测试",
                "失效模式": row["defect_desc"],
                "失效影响": "良率损失、返工增加或客户质量风险",
                "潜在原因": "治具漂移 / 制程波动 / 测试参数不匹配",
                "当前控制": "工站限值检查、人工复核、重测规则",
                "严重度": severity,
                "发生度": occurrence,
                "探测度": detection,
                "RPN": rpn,
                "建议措施": "复核工站日志，确认治具校准状态，必要时更新测试限值或 SOP",
                "责任人": "工艺/测试工程人员",
            }
        )
    fmea = pd.DataFrame(rows).sort_values("RPN", ascending=False)
    output_csv.parent.mkdir(parents=True, exist_ok=True)
    fmea.to_csv(output_csv, index=False, encoding="utf-8-sig")
    fmea.to_excel(output_xlsx, index=False)
    return fmea


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate simplified P-FMEA table.")
    parser.add_argument("--defects", type=Path, default=Path("outputs/reports/defect_pareto.csv"))
    parser.add_argument("--output-csv", type=Path, default=Path("outputs/fmea/p_fmea.csv"))
    parser.add_argument("--output-xlsx", type=Path, default=Path("outputs/fmea/p_fmea.xlsx"))
    args = parser.parse_args()

    fmea = generate_fmea(args.defects, args.output_csv, args.output_xlsx)
    print(f"Generated {len(fmea)} P-FMEA rows -> {args.output_csv}")


if __name__ == "__main__":
    main()
