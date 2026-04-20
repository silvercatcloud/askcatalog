# AskCatalog HUB - 代码生成提示词

## 上下文

你正在为 FABRIC KG 项目生成一个工程级采购平台 **AskCatalog HUB**。

该平台是 **全球贸易数字操作系统 (GTOS)** 的前端控制台，需要严格遵循 **ViaSurg 精密布鲁主义设计系统**。

## 设计约束 (Non-Negotiable)

### 色彩系统 (Light Theme)
- 主背景：`#ffffff` (Titanium White)
- 文字主色：`#090e17` (Surgical Onyx)
- 文字次色：`#475569` (Slate Steel)
- 边框色：`#e4e4e7` (Border Core)
- 品牌色：`#007a8d` (Surgical Teal)
- 暗黑主题：反转背景，保持品牌色不变

### 暗黑主题
- 主背景：`#050505` (Abyss Black)
- 次背景：`#1c1c1e` (Surface Gray)
- 文字主色：`#ffffff`
- 边框色：`#2d2d30`

### 排版
- **Display**: Inter, 80px, Weight 800, Letter-spacing -2.4px, Line-height 1.05
- **Heading**: Inter, 24px, Weight 600, Letter-spacing -0.48px
- **Body**: Inter, 16px, Weight 400
- **Mono/Data**: JetBrains Mono, 14px, Weight 500, Tabular Numerals

### 几何
- 边框圆角：`0px` (完全锐角)
- 组件阴影：硬质偏移 `6px 6px 0px 0px #090e17` (无模糊)
- 深层阴影：`12px 12px 0px 0px #090e17`
- 按钮悬停：`translateY(-2px)` + 硬质阴影

### 间距 (8px base scale)
- XS: 4px, SM: 8px, MD: 16px, LG: 24px, XL: 32px
- 2XL: 48px, 3XL: 64px, 4XL: 96px

## 功能需求

### 1. 页面结构
```
┌─────────────────────────────────────────────┐
│  [Logo] AskCatalog HUB  [📋 参数▼]  [主题]  │  ← 粘性导航
├─────────────────────────────────────────────┤
│  Hero Section                                │
├────────────────────────────┬─────────────────┤
│  搜索 & 产品网格           │   RFQ 侧边栏    │
│                             │   （粘性）      │
│  ┌──────┐ ┌──────┐          │                 │
│  │产品1 │ │产品2 │          │ 📝 RFQ 安全区  │
│  └──────┘ └──────┘          │                 │
│  ┌──────┐                   │ 采购方: ______  │
│  │产品3 │                   │ 数量:   ______  │
│  └──────┘                   │ 价格:   ______  │
│                             │                 │
│  [FFF分析表格]             │ 🔒 LOCK       │
│                             │ SNAPSHOT      │
│                             │                 │
└────────────────────────────┴─────────────────┘
```

### 2. 导航栏
- 粘性定位，顶部 64px 高
- 左侧：Logo + 品牌文本
- 中间：参数矩阵下拉菜单（3列网格）
  - 列1: 尺寸规格 (3.0mm, 5.0mm, 5.8mm, 8.0mm, 10mm)
  - 列2: 核心材质 (医用不锈钢, 钛合金, 聚乙烯, 聚酯, Nylon)
  - 列3: 合规认证 (FDA 510(k), CE标记, ISO 13485, 中国CFI, 已认证)
- 右侧：主题切换按钮（🌙/☀️）
- 严禁在 `.nav-dropdown` 与 `.dropdown-menu` 之间留下 hover 间隙；`.dropdown-menu` 必须紧贴触发区域，例如 `top: 100%; margin-top: 0;`，否则鼠标移动到下拉菜单时会消失。
- 导航与 CTA 的可见文案避免 emoji，保持 ViaSurg 的 clinical / industrial 语气。

### 3. Hero Section
- 大标题：`AskCatalog HUB`
- 副标题：`工程级采购平台 | 全球贸易数字操作系统（GTOS）`
- 描述：`🔍 支持产品等效性分析、快照锁定与RFQ流程`
- 背景：主题色（亮色/暗色）

### 4. 搜索 & 过滤
- 输入框：完整宽度，占位符 "输入产品名称或型号... 例如：穿刺器、JZJ-M"
- 搜索字段：name, model, company, source_file (case-insensitive)
- 过滤按钮：
  - "清空搜索" (清除输入)
  - "工程级数据" (默认选中，显示active状态)

### 5. 产品卡片网格
- 响应式 Grid：自适应宽度，最小 280px
- 每张卡片包含：
  - 徽章：`工程级数据`
  - 产品名称 (h3)
  - 型号：`型号: PT-58`
  - 制造商标签 + 公司名
  - 参数规格列表 (mini-specs):
    ```
    穿刺套管内径  5.8 mm
    器械长度     150 mm
    针头材质     医用不锈钢 SS316L
    ```
  - 默认包装：`15 件/包`
  - 价格：`USD 12.80 / unit`
  - 按钮：`📊 展开 FFF 分析`
  - 展开式 FFF 表格（默认第一张卡片展开）

### 6. FFF 分析表格
- 表名：`Fast Format Flexibility` (快速格式灵活性)
- 3列：参数 | 竞品 | 我们的 Offer
- 每行显示：
  - 参数名
  - 竞品规格
  - 我们的规格 + PDF 标记：`<span class="pdf-chip">PDF</span>` （可悬停显示源坐标）
- 示例：
  ```
  参数              竞品          我们的 Offer
  穿刺套管内径      5.8 mm        5.8 mm (±0.3-0) [PDF]
  器械长度          148-152 mm    150.0 ± 1.0 mm [PDF]
  灭菌方式          EO Gas        EO Gas + 后处理 [PDF]
  ```

### 7. RFQ 侧边栏 (粘性)
- 宽度：320px
- 标题：`📝 RFQ 安全区`
- 表单字段：
  1. **采购方域名** (下拉):
     - Healthcare Org
     - Surgery Center
     - Hospital Network
     - Clinic Group
  2. **数量（件）** (数字输入):
     - 默认值：1
     - 点击产品卡片时自动填充 (product.defaultPackage)
     - 占位符："默认：1"
  3. **目标价格** (可选):
     - USD/件
     - 支持小数点 (step 0.01)
     - 占位符："可选"
  4. **提交按钮**: `🔒 SUBMIT & LOCK SNAPSHOT`
     - 背景：Surgical Teal
     - 宽度：100%
     - 点击动作：
       1. 收集当前RFQ数据
       2. 调用 deepFreeze() 冻结对象
       3. 输出到浏览器 console
       4. 在侧边栏显示快照确认卡片
       5. 弹窗提示成功

### 8. 主题切换
- 按钮位置：导航栏右侧
- 图标：🌙(暗黑) / ☀️(明亮)
- 标签：暗黑 / 明亮
- 交互：
  - 点击切换主题
  - 保存到 localStorage 为 'theme'
  - 应用 CSS `[data-theme="light|dark"]` 伪类
  - 所有颜色立即过渡效果 (0.3s)

## 代码结构

### HTML 架构
```html
<nav class="sticky-header"><!-- 导航 --></nav>
<section class="hero"><!-- Hero --></section>
<div class="page-wrapper">
  <div class="content-main">
    <div class="search-section"><!-- 搜索 --></div>
    <div id="productContainer" class="product-grid"><!-- 产品卡片 --></div>
  </div>
  <aside class="rfq-sidebar"><!-- RFQ --></aside>
</div>
<footer><!-- 尾部 --></footer>
```

### JavaScript 功能
1. **initTheme()** - 初始化主题 (localStorage)
2. **toggleTheme()** - 切换主题并保存
3. **renderProducts(query, dataLevel)** - 渲染产品网格
4. **toggleFFF(productId)** - 展开/收起FFF表格
5. **showTooltip(text, event)** - PDF标记悬停提示
6. **clearSearch()** - 清空搜索框
7. **filterByDataLevel(level)** - 按数据级别过滤
8. **deepFreeze(obj)** - 递归冻结对象
9. **lockSnapshot()** - 锁定快照并输出（核心功能）

### CSS 主题变量
```css
:root {
  --bg-primary: #ffffff;
  --bg-secondary: #f4f4f5;
  --text-primary: #090e17;
  --text-secondary: #475569;
  --border-color: #e4e4e7;
  --surgical-teal: #007a8d;
  /* ... 等 */
}

[data-theme="dark"] {
  --bg-primary: #050505;
  --bg-secondary: #1c1c1e;
  --text-primary: #ffffff;
  --text-secondary: #94a3b8;
  --border-color: #2d2d30;
  /* ... */
}
```

## 产品数据格式

产品对象结构：
```javascript
{
  id: "product_puncture",
  name: "一次性穿刺器",
  model: "PT-58",
  company: "力可束(浙江)医疗科技有限公司",
  source_file: "product_004_puncture_device.json",
  data_level: "Engineering Level",
  defaultPackage: 15,
  price: "USD 12.80 / unit",
  specs: [
    { key: "穿刺套管内径", value: "5.8 mm" },
    { key: "器械长度", value: "150 mm" },
    { key: "针头材质", value: "医用不锈钢 SS316L" }
  ],
  fffRows: [
    { param: "...", competitor: "...", offer: "...", source: "Page N, [x,y,w,h]" },
    // ...
  ]
}
```

## 快照锁定对象结构

```javascript
const snapshot = {
  snapshotType: "LockedTradeSnapshot",
  timestamp: "2026-04-20T14:30:00.000Z",
  requester: {
    domain: "healthcare",      // 来自下拉选择
    quantity: 15,              // 来自数量输入
    targetPrice: 12.00         // 来自价格输入或null
  },
  query: "穿刺器",            // 搜索查询
  products: [
    {
      name: "一次性穿刺器",
      model: "PT-58",
      company: "力可束...",
      price: "USD 12.80 / unit",
      defaultPackage: 15,
      fffAnalysis: [/* ...行数据... */]
    }
  ]
};

// deepFreeze(snapshot) 后不可修改
Object.freeze(snapshot); // 递归冻结所有嵌套属性
```

## 交互流程

### 页面加载
1. ✅ 初始化主题 (localStorage)
2. ✅ 加载产品数据 (hardcoded or from /processed/)
3. ✅ 渲染默认3张产品卡片
4. ✅ 第一张卡片展开FFF表格
5. ✅ RFQ数量自动填充第一个产品的defaultPackage

### 用户搜索
1. 输入查询词
2. 实时过滤产品 (name/model/company/source_file)
3. 重新渲染网格
4. 关闭所有FFF表格
5. (可选) 首个结果自动展开FFF

### 用户点击产品卡片
1. ✅ 卡片加 active 样式
2. ✅ RFQ数量字段自动填充为 product.defaultPackage
3. ✅ (可选) 自动展开该卡片的FFF表格

### 用户点击LOCK SNAPSHOT
1. 收集 RFQ 表单数据
2. 收集当前活跃产品列表
3. 构建 snapshot 对象
4. deepFreeze() 冻结
5. console.log() 输出到浏览器console
6. 在侧边栏显示快照摘要卡片
7. alert() 成功提示

### 用户切换主题
1. 点击主题按钮
2. 切换 data-theme 属性
3. CSS 变量自动应用 (transitions)
4. localStorage.setItem('theme', nextTheme)

## 输出文件

### 最终输出位置
```
fabric_kg_workspace/
├── website_out/
│   ├── index.html                    ← AskCatalog HUB 主页
│   ├── styles-viasurg.css            ← ViaSurg 设计系统CSS
│   └── pages/
│       └── laparoscopic-access-and-closure/
│           └── index.html             ← 集群页面（保留）
│
├── design_system/
│   ├── viasurg/
│   │   ├── DESIGN.md                 ← ViaSurg标准文档
│   │   └── theme_tokens.json         ← 设计令牌
│   └── askcatalog_config.json         ← 配置
```

## 注意事项

✅ **必须**
- 严格遵循 ViaSurg 精密布鲁主义美学
- 所有组件使用 0px 边框圆角
- 硬质阴影代替模糊阴影
- 完整的明亮/暗黑主题支持
- 产品卡片点击填充RFQ主动
- 快照对象必须使用 Object.freeze() 冻结
- 浏览器 console 输出快照详情

❌ **禁止**
- 使用软阴影 (blur)
- 使用圆角 (> 0px 除外必要情况)
- 多个品牌色
- 默认灰色背景
- 单主题（必须双主题）

## 示例调用

若Python脚本调用此生成逻辑：
```python
from pathlib import Path
import json

config = json.loads(Path("design_system/askcatalog_config.json").read_text(encoding="utf-8"))
design = Path("design_system/viasurg/DESIGN.md").read_text(encoding="utf-8")
theme_tokens = json.loads(Path("design_system/viasurg/theme_tokens.json").read_text(encoding="utf-8"))

# 使用这些数据生成 website_out/index.html 和 website_out/styles-viasurg.css
```

---

## 版本历史
- v1.0 (2026-04-20): 初始规范，ViaSurg + AskCatalog 整合
