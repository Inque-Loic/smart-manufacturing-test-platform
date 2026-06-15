from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def check_dependencies() -> None:
    missing = []
    for package, import_name in {
        "pandas": "pandas",
        "numpy": "numpy",
        "matplotlib": "matplotlib",
        "seaborn": "seaborn",
        "openpyxl": "openpyxl",
    }.items():
        try:
            __import__(import_name)
        except ModuleNotFoundError:
            missing.append(package)

    if missing:
        command = f'"{sys.executable}" -m pip install -r "{ROOT / "requirements.txt"}"'
        raise SystemExit(
            "缺少项目依赖: "
            + ", ".join(missing)
            + "\n请先运行:\n"
            + command
        )


def run(args: list[str]) -> None:
    print(f"\n$ {' '.join(args)}")
    subprocess.run(args, cwd=ROOT, check=True)


def main() -> None:
    check_dependencies()
    python = sys.executable
    run([python, "src/data_generator.py", "--days", "45", "--units-per-day", "180"])
    run([python, "src/data_cleaning.py"])
    run([python, "src/yield_analysis.py"])
    run([python, "src/anomaly_detection.py"])
    run([python, "src/efficiency_analysis.py"])
    run([python, "src/visualize.py"])
    run([python, "src/fmea_generator.py"])
    run([python, "src/sop_generator.py"])
    run([python, "src/report_generator.py"])
    print("\nPipeline complete. Review outputs/reports/manufacturing_test_report.md")


if __name__ == "__main__":
    main()
