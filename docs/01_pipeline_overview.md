# 01 Pipeline Overview

## 目标
建立一套可复用的 PDF/markdown -> 结构化 JSON -> 静态网页 的自动化流程。

## 核心目录
- `raw_md/`
  - 原始产品说明书的 Markdown 文档
  - 如果未来需要可另建 `raw_pdf/` 存放原始 PDF
- `processed/`
  - 结构化产品数据输出
  - 含 `batch1_fabric_kg.json`、`batch2_fabric_kg.json` 以及后续生成的 `product_*.json`
- `website_out/`
  - 最终静态页面输出
- `design_system/`
  - 设计变量、生成配置、主题 token 等支持文件
- `docs/`
  - 流程说明、数据规范、agent prompt 模板、页面输出说明

## 核心脚本
- `create_product_jsons.py`
  - 从批量数据提取单产品 JSON
  - 支持 `processed/` 数据结构化、标准化
- `validate_processed_json.py`
  - 检查 `processed/` JSON 结构一致性
- `apply_strategy_overlays.py`
  - 可选：叠加策略标签与商业信号
- `generate_html_v2.py`
  - 负责读取结构化 JSON，生成 `website_out/` 静态页面
- `run_pipeline.py`
  - 统一执行入口，可选择性跳过阶段

## 执行顺序
1. 生成或更新 `raw_md/` 中的产品说明文档
2. `python create_product_jsons.py --workspace .`
3. `python validate_processed_json.py --workspace .`
4. （可选）`python apply_strategy_overlays.py --workspace .`
5. `python generate_html_v2.py --workspace .`
6. 打开 `website_out/index.html` 进行验证

## 备注
- `raw_md/` 为输入层，不放生成文档或报告。
- `docs/` 为说明层，用于定义规则、流程、agent 指南。
