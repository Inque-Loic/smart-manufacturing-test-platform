# 项目概览

## 项目目的

Smart Manufacturing Test Platform 是一个面向生产测试数据的轻量级分析流水线。它展示了如何将工站级测试日志转化为工程指标、异常信号、瓶颈排名、P-FMEA 条目、SOP 模板和汇总报告。

项目不绑定具体数据源，内置合成数据生成器，因此完整流程可以在任何本地环境中复现。

## 问题范围

生产测试系统通常会产生大量工站记录。常见的工程分析问题包括：

- 哪个工站的一次通过率最低？
- 哪些不良模式贡献了主要失败数量？
- 某个工站的良率是否相对近期基线发生异常下降？
- 应该优先检查哪个治具或测试程序版本？
- 哪个工站是测试节拍瓶颈？
- 哪些失效模式应该在 P-FMEA 中优先处理？

本项目提供了一套基于结构化测试记录回答这些问题的 Python 实现。

## 处理流程

1. 生成合成工站测试记录。
2. 清洗记录，并派生 `is_fail`、`is_retest`、`test_date` 等字段。
3. 计算良率、重测率、治具表现和测试程序版本表现。
4. 生成不良 Pareto 分析表。
5. 使用滚动基线检测工站良率异常。
6. 根据测试耗时和质量指标计算瓶颈工站评分。
7. 生成图表、P-FMEA 表格、SOP 模板和 Markdown 报告。

## 数据字段

合成数据集包含以下字段：

- `serial_number`
- `batch_id`
- `product_model`
- `station_id`
- `station_name`
- `operator_id`
- `fixture_id`
- `software_version`
- `test_time`
- `voltage`
- `current`
- `temperature`
- `optical_value`
- `test_duration_sec`
- `result`
- `defect_code`
- `defect_desc`
- `severity`
- `retest_count`

## 可扩展方向

- 增加 SQLite 或 PostgreSQL 存储。
- 增加 Streamlit 可视化看板。
- 增加 X-bar/R 图、p 控制图等统计过程控制图。
- 支持从 YAML/JSON 读取测试限值配置。
- 增加实时工站日志接入模式。
- 将报告导出为 HTML 或 PDF。
- 为异常检测和 FMEA 评分增加单元测试。
