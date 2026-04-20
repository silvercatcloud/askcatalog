# 02 Data Schema

## 结构化 JSON 目标
每个产品 JSON 应包含以下字段：

```json
{
  "metadata": {
    "product_id": "product_001",
    "product_name": "一次性闭合夹",
    "source_files": ["一次性闭合夹-说明书-PDF-印刷版.md"],
    "processing_date": "2026-04-20",
    "data_level": "Engineering Level"
  },
  "product": { ... },
  "related_entities": { ... },
  "relationships": { ... },
  "engineering_data": {
    "tolerances": { ... },
    "sterilization": { ... },
    "packaging": { ... },
    "shelf_life": "3年",
    "certifications": { ... }
  },
  "fff_rows": [
    {"param": "精度", "competitor": "±0.5mm", "offer": "±0.2mm", "source": "说明书"}
  ]
}
```

## 关键字段说明

- `metadata.product_id`
  - 唯一产品标识
- `metadata.product_name`
  - 产品中文名称
- `metadata.source_files`
  - 原始 Markdown / PDF 文件名
- `metadata.data_level`
  - `Engineering Level` 或 `Marketing Level`
  - 规则：若存在 `tolerances`、`sterilization`、`packaging` 等关键工程信息，则为 `Engineering Level`

- `product`
  - 原始产品主数据，可包含 `name`, `model`, `company`, `standard`, `specifications` 等
- `related_entities`
  - `materials`, `procedures`, `departments`, `companies`, `standards`
- `relationships`
  - 各类实体间的关联关系，用于知识图谱查询与页面展示

- `engineering_data`
  - `tolerances`: 尺寸、公差、关键参数
  - `sterilization`: 灭菌方式、指标
  - `packaging`: 包装方式、是否无菌、单次使用
  - `shelf_life`: 有效期
  - `certifications`: 注册证、标准认证

- `fff_rows`
  - 参数对比表，用于页面的 FFF/对比分析模块
  - 每一条应包含 `param`、`competitor`、`offer`、`source`

## Raw 输入规范
- `raw_md/` 每个文件应保留原始说明书结构
- 文件名建议与产品名称或型号对齐
- 重要字段需要人工或 agent 标注后提取到 `processed/`
