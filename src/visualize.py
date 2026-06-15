from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def setup_style() -> None:
    sns.set_theme(style="whitegrid")
    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "Arial Unicode MS", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def save_charts(data_path: Path, reports_dir: Path, output_dir: Path) -> list[Path]:
    setup_style()
    output_dir.mkdir(parents=True, exist_ok=True)
    files: list[Path] = []
    df = pd.read_csv(data_path)
    station_yield = pd.read_csv(reports_dir / "station_yield.csv")
    daily_yield = pd.read_csv(reports_dir / "daily_yield.csv")
    defect_pareto = pd.read_csv(reports_dir / "defect_pareto.csv")
    station_efficiency = pd.read_csv(reports_dir / "station_efficiency.csv")

    fig, ax = plt.subplots(figsize=(11, 4))
    sns.lineplot(data=daily_yield, x="test_date", y="yield_rate", marker="o", ax=ax)
    ax.axhline(daily_yield["yield_rate"].mean(), color="#d62728", linestyle="--", linewidth=1, label="Average")
    ax.set_title("每日一次通过率趋势")
    ax.set_xlabel("日期")
    ax.set_ylabel("良率")
    ax.tick_params(axis="x", rotation=55)
    ax.legend()
    fig.tight_layout()
    path = output_dir / "daily_yield_trend.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    files.append(path)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=station_yield, x="station_id", y="yield_rate", hue="station_name", dodge=False, palette="Set2", ax=ax)
    ax.set_title("各测试工站良率")
    ax.set_xlabel("工站")
    ax.set_ylabel("良率")
    ax.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    path = output_dir / "station_yield.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    files.append(path)

    top_defects = defect_pareto.head(10)
    fig, ax1 = plt.subplots(figsize=(11, 5))
    sns.barplot(data=top_defects, x="defect_code", y="fail_count", color="#4C78A8", ax=ax1)
    ax2 = ax1.twinx()
    sns.lineplot(data=top_defects, x="defect_code", y="cum_ratio", color="#F58518", marker="o", ax=ax2)
    ax1.set_title("不良 Pareto 分析")
    ax1.set_xlabel("不良代码")
    ax1.set_ylabel("失败数量")
    ax2.set_ylabel("累计占比")
    fig.tight_layout()
    path = output_dir / "defect_pareto.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    files.append(path)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.boxplot(data=df, x="station_id", y="test_duration_sec", hue="station_id", palette="Pastel1", legend=False, ax=ax)
    ax.set_title("各工站测试耗时分布")
    ax.set_xlabel("工站")
    ax.set_ylabel("耗时（秒）")
    fig.tight_layout()
    path = output_dir / "station_duration_boxplot.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    files.append(path)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=station_efficiency, x="station_id", y="bottleneck_score", hue="station_name", dodge=False, palette="Reds", ax=ax)
    ax.set_title("工站瓶颈评分")
    ax.set_xlabel("工站")
    ax.set_ylabel("评分")
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    path = output_dir / "bottleneck_score.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    files.append(path)

    return files


def main() -> None:
    parser = argparse.ArgumentParser(description="Create manufacturing test charts.")
    parser.add_argument("--data", type=Path, default=Path("data/processed/clean_test_records.csv"))
    parser.add_argument("--reports", type=Path, default=Path("outputs/reports"))
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/charts"))
    args = parser.parse_args()

    files = save_charts(args.data, args.reports, args.output_dir)
    for file in files:
        print(f"Saved chart -> {file}")


if __name__ == "__main__":
    main()
