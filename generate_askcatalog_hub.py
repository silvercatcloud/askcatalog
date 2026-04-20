#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


WORKSPACE = Path(__file__).resolve().parent


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def normalize_models(models: Any) -> str:
    if isinstance(models, list):
        return models[0] if models else "UNKNOWN"
    if isinstance(models, dict):
        for values in models.values():
            if isinstance(values, list) and values:
                return values[0]
        return next(iter(models.keys()), "UNKNOWN")
    return str(models or "UNKNOWN")


def normalize_specs(payload: dict[str, Any]) -> list[dict[str, str]]:
    product = payload.get("product", {})
    engineering = payload.get("engineering_data", {})
    specs: list[dict[str, str]] = []

    raw_specs = product.get("specifications") or product.get("key_engineering_dimensions") or {}
    if isinstance(raw_specs, dict):
        for key, value in list(raw_specs.items())[:5]:
            specs.append({"key": str(key), "value": normalize_value(value)})

    tolerances = engineering.get("tolerances") or {}
    if isinstance(tolerances, dict):
        for key, value in list(tolerances.items())[:4]:
            specs.append({"key": f"公差-{key}", "value": normalize_value(value)})

    if not specs:
        specs.append({"key": "数据等级", "value": payload.get("metadata", {}).get("data_level", "UNKNOWN")})

    return specs[:6]


def normalize_value(value: Any) -> str:
    if value is None:
        return "未提供"
    if isinstance(value, list):
        return " / ".join(normalize_value(item) for item in value)
    if isinstance(value, dict):
        parts = []
        for key, item in value.items():
            parts.append(f"{key}: {normalize_value(item)}")
        return "；".join(parts)
    return str(value)


def product_rows(processed_dir: Path) -> list[dict[str, Any]]:
    rows = []
    for path in sorted(processed_dir.glob("product_*.json")):
        payload = load_json(path)
        metadata = payload["metadata"]
        product = payload["product"]
        engineering = payload.get("engineering_data", {})
        strategy_context = payload.get("strategy_context", {})
        rows.append(
            {
                "id": metadata["product_id"],
                "name": product.get("name", metadata["product_name"]),
                "model": normalize_models(product.get("models")),
                "company": product.get("company", "力可束(浙江)医疗科技有限公司"),
                "source_file": product.get("source_file", ", ".join(metadata.get("source_files", []))),
                "data_level": ["Engineering"] if metadata.get("data_level") == "Engineering Level" else ["Marketing"],
                "defaultPackage": 50,
                "price": "Request Quote",
                "strategy_cluster": strategy_context.get("cluster_name", ""),
                "role": strategy_context.get("role_in_cluster", ""),
                "specs": normalize_specs(payload),
                "fffRows": [
                    {
                        "param": "数据等级",
                        "competitor": "Unverified catalog",
                        "offer": metadata.get("data_level", "UNKNOWN"),
                        "source": metadata.get("product_id", ""),
                    },
                    {
                        "param": "灭菌方式",
                        "competitor": "To be confirmed",
                        "offer": normalize_value((engineering.get("sterilization") or {}).get("method")),
                        "source": product.get("source_file", ""),
                    },
                ],
            }
        )
    return rows


def nav_html() -> str:
    return """
<nav class="sticky-header">
  <div class="nav-brand">ViaSurg AskCatalog</div>
  <div class="nav-container">
    <div class="nav-dropdown">
      <span>参数矩阵</span>
      <div class="dropdown-menu">
        <div class="dropdown-column">
          <strong>尺寸规格</strong>
          <span onclick="filterBySpec('size', 'S')">S(小号)</span>
          <span onclick="filterBySpec('size', 'M')">M(中号)</span>
          <span onclick="filterBySpec('size', 'L')">L(大号)</span>
        </div>
        <div class="dropdown-column">
          <strong>核心材质</strong>
          <span onclick="filterBySpec('material', 'stainless')">医用不锈钢</span>
          <span onclick="filterBySpec('material', 'titanium')">钛合金</span>
          <span onclick="filterBySpec('material', 'polyethylene')">聚乙烯</span>
        </div>
        <div class="dropdown-column">
          <strong>合规认证</strong>
          <span onclick="filterBySpec('cert', 'guo-xie')">国械注准</span>
          <span onclick="filterBySpec('cert', 'fda')">FDA 510(k)</span>
          <span onclick="filterBySpec('cert', 'ce')">CE 标记</span>
        </div>
      </div>
    </div>
    <div class="nav-dropdown">
      <span>临床术式</span>
      <div class="dropdown-menu">
        <div class="dropdown-column">
          <strong>腹腔镜通路与闭合</strong>
          <span onclick="filterByProcedure('closure-clip')">一次性闭合夹</span>
          <span onclick="filterByProcedure('fascia-closure')">筋膜闭合器</span>
          <span onclick="filterByProcedure('trocar')">穿刺器</span>
        </div>
        <div class="dropdown-column">
          <strong>微创手术</strong>
          <span onclick="filterByProcedure('retrieval-bag')">取物袋</span>
          <span onclick="filterByProcedure('wound-protector')">切口保护套</span>
        </div>
      </div>
    </div>
    <div class="nav-dropdown">
      <span>合规库</span>
      <div class="dropdown-menu">
        <div class="dropdown-column">
          <strong>认证标准</strong>
          <span onclick="filterByCompliance('iso13485')">ISO 13485</span>
          <span onclick="filterByCompliance('iso10993')">ISO 10993-1</span>
          <span onclick="filterByCompliance('yyt0316')">YY/T 0316</span>
        </div>
        <div class="dropdown-column">
          <strong>法规要求</strong>
          <span onclick="filterByCompliance('registration')">医疗器械注册</span>
          <span onclick="filterByCompliance('biocompatibility')">生物相容性测试</span>
          <span onclick="filterByCompliance('clinical-trials')">临床试验</span>
        </div>
      </div>
    </div>
  </div>
  <div class="nav-spacer"></div>
  <button class="theme-toggle" id="themeToggle"><span id="themeIcon">DARK</span></button>
</nav>
"""


def generate_index(products: list[dict[str, Any]]) -> str:
    products_js = json.dumps(products, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AskCatalog HUB - GTOS</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles-viasurg.css">
</head>
<body>
{nav_html()}
<section class="hero">
  <h1>AskCatalog HUB</h1>
  <p>工程级采购平台 | GTOS 全球贸易数字操作系统</p>
</section>
<div class="page-wrapper">
  <div class="content-main">
    <div class="search-section">
      <label class="search-label">搜索产品</label>
      <input type="text" id="searchInput" class="search-input" placeholder="型号、名称、公司...">
      <div class="filter-section">
        <button class="filter-button" onclick="clearSearch()">清空</button>
        <button class="filter-button active" onclick="filterByDataLevel('Engineering')">工程级</button>
        <button class="filter-button" onclick="filterByDataLevel('Marketing')">市场级</button>
      </div>
    </div>
    <div id="productContainer" class="product-grid"></div>
  </div>
  <aside class="rfq-sidebar">
    <h3>RFQ</h3>
    <div class="form-group">
      <label class="form-label">采购方</label>
      <select id="domainSelect" class="form-select">
        <option value="healthcare">Healthcare</option>
        <option value="surgery">Surgery Center</option>
        <option value="distributor">Distributor</option>
      </select>
    </div>
    <div class="form-group">
      <label class="form-label">数量（件）</label>
      <input type="number" id="quantityInput" class="form-input" value="1" min="1">
    </div>
    <div class="form-group">
      <label class="form-label">目标价(USD)</label>
      <input type="number" id="targetPriceInput" class="form-input">
    </div>
    <button class="btn btn-primary" onclick="lockSnapshot()" style="width:100%">LOCK SNAPSHOT</button>
    <div id="consoleLog" class="console-log"></div>
  </aside>
</div>
<div id="fffModal" class="modal">
  <div class="modal-content">
    <div class="modal-header">
      <h2 id="modalTitle">FFF 等效性分析</h2>
      <div class="modal-close" onclick="closeModal()">&times;</div>
    </div>
    <div id="modalBody"></div>
  </div>
</div>
<script>
const productCatalog = {products_js};

function initTheme() {{
  applyTheme(localStorage.getItem('theme') || 'light');
}}
function applyTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  document.getElementById('themeIcon').textContent = theme === 'light' ? 'DARK' : 'LIGHT';
}}
function toggleTheme() {{
  const current = document.documentElement.getAttribute('data-theme') || 'light';
  applyTheme(current === 'light' ? 'dark' : 'light');
}}
function clearSearch() {{
  document.getElementById('searchInput').value = '';
  renderProducts('', 'Engineering');
}}
function filterByDataLevel(level) {{
  renderProducts(document.getElementById('searchInput').value, level);
}}
function filterBySpec(type, value) {{
  const query = value.toLowerCase();
  renderFilteredProducts(productCatalog.filter(p => JSON.stringify(p.specs).toLowerCase().includes(query)));
}}
function filterByProcedure(procedure) {{
  const map = {{
    'closure-clip': '闭合夹',
    'fascia-closure': '筋膜',
    'trocar': '穿刺',
    'retrieval-bag': '取物袋',
    'wound-protector': '切口保护'
  }};
  renderFilteredProducts(productCatalog.filter(p => p.name.includes(map[procedure] || procedure)));
}}
function filterByCompliance(compliance) {{
  renderProducts('', 'Engineering');
}}
function renderProducts(query = '', level = 'Engineering') {{
  let filtered = productCatalog.filter(p => p.data_level.includes(level));
  if (query.trim()) {{
    const q = query.toLowerCase();
    filtered = filtered.filter(p => p.name.toLowerCase().includes(q) || p.model.toLowerCase().includes(q) || p.company.toLowerCase().includes(q) || p.source_file.toLowerCase().includes(q));
  }}
  renderFilteredProducts(filtered);
}}
function renderFilteredProducts(products) {{
  const container = document.getElementById('productContainer');
  container.innerHTML = '';
  if (!products.length) {{
    container.innerHTML = '<div class="no-results">未找到符合条件的产品</div>';
    return;
  }}
  products.forEach((product, index) => {{
    const card = document.createElement('article');
    card.className = `product-card ${{index === 0 ? 'active' : ''}}`;
    card.id = `card-${{product.id}}`;
    const specsHtml = product.specs.map(s => `<li><strong>${{s.key}}</strong><span>${{s.value}}</span></li>`).join('');
    card.innerHTML = `
      <span class="product-badge">${{product.data_level[0]}} DATA</span>
      <h3>${{product.name}}</h3>
      <div class="product-spec">型号: <strong>${{product.model}}</strong></div>
      <div class="product-spec-label">制造商</div>
      <div class="product-spec">${{product.company}}</div>
      <div class="product-spec-label">战略角色</div>
      <div class="product-spec">${{product.role || product.strategy_cluster || '未绑定策略'}}</div>
      <div class="product-spec-label">参数</div>
      <ul class="mini-specs">${{specsHtml}}</ul>
      <button class="btn btn-action" onclick="viewProductDetail('${{product.id}}')">查看详情</button>
    `;
    card.addEventListener('click', e => {{
      if (e.target.closest('.btn')) return;
      document.querySelectorAll('.product-card').forEach(el => el.classList.remove('active'));
      card.classList.add('active');
      document.getElementById('quantityInput').value = product.defaultPackage || 1;
    }});
    container.appendChild(card);
  }});
}}
function viewProductDetail(productId) {{
  window.location.href = `product-detail.html?id=${{encodeURIComponent(productId)}}`;
}}
function lockSnapshot() {{
  const activeCard = document.querySelector('.product-card.active');
  const productId = activeCard ? activeCard.id.replace('card-', '') : null;
  const product = productCatalog.find(p => p.id === productId) || productCatalog[0];
  const snapshot = Object.freeze({{
    timestamp: new Date().toISOString(),
    requester: {{
      domain: document.getElementById('domainSelect').value,
      quantity: document.getElementById('quantityInput').value,
      targetPrice: document.getElementById('targetPriceInput').value || null
    }},
    product
  }});
  console.log('SNAPSHOT LOCKED', snapshot);
  const consoleDiv = document.getElementById('consoleLog');
  consoleDiv.classList.add('visible');
  consoleDiv.innerHTML = `<div class="console-log-entry">SNAPSHOT LOCKED</div><div class="console-log-entry">PRODUCT: ${{product.name}}</div>`;
}}
document.addEventListener('DOMContentLoaded', () => {{
  initTheme();
  renderProducts('', 'Engineering');
  document.getElementById('searchInput').addEventListener('input', e => renderProducts(e.target.value, 'Engineering'));
  document.getElementById('themeToggle').addEventListener('click', toggleTheme);
}});
</script>
</body>
</html>
"""


def generate_detail(products: list[dict[str, Any]]) -> str:
    products_js = json.dumps(products, ensure_ascii=False, indent=2)
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>产品详情 - AskCatalog HUB</title>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="styles-viasurg.css">
</head>
<body>
{nav_html()}
<section class="product-detail-hero">
  <div class="container">
    <a href="index.html" class="back-link">返回产品列表</a>
    <div id="productDetailContent"></div>
  </div>
</section>
<script>
const productCatalog = {products_js};
function initTheme() {{ applyTheme(localStorage.getItem('theme') || 'light'); }}
function applyTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  localStorage.setItem('theme', theme);
  document.getElementById('themeIcon').textContent = theme === 'light' ? 'DARK' : 'LIGHT';
}}
function toggleTheme() {{
  const current = document.documentElement.getAttribute('data-theme') || 'light';
  applyTheme(current === 'light' ? 'dark' : 'light');
}}
function getUrlParameter(name) {{
  return new URLSearchParams(window.location.search).get(name) || '';
}}
function renderProductDetail() {{
  const productId = getUrlParameter('id');
  const product = productCatalog.find(p => p.id === productId) || productCatalog[0];
  const specsHtml = product.specs.map(s => `<li><strong>${{s.key}}:</strong> ${{s.value}}</li>`).join('');
  const fffHtml = `<table class="comparison-table"><thead><tr><th>参数</th><th>竞品</th><th>我们的 Offer</th></tr></thead><tbody>${{product.fffRows.map(row => `<tr><td>${{row.param}}</td><td>${{row.competitor}}</td><td>${{row.offer}} <span class="pdf-chip">${{row.source}}</span></td></tr>`).join('')}}</tbody></table>`;
  document.getElementById('productDetailContent').innerHTML = `
    <div class="product-header">
      <span class="product-badge">${{product.data_level[0]}} DATA</span>
      <h1>${{product.name}}</h1>
      <div class="product-meta">
        <div class="meta-item">型号: <strong>${{product.model}}</strong></div>
        <div class="meta-item">制造商: ${{product.company}}</div>
        <div class="meta-item">包装: ${{product.defaultPackage}} 件/包</div>
        <div class="meta-item">价格: ${{product.price}}</div>
      </div>
    </div>
    <div class="product-content">
      <div class="product-section"><h2>产品参数</h2><ul class="product-specs">${{specsHtml}}</ul></div>
      <div class="product-section"><h2>FFF 等效性分析</h2><p class="section-intro">与竞品进行技术参数对比分析，展示我们的产品优势。</p>${{fffHtml}}</div>
      <div class="product-actions"><button class="btn btn-primary" onclick="alert('RFQ 已进入询价流程')">发起询价</button><a class="btn btn-secondary" href="index.html">返回列表</a></div>
    </div>`;
}}
function filterBySpec() {{ window.location.href = 'index.html'; }}
function filterByProcedure() {{ window.location.href = 'index.html'; }}
function filterByCompliance() {{ window.location.href = 'index.html'; }}
document.addEventListener('DOMContentLoaded', () => {{
  initTheme();
  renderProductDetail();
  document.getElementById('themeToggle').addEventListener('click', toggleTheme);
}});
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate AskCatalog HUB from processed product data and ViaSurg design assets.")
    parser.add_argument("--workspace", type=Path, default=WORKSPACE)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    output_dir = workspace / "website_out"
    output_dir.mkdir(parents=True, exist_ok=True)

    products = product_rows(workspace / "processed")
    (output_dir / "index.html").write_text(generate_index(products), encoding="utf-8")
    (output_dir / "product-detail.html").write_text(generate_detail(products), encoding="utf-8")
    shutil.copyfile(workspace / "design_system" / "viasurg" / "styles-viasurg.css", output_dir / "styles-viasurg.css")
    print(f"AskCatalog HUB generated: {output_dir}")


if __name__ == "__main__":
    main()
