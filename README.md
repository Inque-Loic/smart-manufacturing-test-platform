# Smart Manufacturing Test Platform

一个用于制造测试数据仿真、良率分析、异常检测、瓶颈识别和工程文档生成的 Python 工具项目。

项目默认使用合成数据，因此不依赖真实工厂数据，也可以在任意本地环境中复现实验流程。它适合作为制造测试数据分析、质量工程分析、自动化报表生成等场景的参考实现。

## 功能特性

- 仿真多工站电子产品生产测试记录。
- 清洗并校验工站测试数据。
- 计算每日良率、工站良率、重测率、治具良率、测试程序版本良率。
- 生成不良 Pareto 分析表。
- 使用滚动基线和 3σ 规则检测良率异常下降。
- 对异常工站给出可疑治具和主要不良模式。
- 基于测试耗时、P90 耗时、失败率、重测率计算瓶颈工站评分。
- 使用 Matplotlib 和 Seaborn 生成可视化图表。
- 生成简化版 P-FMEA 表格，支持 CSV 和 Excel 格式。
- 生成测试工站 SOP 模板。
- 自动生成 Markdown 分析报告。

## 快速开始

```bash
git clone <repository-url>
cd smart-manufacturing-test-platform
pip install -r requirements.txt
python run_pipeline.py
```

运行后，程序会生成合成测试数据，执行全部分析模块，并将结果写入 `outputs/` 目录。

## 输出文件

- `data/raw/test_records.csv`：合成原始工站测试记录
- `data/processed/clean_test_records.csv`：清洗后的测试记录
- `outputs/reports/station_yield.csv`：工站良率汇总
- `outputs/reports/daily_yield.csv`：每日良率趋势
- `outputs/reports/defect_pareto.csv`：不良 Pareto 表
- `outputs/reports/yield_anomalies.csv`：良率异常检测结果
- `outputs/reports/station_efficiency.csv`：工站瓶颈评分
- `outputs/reports/manufacturing_test_report.md`：自动生成的分析报告
- `outputs/fmea/p_fmea.xlsx`：简化版 P-FMEA 表格
- `outputs/sop/test_station_sop.md`：SOP 模板
- `outputs/charts/*.png`：可视化图表

## 项目结构

```text
smart-manufacturing-test-platform/
  run_pipeline.py
  requirements.txt
  README.md
  PROJECT_OVERVIEW.md
  src/
    data_generator.py
    data_cleaning.py
    yield_analysis.py
    anomaly_detection.py
    efficiency_analysis.py
    visualize.py
    fmea_generator.py
    sop_generator.py
    report_generator.py
  data/
    raw/
    processed/
  outputs/
    charts/
    reports/
    fmea/
    sop/
```

## 分析方法

默认仿真六类测试工站：

- 外观检测
- 电性能测试
- 光学校准
- 固件烧录
- 老化测试
- 终检

每条记录包含产品序列号、批次、工站、治具、操作员、测试程序版本、测试测量值、测试耗时、PASS/FAIL 结果、不良代码、严重度和重测次数。

良率异常检测会将每个工站的每日良率与最近 7 天滚动基线进行比较。当某个工站某日良率低于 3σ 下控制限时，系统会标记该异常，并汇总可疑治具和主要不良模式，辅助后续排查。

## 环境要求

- 推荐 Python 3.11 或更新版本
- pandas
- numpy
- matplotlib
- seaborn
- openpyxl

安装依赖：

```bash
python -m pip install -r requirements.txt
```

## 使用真实数据

默认数据为合成数据，用于可重复演示、本地开发和分析流程验证。如果要接入真实生产测试数据，可以用相同字段结构替换 `data/raw/test_records.csv`，然后运行清洗和分析模块。

## 许可证

本项目使用 MIT License，详见 `LICENSE`。
