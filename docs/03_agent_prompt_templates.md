# 03 Agent Prompt Templates

## 目的
为未来让 agent 自动生成 `create_product_jsons.py`、`validate_processed_json.py`、`generate_html_v2.py` 提供标准 prompt。

## 生成 product JSON 的 Prompt 模板

```
你是一个数据结构化助手。
输入：
- 原始产品说明文本或 Markdown
- 产品名称、型号、制造商、注册信息
- 关键工程参数和规格

输出：
一个 JSON 对象，包含:
- metadata
- product
- related_entities
- relationships
- engineering_data
- fff_rows

字段要求：
- metadata.product_id: 唯一 id
- metadata.data_level: Engineering Level 或 Marketing Level
- engineering_data.tolerances: 关键尺寸公差
- fff_rows: 对比参数表
```

## 生成静态页面脚本的 Prompt 模板

```
你是一个前端页面生成助手。
输入：
- 结构化 JSON 产品数据
- 需要生成 `website_out/index.html` 和 `website_out/product-detail.html`
- 要支持过滤、搜索、参数矩阵、FFF modal
- 样式必须读取并遵守 `design_system/viasurg/DESIGN.md`
- CSS 源文件应沉淀在 `design_system/viasurg/styles-viasurg.css`
输出：
- 可在浏览器打开的静态 HTML
- 最小 CSS 引用
- 通过 `processed/*.json` 动态渲染产品卡片和详情页
约束：
- 不要直接手改 `website_out/` 作为长期方案；应修改生成脚本或设计系统源文件后重新运行 Python。
- 导航下拉菜单不可存在 hover gap，鼠标从导航项移动到下拉菜单时菜单必须保持可选择。
```

## 数据验证脚本 Prompt 模板

```
你是一个 JSON 验证器。
输入：
- `processed/` 目录下的产品 JSON 文件
- 预期字段模板
输出：
- 发现的字段缺失
- 类型错误
- 非法值
```

## 说明
- 这些模板应说明输入、输出、格式要求
- 让 agent 能直接基于目录结构和目标输出生成脚本
