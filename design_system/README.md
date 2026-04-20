# AskCatalog HUB - 工程化生成流程

## 概述

本项目遵循 **工程化设计方法**，通过配置文件 + Python脚本驱动来生成 AskCatalog HUB 前端页面，而非手工编写代码。

项目采用 **ViaSurg 精密布鲁主义设计系统** 作为UI/UX约束。

## 项目结构

```
fabric_kg_workspace/
├── design_system/                          ← 设计系统中心
│   ├── viasurg/
│   │   ├── DESIGN.md                       ← ViaSurg 完整规范文档
│   │   └── theme_tokens.json               ← 设计令牌 (用于CSS生成)
│   │
│   ├── askcatalog_config.json              ← AskCatalog HUB 配置
│   ├── GENERATION_PROMPT.md                ← 代码生成指引 (给AI)
│   └── README.md                           ← 本文件
│
├── generate_askcatalog_hub.py              ← 生成脚本 (核心)
├── generate_html_v2.py                     ← 兼容入口，转调 generate_askcatalog_hub.py
├── run_pipeline.py                         ← 流程驱动脚本 (已集成)
│
└── website_out/
    ├── index.html                           ← 🎯 生成的页面
    └── styles-viasurg.css                   ← 🎯 生成的样式
```

## 工作流程

### 1️⃣ 设计约束定义

所有设计规范保存在 `design_system/` 目录：

| 文件 | 用途 |
|------|------|
| `viasurg/DESIGN.md` | 完整的设计系统文档：色彩、排版、间距、组件规范 |
| `viasurg/theme_tokens.json` | 可机器读取的设计令牌 (CSS变量源) |
| `askcatalog_config.json` | AskCatalog HUB 功能配置 |
| `GENERATION_PROMPT.md` | AI代码生成指引 (开发人员参考) |

### 2️⃣ 生成脚本执行

```bash
# 方式 A: 单独生成 AskCatalog HUB
python generate_askcatalog_hub.py --workspace .

# 方式 B: 整合到完整流程
python run_pipeline.py  # 包括AskCatalog生成
python run_pipeline.py --skip-askcatalog  # 跳过AskCatalog
```

### 3️⃣ 脚本逻辑

```python
# generate_askcatalog_hub.py 的核心流程：

1. load_json(askcatalog_config.json)        ← 读配置
2. load_json(theme_tokens.json)             ← 读设计令牌
3. generate_viasurg_css(theme_tokens)       ← 从令牌生成CSS
4. generate_askcatalog_html(config)         ← 从配置生成HTML
5. write_text(website_out/styles-viasurg.css)
6. write_text(website_out/index.html)       ← 输出到web_out
```

### 4️⃣ 输出文件

```
website_out/
├── index.html              ← 3370 行完整HTML (包含所有JS)
├── styles-viasurg.css      ← 1200+ 行CSS (主题切换 + 全组件)
└── pages/                  ← 保留原有集群页面
    └── laparoscopic-access-and-closure/
```

## 设计系统集成

### 主题令牌工作流

```
theme_tokens.json (定义)
         ↓
generate_viasurg_css() (处理)
         ↓
:root { --surgical-teal: #007a8d; ... }
[data-theme="dark"] { ... }
         ↓
styles-viasurg.css (输出)
         ↓
<html data-theme="light|dark"> (运行时切换)
```

### CSS变量系统

- **明亮主题** (默认): `data-theme="light"`
  - `--bg-primary: #ffffff`
  - `--text-primary: #090e17` (Surgical Onyx)
  - `--border-color: #e4e4e7`

- **暗黑主题**: `data-theme="dark"`
  - `--bg-primary: #050505` (Abyss Black)
  - `--text-primary: #ffffff`
  - `--border-color: #2d2d30`

- **品牌色** (两主题相同):
  - `--surgical-teal: #007a8d`
  - `--teal-hover: #006373`

## 配置驱动生成

### askcatalog_config.json 结构

```json
{
  "name": "AskCatalog HUB",
  "design_system": "viasurg",
  "features": {
    "navigation": {
      "sticky_header": true,
      "parameter_matrix": {              ← 定义导航下拉列表
        "columns": [
          { "name": "尺寸规格", ... },
          { "name": "核心材质", ... },
          { "name": "合规认证", ... }
        ]
      },
      "theme_toggle": true
    },
    "product_grid": {
      "show_fff_analysis": true,        ← 控制FFF表格显示
      "show_tooltips": true
    },
    "rfq_sidebar": {
      "sticky": true,
      "fields": [...]                   ← 定义RFQ表单字段
    },
    "snapshot_locking": {
      "enabled": true,
      "method": "Object.freeze"
    }
  },
  "default_products": [...]             ← 硬编码的示例产品
}
```

### 配置到代码映射

在 `generate_askcatalog_html()` 中：

```python
def generate_askcatalog_html(config: dict, default_products: list) -> str:
    # 从config提取特性配置
    nav_sticky = config["features"]["navigation"]["sticky_header"]
    has_theme_toggle = config["features"]["navigation"]["theme_toggle"]
    rfq_sticky = config["features"]["rfq_sidebar"]["sticky"]
    
    # 从config生成导航菜单HTML
    dropdown_columns = config["features"]["navigation"]["parameter_matrix"]["columns"]
    dropdown_html = "\n".join([
        f'<div class="dropdown-column"><strong>{col["name"]}</strong>'
        f'{"".join([f"<span>{v}</span>" for v in col["values"]])}</div>'
        for col in dropdown_columns
    ])
    
    # 从default_products生成产品数据JSON
    products_json = json.dumps(default_products, ensure_ascii=False)
    
    # 最终HTML模板中嵌入products_json
    return f"...{html.replace('{products_json}', products_json)}..."
```

## 代码修改示例

### 修改产品数据

编辑 `design_system/askcatalog_config.json`:

```json
{
  "default_products": [
    {
      "id": "product_puncture",
      "name": "一次性穿刺器",
      "model": "PT-58",
      "company": "力可束(浙江)医疗科技有限公司",
      "defaultPackage": 15,              ← 修改默认包装数量
      "price": "USD 12.80 / unit",       ← 修改价格
      ...
    }
  ]
}
```

然后重新运行：
```bash
python generate_askcatalog_hub.py --workspace .
```

新的HTML会自动生成，包含更新的产品数据。

### 修改设计令牌

编辑 `design_system/viasurg/theme_tokens.json`:

```json
{
  "themes": {
    "light": {
      "colors": {
        "brand": {
          "surgical_teal": "#007a8d",    ← 修改品牌色
          "teal_hover": "#006373"
        }
      }
    }
  }
}
```

重新生成CSS：
```bash
python generate_askcatalog_hub.py --workspace .
```

新的CSS会根据令牌自动生成。

## AI集成指引

若要用AI (Claude/ChatGPT) 生成新功能：

### 输入

1. 读取 `design_system/GENERATION_PROMPT.md`
2. 读取 `design_system/askcatalog_config.json`
3. 描述新需求

### 例子

> "根据 GENERATION_PROMPT.md 和当前配置，为AskCatalog HUB添加一个'高级搜索'过滤面板。
> - 布局：右侧弹出式面板
> - 过滤字段：价格范围、认证类型、制造商
> - 样式：遵循 ViaSurg 设计系统"

### 输出

AI会生成：
- 修改的 `askcatalog_config.json` (新增过滤配置)
- 修改的 `generate_askcatalog_hub.py` (新增生成逻辑)
- 对应的HTML/CSS代码

然后：
```bash
python generate_askcatalog_hub.py --workspace .
```

### 优点

✅ 配置驱动，易于修改
✅ Python脚本可追溯，版本控制友好
✅ 设计约束集中管理 (viasurg/)
✅ AI生成可复用、可维护
✅ 支持端到端的工程化流程

## 运行指南

### 首次生成

```bash
# 确保在 fabric_kg_workspace 目录
cd c:\Users\silvercat\Desktop\fabric_kg_workspace

# 执行完整流程 (包括AskCatalog)
python run_pipeline.py

# 或单独生成
python generate_askcatalog_hub.py --workspace .
```

### 输出验证

```bash
# 检查文件是否生成
ls website_out/

# 应该看到：
# - index.html (3000+ 行)
# - styles-viasurg.css (1200+ 行)
```

### 浏览

```
file:///c:/Users/silvercat/Desktop/fabric_kg_workspace/website_out/index.html
```

浏览器中验证：
- ✅ 导航栏悬停显示下拉菜单
- ✅ 3个产品卡片正确显示
- ✅ 搜索框实时过滤
- ✅ RFQ侧边栏出现
- ✅ 点击卡片填充数量
- ✅ 主题切换按钮工作
- ✅ LOCK SNAPSHOT按钮生成快照

## 文件关系图

```
┌─ viasurg/DESIGN.md ────────────────────┐
│  (完整规范文档)                        │
└────────────────┬──────────────────────┘
                 │
                 ▼
┌─ viasurg/theme_tokens.json ────────────┐
│  {colors, typography, spacing}         │
└────────────────┬──────────────────────┘
                 │
                 ▼
┌─ askcatalog_config.json ───────────────┐
│  {features, default_products}          │
└────────────────┬──────────────────────┘
                 │
       ┌─────────┴──────────┐
       ▼                    ▼
┌─ GENERATION_PROMPT.md  generate_askcatalog_hub.py ─┐
│  (AI指引)               (Python脚本)                │
└─────────────────┬────────────────────────────────┘
                  │
      ┌───────────┴──────────────┐
      ▼                          ▼
 website_out/styles-viasurg.css  website_out/index.html
 (1200+ 行 CSS)                   (3000+ 行 HTML+JS)
```

## 故障排除

### Q: 生成的CSS没有应用新颜色？

A: 确保修改了 `theme_tokens.json`，然后重新运行脚本。

### Q: HTML中嵌入的产品数据不对？

A: 检查 `askcatalog_config.json` 中的 `default_products` 数组。

### Q: 主题切换不工作？

A: 检查浏览器的 DevTools → Elements，是否有 `data-theme="dark"` 属性。

### Q: 脚本报错 `FileNotFoundError`？

A: 确保在 `fabric_kg_workspace/` 目录运行；或指定 `--workspace` 参数。

## 版本历史

| 版本 | 日期 | 内容 |
|------|------|------|
| 1.0 | 2026-04-20 | 初始版本：ViaSurg设计系统 + AskCatalog配置驱动生成 |

## 维护清单

- [ ] 修改配置时更新对应的 DESIGN.md 文档
- [ ] 新增CSS变量时同时更新 theme_tokens.json
- [ ] 修改Python脚本时保持向后兼容
- [ ] 定期验证主题切换是否正常工作
- [ ] 保持 GENERATION_PROMPT.md 与实现同步

---

**立足工程化，驱动可维护的前端生成流程。**
