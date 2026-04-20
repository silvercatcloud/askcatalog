# 00 Maintenance Guide

## 一句话说明

这个项目是一条可复用的医疗器械产品网站生产线：

`产品 PDF/Markdown -> 结构化知识图谱 -> 策略加权 -> Obsidian 知识库 -> AskCatalog 网站页面`

目标不是手工做一个页面，而是让新产品资料进来后，可以用同一套流程快速生成可搜索、可筛选、可询价的产品网站。

## 最终给用户看到什么

用户打开 `website_out/index.html` 后，可以：

- 搜索产品名称、型号、厂家、资料来源
- 按工程级或市场级数据筛选产品
- 查看产品卡片里的规格、允差、认证、来源
- 进入 `product-detail.html` 查看产品详情和 FFF 对比表
- 在 RFQ 区填写采购方、数量、目标价，形成采购询价快照
- 通过页面联系厂家或进入后续询价流程

## 目录分工

| 目录/文件 | 作用 |
|---|---|
| `raw_md/` | 原始产品资料，通常来自 PDF 转 Markdown |
| `processed/` | 结构化产品 JSON，是网站和知识库的主数据 |
| `strategy_wiki/` | 左脑策略层，存外部市场信号、洞察和执行策略 |
| `obsidian_vault/` | 面向内部阅读的知识图谱 Vault |
| `website_out/` | 最终可打开的网站输出 |
| `design_system/` | ViaSurg 品牌、样式、生成提示词和设计约束 |
| `docs/` | 维护说明、数据规范、Agent Prompt |

## 整体流水线

### 1. 原始资料进入

新产品 PDF 先通过 OCR/MinerU/人工整理变成 Markdown，放入：

```bash
raw_md/
```

当前项目还没有把“PDF -> Markdown”完全内置成自动脚本，所以这一步通常在外部完成。进入本项目时，最好已经是 `.md` 文本。

### 2. 生成结构化产品 JSON

执行：

```bash
python create_product_jsons.py --workspace .
```

输出：

```bash
processed/product_001.json
processed/product_002.json
...
processed/fabric_index.json
```

这些 JSON 记录产品名称、型号、规格、科室、术式、材料、认证、工程参数等。

### 3. 应用策略层

执行：

```bash
python apply_strategy_overlays.py --workspace .
```

它会读取：

```bash
strategy_wiki/strategies/*.json
```

只处理 `status: executing` 的策略。

例如当前策略：

```bash
strategy_wiki/strategies/strat_2026_04_20_cluster_priority.json
```

会把“腹腔镜通路与闭合优先集群”写回到 `processed/*.json`，增加：

- `strategy_context`
- `relationships.workflow_links`
- `strategic_cluster`
- `strategic_priority`

这一步的意义是：网站不是平均展示所有产品，而是按市场策略突出重点产品链。

### 4. 生成内部知识库 Vault

执行：

```bash
python build_obsidian_vault.py --input-dir processed --output-dir obsidian_vault
```

输出：

```bash
obsidian_vault/
```

这里适合内部团队查看产品、科室、术式、材料、厂家之间的关系。

### 5. 生成策略集群页面

执行：

```bash
python generate_strategy_pages.py --workspace .
```

输出：

```bash
website_out/pages/
website_out/schemas/
```

这一步生成的是围绕执行中策略的页面集群，比如“腹腔镜通路与闭合优先集群”。

### 6. 生成 AskCatalog 产品采购站

执行：

```bash
python generate_askcatalog_hub.py --workspace .
```

输出：

```bash
website_out/index.html
website_out/product-detail.html
website_out/styles-viasurg.css
```

这是最终面向用户的产品搜索、详情、RFQ 页面。

兼容旧入口：

```bash
python generate_html_v2.py --workspace .
```

### 7. 校验结构化数据

执行：

```bash
python validate_processed_json.py --workspace .
```

它会检查：

- `processed/product_*.json` 是否字段完整
- `fabric_index.json` 是否和产品文件一致
- `data_level` 是否合法
- strategy overlay 是否结构正确

## 一键执行

最常用命令：

```bash
python run_pipeline.py
```

当前 pipeline 顺序：

1. `create_product_jsons.py`
2. `apply_strategy_overlays.py`
3. `build_obsidian_vault.py`
4. `generate_strategy_pages.py`
5. `generate_askcatalog_hub.py`
6. `validate_processed_json.py`

如果只想重新生成网站页面：

```bash
python generate_askcatalog_hub.py --workspace .
```

如果只想验证数据：

```bash
python validate_processed_json.py --workspace .
```

## 这些 Python 脚本是根据什么来的

这些 `.py` 不是凭空写出来的，它们分别对应项目里的“输入文件、数据规范、策略规范、设计规范”。也就是说：以后要重写或升级脚本，不是直接猜代码，而是先看它对应的依据文件。

| 脚本 | 它根据什么文件生成/维护 | 它负责产出什么 |
|---|---|---|
| `create_product_jsons.py` | `raw_md/` 原始产品 Markdown、`docs/02_data_schema.md` 数据结构说明、`schemas/processed_product.schema.json` 校验结构 | `processed/product_*.json`、`processed/fabric_index.json` |
| `apply_strategy_overlays.py` | `strategy_wiki/strategies/*.json`、`strategy_wiki/strategy_graph.json`、`processed/product_*.json` | 给产品 JSON 写入 `strategy_context`、`workflow_links`、战略优先级 |
| `build_obsidian_vault.py` | `processed/product_*.json`、`processed/fabric_index.json`、策略叠加后的关系字段 | `obsidian_vault/` 内部知识库 |
| `generate_strategy_pages.py` | `strategy_wiki/strategies/*.json`、`processed/fabric_index.json`、`processed/product_*.json` | `website_out/pages/` 策略集群页 |
| `generate_askcatalog_hub.py` | `processed/product_*.json`、`design_system/viasurg/styles-viasurg.css`、`design_system/viasurg/DESIGN.md`、`design_system/GENERATION_PROMPT.md`、`design_system/askcatalog_config.json` | `website_out/index.html`、`website_out/product-detail.html`、`website_out/styles-viasurg.css` |
| `generate_html_v2.py` | 兼容旧入口，内部转调 `generate_askcatalog_hub.py` | 同上 |
| `ingest_signal_bundle.py` | `strategy_wiki/signals/_templates/signal_template.json`、外部信号文件夹，例如 GKP CSV/分析文档 | 标准化的 `strategy_wiki/signals/sig_*.json`，并更新 `strategy_graph.json` |
| `validate_processed_json.py` | `schemas/processed_product.schema.json`、`schemas/fabric_index.schema.json`、`processed/` | 校验产品结构和索引一致性 |
| `run_pipeline.py` | 上面所有脚本的执行顺序 | 一键串起完整生产线 |

更直观地说：

```bash
raw_md/ + docs/02_data_schema.md + schemas/
  -> create_product_jsons.py
  -> processed/*.json

strategy_wiki/signals/ + strategy_wiki/strategies/
  -> ingest_signal_bundle.py / apply_strategy_overlays.py
  -> 带战略上下文的 processed/*.json

processed/*.json + design_system/
  -> generate_askcatalog_hub.py
  -> website_out/
```

## 如果以后要重新生成或改造 Python 脚本

不要只对 AI 说“帮我改脚本”，而是把对应依据一起给它：

### 改产品抽取逻辑

先看：

```bash
raw_md/
docs/02_data_schema.md
schemas/processed_product.schema.json
create_product_jsons.py
```

然后说明：要从说明书里多抽取什么字段，应该落到 JSON 的哪个位置。

### 改策略如何作用到产品

先看：

```bash
strategy_wiki/strategies/
strategy_wiki/strategy_graph.json
processed/product_*.json
apply_strategy_overlays.py
```

然后说明：strategy 里的哪个字段，要写回产品 JSON 的哪个字段。

### 改网站页面

先看：

```bash
design_system/viasurg/DESIGN.md
design_system/GENERATION_PROMPT.md
design_system/viasurg/styles-viasurg.css
design_system/askcatalog_config.json
generate_askcatalog_hub.py
```

然后说明：要改的是视觉样式、页面结构、导航交互、产品卡片，还是 RFQ 流程。

### 改数据校验

先看：

```bash
schemas/processed_product.schema.json
schemas/fabric_index.schema.json
validate_processed_json.py
```

然后说明：哪些字段必须存在，哪些字段允许为空，哪些值只能在固定范围内。

## 新产品 PDF 来了怎么做

推荐流程：

1. 把新 PDF 转成 Markdown
2. 放入 `raw_md/`
3. 更新或扩展 `create_product_jsons.py` 的抽取逻辑，确保新产品能生成 `processed/product_xxx.json`
4. 跑：

```bash
python run_pipeline.py
```

5. 打开：

```bash
website_out/index.html
```

6. 搜索新产品名称或型号，确认能被用户找到
7. 打开详情页，确认规格、参数、来源、询价入口正常

## 一个产品从 PDF 到网页的数据流例子

下面用“`一次性闭合夹`”举一个最小例子。真实项目里文件会更长，但数据流就是这样一层层变形的。

### 1. 用户提供 PDF

用户最开始给的是类似这样的产品说明书 PDF：

```bash
一次性闭合夹-说明书-PDF-印刷版.pdf
```

PDF 里人的阅读内容大概是：

```text
产品名称：一次性闭合夹
型号：JZJ-S、JZJ-M、JZJ-L
规格：S、M、L
颜色：绿色、紫色、金色
适用范围：用于手术中结扎血管、胆囊管或管状组织
适用科室：普外科、泌尿外科、胸外科、妇科
注册证号：国械注准20243020412
厂家：力可束(浙江)医疗科技有限公司
```

### 2. PDF 先被转成 Markdown

进入本项目时，PDF 已经被 OCR/MinerU/人工整理成 Markdown，放在：

```bash
raw_md/1、闭合夹-2025.1.md
```

这时内容还接近原始资料，比较“平”：

```md
## 闭合夹尺寸规格

| 产品型号 | 规格 | 结扎长度mm | 枚/组 | 颜色 |
|---|---|---|---|---|
| JZJ-S | S | 1-3 | 1/2/3/4/5/6pcs | 绿色 |
| JZJ-M | M | 2-7 | 1/2/3/4/5/6pcs | 紫色 |
| JZJ-L | L | 3-10 | 1/2/3/4/5/6pcs | 金色 |

公司：力可束(浙江)医疗科技有限公司
国械注准20243020412

## 使用范围
应用于手术中结扎血管、胆囊管或管状组织。

## 适用科室
普外科、胃肠外科、泌尿外科、胸外科、妇科
```

这一层的特点是：人能读，但程序不好直接搜索、筛选、关联。

### 3. Markdown 被抽取成结构化产品 JSON

执行：

```bash
python create_product_jsons.py --workspace .
```

生成：

```bash
processed/product_001.json
```

它会把原来的平文本拆成机器能理解的字段：

```json
{
  "metadata": {
    "product_id": "product_001",
    "product_name": "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
    "source_files": ["1、闭合夹-2025.1.md"],
    "data_level": "Engineering Level"
  },
  "product": {
    "name": "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
    "models": ["JZJ-S", "JZJ-M", "JZJ-L"],
    "company": "力可束(浙江)医疗科技有限公司",
    "standard": "国械注准20243020412"
  },
  "related_entities": {
    "departments": ["普外科", "泌尿外科", "妇科", "胸外科"],
    "procedures": ["胆囊切除术"],
    "materials": ["惰性进口材料"]
  }
}
```

这一层的变化是：原来一段说明书文字，变成了可查询的产品对象。

### 4. 工程参数被补进 JSON

如果说明书里有灭菌、包装、有效期、允差等信息，会进入：

```json
{
  "engineering_data": {
    "tolerances": {
      "截面宽度": "a(±0.5)mm",
      "夹臂长度": "L(±1.0)mm",
      "夹臂厚度": "t(±0.2)mm"
    },
    "sterilization": {
      "method": "环氧乙烷"
    },
    "packaging": {
      "type": "吸塑盒+透析纸",
      "sterile": true,
      "single_use": true
    },
    "shelf_life": "3年"
  }
}
```

这就是为什么它会被标成：

```json
"data_level": "Engineering Level"
```

如果一个产品只有宣传页，没有这些工程参数，就会是：

```json
"data_level": "Marketing Level"
```

### 5. 产品进入总索引

同时会生成或更新：

```bash
processed/fabric_index.json
```

里面记录这个产品在整个图谱中的位置：

```json
{
  "product_id": "product_001",
  "product_name": "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
  "source_files": [
    "1、闭合夹-2025.1.md",
    "一次性闭合夹-说明书-PDF-印刷版.md"
  ],
  "data_level": "Engineering Level",
  "json_file": "product_001.json"
}
```

这一层的作用是：网站和知识库不用一个个猜产品文件，而是读总索引。

### 6. 策略层把它标成重点产品链的一部分

执行：

```bash
python apply_strategy_overlays.py --workspace .
```

脚本会读取：

```bash
strategy_wiki/strategies/strat_2026_04_20_cluster_priority.json
```

然后给 `product_001.json` 增加战略上下文：

```json
{
  "strategy_context": {
    "cluster_id": "laparoscopic_access_and_closure",
    "cluster_name": "腹腔镜通路与闭合优先集群",
    "priority": "tier_1",
    "role_in_cluster": "补充结扎/闭合场景",
    "source_strategy": "strat_2026_04_20_cluster_priority",
    "signal_refs": ["sig_2026_04_20_gkp_laparoscopic_demand"]
  }
}
```

同时补上它和其他产品的工作流关系：

```json
{
  "workflow_links": [
    {
      "from": "product_001",
      "to": "product_004",
      "relation": "adjacent_support",
      "label": "在腹腔镜链路中作为相关结扎器械补充"
    }
  ]
}
```

这一层的变化是：产品不再只是孤立商品，而是被放进“腹腔镜通路与闭合”这条商业产品链里。

### 7. 生成内部 Obsidian 知识库

执行：

```bash
python build_obsidian_vault.py --input-dir processed --output-dir obsidian_vault
```

生成：

```bash
obsidian_vault/01-产品节点/一次性闭合夹 (DISPOSABLE CLOSING CLIP).md
```

内部知识库里会变成适合团队阅读的形式：

```md
# 一次性闭合夹 (DISPOSABLE CLOSING CLIP)

## 基本信息
- 产品ID：product_001
- 数据等级：Engineering Level
- 厂家：力可束(浙江)医疗科技有限公司
- 注册证号：国械注准20243020412

## 关联实体
- 科室：[[普外科]]、[[泌尿外科]]、[[妇科]]
- 手术：[[胆囊切除术]]
- 材料：[[惰性进口材料]]

## 战略上下文
- 集群：腹腔镜通路与闭合优先集群
- 优先级：tier_1
```

这一层面向内部团队，不是最终用户页面。

### 8. 生成网站页面

执行：

```bash
python generate_askcatalog_hub.py --workspace .
```

生成：

```bash
website_out/index.html
website_out/product-detail.html
website_out/styles-viasurg.css
```

这一层是前端页面生成的重点。它不是手写一个固定 HTML，而是把 `processed/product_001.json` 转成浏览器能直接渲染的 `productCatalog` 数据。

生成脚本内部第一步会扫描：

```bash
processed/product_*.json
```

然后把每个产品压缩成前端需要的字段。以 `product_001` 为例，后端 JSON 里原本是：

```json
{
  "metadata": {
    "product_id": "product_001",
    "product_name": "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
    "data_level": "Engineering Level"
  },
  "product": {
    "models": ["JZJ-S", "JZJ-M", "JZJ-L"],
    "company": "力可束(浙江)医疗科技有限公司",
    "source_file": "1、闭合夹-2025.1.md"
  },
  "strategy_context": {
    "cluster_name": "腹腔镜通路与闭合优先集群",
    "role_in_cluster": "补充结扎/闭合场景"
  },
  "engineering_data": {
    "sterilization": {
      "method": "环氧乙烷"
    }
  }
}
```

`generate_askcatalog_hub.py` 会把它整理成前端产品对象：

```js
{
  id: "product_001",
  name: "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
  model: "JZJ-S",
  company: "力可束(浙江)医疗科技有限公司",
  source_file: "1、闭合夹-2025.1.md",
  data_level: ["Engineering"],
  price: "Request Quote",
  strategy_cluster: "腹腔镜通路与闭合优先集群",
  role: "补充结扎/闭合场景",
  specs: [
    { key: "size", value: "S(小号) / M(中号) / L(大号)" },
    { key: "公差-夹臂长度", value: "L(±1.0)mm" }
  ],
  fffRows: [
    {
      param: "数据等级",
      competitor: "Unverified catalog",
      offer: "Engineering Level",
      source: "product_001"
    },
    {
      param: "灭菌方式",
      competitor: "To be confirmed",
      offer: "环氧乙烷",
      source: "1、闭合夹-2025.1.md"
    }
  ]
}
```

然后这个对象会被直接写进 `website_out/index.html`：

```js
const productCatalog = [
  {
    id: "product_001",
    name: "一次性闭合夹 (DISPOSABLE CLOSING CLIP)",
    model: "JZJ-S",
    company: "力可束(浙江)医疗科技有限公司"
  }
];
```

浏览器打开页面后，前端 JavaScript 会执行：

```js
renderProducts('', 'Engineering');
```

它会根据 `productCatalog` 生成产品卡片。用户看到的不是 JSON，而是这样的页面内容：

```text
一次性闭合夹 (DISPOSABLE CLOSING CLIP)
型号：JZJ-S
厂家：力可束(浙江)医疗科技有限公司
数据等级：Engineering Level
战略集群：腹腔镜通路与闭合优先集群
角色：补充结扎/闭合场景

按钮：
- 查看详情
- 展开 FFF 分析
- 加入 RFQ 询价快照
```

搜索框、筛选按钮、导航下拉、详情页跳转和 RFQ 快照也都来自同一个 `productCatalog`：

```text
搜索产品：按 name / model / company / source_file 过滤
点产品卡：把该产品设为 active，并填充 RFQ 数量
点查看详情：跳到 product-detail.html?id=product_001
点 LOCK SNAPSHOT：把当前产品、采购方、数量、目标价冻结成询价快照
```

详情页不是单独维护一套数据。它同样把完整 `productCatalog` 写进：

```bash
website_out/product-detail.html
```

然后根据 URL 参数取产品：

```text
product-detail.html?id=product_001
```

所以列表页和详情页的数据源是一致的，都是 `processed/product_*.json`。

最后，页面视觉不是写死在 HTML 里，而是从设计系统复制：

```bash
design_system/viasurg/styles-viasurg.css
  -> website_out/styles-viasurg.css
```

因此前端生成链路可以单独总结成：

```bash
processed/product_001.json
  -> generate_askcatalog_hub.py 读取字段
  -> 转成 productCatalog 前端对象
  -> 写入 website_out/index.html
  -> 写入 website_out/product-detail.html
  -> 复制 design_system/viasurg/styles-viasurg.css
  -> 用户在浏览器里搜索、筛选、查看详情、提交 RFQ
```

### 9. 最后一层做校验

执行：

```bash
python validate_processed_json.py --workspace .
```

它会确认：

```text
product_001.json 字段完整
fabric_index.json 能找到 product_001.json
data_level 合法
strategy_context 结构正确
workflow_links 结构正确
```

所以整条链路可以总结成：

```bash
PDF
  -> raw_md/1、闭合夹-2025.1.md
  -> processed/product_001.json
  -> processed/fabric_index.json
  -> strategy_context + workflow_links
  -> obsidian_vault/产品节点.md
  -> website_out/index.html + product-detail.html
  -> 用户搜索、查看、询价
```

## 策略是怎么影响网站的

策略层在：

```bash
strategy_wiki/
```

它分三层：

- `signals/`：外部市场信号，例如 Google Keywords Planner、GSC、GA4、竞品资料
- `insights/`：对信号的解释
- `strategies/`：真正执行的动作

只有 `status: executing` 的 strategy 会进入右脑和网站生成流程。

当前已落地的例子：

```bash
strat_2026_04_20_cluster_priority.json
```

它让系统优先突出：

- 闭合夹
- 筋膜闭合器
- 穿刺器
- 切口保护套
- 取物袋

这条策略来自 GKP 市场信号，说明腹腔镜通路与闭合相关产品具备优先商业价值。

## 样式和品牌怎么维护

不要长期手改：

```bash
website_out/styles-viasurg.css
```

因为它是生成结果，重新生成时会被覆盖。

应该改源文件：

```bash
design_system/viasurg/styles-viasurg.css
design_system/viasurg/DESIGN.md
design_system/GENERATION_PROMPT.md
```

然后重新运行：

```bash
python generate_askcatalog_hub.py --workspace .
```

如果是导航、页面结构、产品卡片结构要变，改：

```bash
generate_askcatalog_hub.py
```

## 当前网站风格

网站采用 ViaSurg Precision Brutalism：

- 黑白强对比
- Surgical Teal `#007a8d`
- Inter 字体
- JetBrains Mono 显示工程数据
- 0px 圆角
- 2px 硬边框
- 无模糊硬阴影

相关规范：

```bash
design_system/viasurg/DESIGN.md
```

## 

> 我们不是手工搭了一个产品网站，而是搭了一条医疗器械产品资料自动转网站的生产线。  
> 产品资料先进入 `raw_md/`，被结构化成 `processed/*.json`，再根据外部市场信号和策略层决定优先展示哪些产品链，最后自动生成可搜索、可筛选、可询价的 AskCatalog 页面。  
> 后续有新产品 PDF 时，只要转成 Markdown 并接入抽取脚本，就能复用同一套 pipeline 快速上线。

## 常见维护场景

### 只改样式

```bash
design_system/viasurg/styles-viasurg.css
python generate_askcatalog_hub.py --workspace .
```

### 新增产品

```bash
raw_md/ 放入新资料
更新 create_product_jsons.py
python run_pipeline.py
```

### 新增市场信号

```bash
strategy_wiki/signals/_inbox/
python ingest_signal_bundle.py --workspace . --bundle-path <path> --signal-id <id> --source <source> --summary <summary>
```

### 检查数据是否坏了

```bash
python validate_processed_json.py --workspace .
```

### 重新生成整站

```bash
python run_pipeline.py
```
