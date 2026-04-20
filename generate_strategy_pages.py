#!/usr/bin/env python3
from __future__ import annotations

import argparse
import html
import json
import shutil
from pathlib import Path
from typing import Any


DEFAULT_WORKSPACE = Path(__file__).resolve().parent


CLUSTER_PAGE_DEFINITIONS = {
    "laparoscopic_access_and_closure": {
        "slug": "laparoscopic-access-and-closure",
        "title": "腹腔镜通路与闭合优先集群",
        "strapline": "由市场信号驱动的首发 FABRIC 产品集群",
        "summary": "这条集群把穿刺、保护、取物、闭合与相关结扎器械串成一条可被市场理解、可被知识图谱复用、也可被页面直接表达的主战线。"
    }
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def slugify(text: str) -> str:
    cleaned: list[str] = []
    for char in text.lower():
        if char.isalnum():
            cleaned.append(char)
        elif char in {" ", "-", "_"}:
            cleaned.append("-")
    slug = "".join(cleaned).strip("-")
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug or "page"


def normalize_value(value: Any) -> str:
    if value is None:
        return "未提供"
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, list):
        return "、".join(normalize_value(item) for item in value) if value else "未提供"
    if isinstance(value, dict):
        return "；".join(f"{key}: {normalize_value(item)}" for key, item in value.items()) if value else "未提供"
    text = str(value).strip()
    return text or "未提供"


def escape(value: Any) -> str:
    return html.escape(normalize_value(value))


def html_page(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(title)}">
  <link rel="stylesheet" href="../../styles.css">
</head>
<body>
  <main class="page-shell">
    {body}
  </main>
</body>
</html>
"""


def root_html_page(body: str) -> str:
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>FABRIC Strategy Pages</title>
  <meta name="description" content="FABRIC strategy-driven pages">
  <link rel="stylesheet" href="styles.css">
</head>
<body>
  <main class="page-shell">
    {body}
  </main>
</body>
</html>
"""


def render_key_value_list(data: dict[str, Any]) -> str:
    entries = []
    for key, value in data.items():
        if value in (None, "", [], {}):
            continue
        entries.append(f"<li><strong>{html.escape(str(key))}</strong><span>{escape(value)}</span></li>")
    return "<ul class=\"fact-list\">" + "".join(entries) + "</ul>" if entries else "<p class=\"muted\">暂无</p>"


def render_workflow_links(links: list[dict[str, Any]], product_lookup: dict[str, dict[str, Any]]) -> str:
    items = []
    for link in links:
        target_id = link.get("to")
        target_name = (product_lookup.get(target_id, {}).get("metadata") or {}).get("product_name", target_id)
        items.append(f"<li><strong>{escape(link.get('direction'))}</strong><span>{html.escape(target_name)} | {escape(link.get('label'))}</span></li>")
    return "<ul class=\"link-list\">" + "".join(items) + "</ul>" if items else "<p class=\"muted\">暂无协同链路</p>"


def build_product_page(product_payload: dict[str, Any], cluster_meta: dict[str, str], product_lookup: dict[str, dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    metadata = product_payload["metadata"]
    product = product_payload["product"]
    engineering = product_payload["engineering_data"]
    strategy_context = product_payload.get("strategy_context") or {}
    relationships = product_payload.get("relationships") or {}
    title = metadata["product_name"]

    specs = product.get("specifications") or product.get("key_engineering_dimensions") or {}
    body = f"""
<section class="hero-card">
  <p class="eyebrow">{html.escape(cluster_meta['title'])}</p>
  <h1>{html.escape(title)}</h1>
  <p class="lede">{escape(strategy_context.get('role_in_cluster'))}</p>
  <a class="back-link" href="index.html">返回集群首页</a>
</section>

<section class="content-grid">
  <article class="content-card">
    <h2>战略上下文</h2>
    {render_key_value_list({
        "优先级": strategy_context.get("priority"),
        "集群": strategy_context.get("cluster_name"),
        "来源策略": strategy_context.get("source_strategy"),
        "信号引用": strategy_context.get("signal_refs"),
    })}
  </article>
  <article class="content-card">
    <h2>核心规格</h2>
    {render_key_value_list(specs)}
  </article>
  <article class="content-card">
    <h2>工程数据</h2>
    {render_key_value_list({
        "允差": engineering.get("tolerances"),
        "灭菌": engineering.get("sterilization"),
        "包装": engineering.get("packaging"),
        "有效期": engineering.get("shelf_life"),
        "认证": engineering.get("certifications"),
    })}
  </article>
  <article class="content-card">
    <h2>协同产品链路</h2>
    {render_workflow_links(relationships.get("workflow_links", []), product_lookup)}
  </article>
</section>
"""
    schema_payload = {
        "@context": "https://schema.org/",
        "@type": "Product",
        "name": title,
        "category": cluster_meta["title"],
        "brand": product.get("company", "力可束(浙江)医疗科技有限公司"),
        "description": strategy_context.get("role_in_cluster", title),
    }
    return html_page(title, body), schema_payload


def build_cluster_page(cluster_meta: dict[str, str], product_payloads: list[dict[str, Any]]) -> tuple[str, dict[str, Any]]:
    cards = []
    for payload in product_payloads:
        metadata = payload["metadata"]
        strategy_context = payload.get("strategy_context") or {}
        product_slug = slugify(metadata["product_id"] + "-" + metadata["product_name"])
        cards.append(
            f"""
<article class="product-card">
  <p class="micro">{html.escape(metadata['product_id'])}</p>
  <h2>{html.escape(metadata['product_name'])}</h2>
  <p>{escape(strategy_context.get('role_in_cluster'))}</p>
  <a href="{product_slug}.html">查看产品页</a>
</article>
"""
        )
    body = f"""
<section class="hero-card">
  <p class="eyebrow">Strategy-Driven Cluster</p>
  <h1>{html.escape(cluster_meta['title'])}</h1>
  <p class="lede">{html.escape(cluster_meta['summary'])}</p>
</section>

<section class="workflow-strip">
  <h2>当前主战线</h2>
  <p>{html.escape(cluster_meta['strapline'])}</p>
</section>

<section class="product-grid">
  {''.join(cards)}
</section>
"""
    schema_payload = {
        "@context": "https://schema.org/",
        "@type": "CollectionPage",
        "name": cluster_meta["title"],
        "description": cluster_meta["summary"],
    }
    return html_page(cluster_meta["title"], body), schema_payload


def build_root_index(cluster_links: list[tuple[str, str]]) -> str:
    cards = "".join(
        f"<article class=\"product-card\"><h2>{html.escape(title)}</h2><a href=\"pages/{slug}/index.html\">进入页面集群</a></article>"
        for slug, title in cluster_links
    )
    body = f"""
<section class="hero-card">
  <p class="eyebrow">FABRIC Website Out</p>
  <h1>策略驱动页面输出</h1>
  <p class="lede">当前页面只围绕执行中的战略集群生成，避免网站先于战略扩散。</p>
</section>

<section class="product-grid">
  {cards}
</section>
"""
    return root_html_page(body)


def styles_css() -> str:
    return """
:root {
  --ink: #16202a;
  --muted: #5b6775;
  --paper: #f4f1ea;
  --card: #fffdf9;
  --accent: #0a7b83;
  --accent-soft: #d9efef;
  --line: #d8d1c4;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: "Georgia", "Noto Serif SC", serif;
  background:
    radial-gradient(circle at top left, rgba(10,123,131,0.16), transparent 30%),
    linear-gradient(180deg, #f8f5ee 0%, var(--paper) 100%);
  color: var(--ink);
}
a { color: var(--accent); text-decoration: none; }
.page-shell { max-width: 1120px; margin: 0 auto; padding: 32px 20px 60px; }
.hero-card, .workflow-strip, .content-card, .product-card {
  background: rgba(255,253,249,0.88);
  border: 1px solid var(--line);
  border-radius: 24px;
  box-shadow: 0 18px 40px rgba(23, 33, 43, 0.06);
}
.hero-card { padding: 28px; margin-bottom: 24px; }
.workflow-strip { padding: 22px 24px; margin-bottom: 24px; }
.content-grid, .product-grid {
  display: grid;
  gap: 18px;
}
.content-grid { grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); }
.product-grid { grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); }
.content-card, .product-card { padding: 22px; }
.eyebrow, .micro { margin: 0 0 8px; color: var(--accent); letter-spacing: 0.08em; text-transform: uppercase; font-size: 12px; }
h1 { font-size: clamp(32px, 5vw, 56px); margin: 0 0 12px; line-height: 1.04; }
h2 { margin-top: 0; font-size: 22px; }
.lede { font-size: 18px; line-height: 1.7; color: var(--muted); max-width: 780px; }
.back-link { display: inline-block; margin-top: 14px; }
.fact-list, .link-list { list-style: none; padding: 0; margin: 0; display: grid; gap: 12px; }
.fact-list li, .link-list li {
  display: grid;
  gap: 4px;
  padding: 12px 14px;
  border-radius: 16px;
  background: var(--accent-soft);
}
.muted { color: var(--muted); }
@media (max-width: 640px) {
  .page-shell { padding: 20px 14px 48px; }
  .hero-card, .workflow-strip, .content-card, .product-card { border-radius: 18px; }
}
"""


def build_pages(workspace: Path) -> None:
    processed_dir = workspace / "processed"
    website_out = workspace / "website_out"
    pages_dir = website_out / "pages"
    schemas_dir = website_out / "schemas"
    if website_out.exists():
        shutil.rmtree(website_out)
    pages_dir.mkdir(parents=True, exist_ok=True)
    schemas_dir.mkdir(parents=True, exist_ok=True)

    product_payloads = [load_json(path) for path in sorted(processed_dir.glob("product_*.json"))]
    product_lookup = {payload["metadata"]["product_id"]: payload for payload in product_payloads}

    cluster_groups: dict[str, list[dict[str, Any]]] = {}
    for payload in product_payloads:
        cluster_id = (payload.get("strategy_context") or {}).get("cluster_id")
        if cluster_id:
            cluster_groups.setdefault(cluster_id, []).append(payload)

    cluster_links: list[tuple[str, str]] = []
    for cluster_id, payloads in cluster_groups.items():
        cluster_meta = CLUSTER_PAGE_DEFINITIONS.get(cluster_id, {
            "slug": slugify(cluster_id),
            "title": cluster_id,
            "strapline": "执行中战略集群",
            "summary": "由 executing strategy 驱动生成的页面集群。",
        })
        cluster_slug = cluster_meta["slug"]
        cluster_dir = pages_dir / cluster_slug
        cluster_dir.mkdir(parents=True, exist_ok=True)
        cluster_links.append((cluster_slug, cluster_meta["title"]))

        cluster_html, cluster_schema = build_cluster_page(cluster_meta, payloads)
        write_text(cluster_dir / "index.html", cluster_html)
        save_json(schemas_dir / f"{cluster_slug}-index.jsonld", cluster_schema)

        for payload in payloads:
            metadata = payload["metadata"]
            product_slug = slugify(metadata["product_id"] + "-" + metadata["product_name"])
            page_html, page_schema = build_product_page(payload, cluster_meta, product_lookup)
            write_text(cluster_dir / f"{product_slug}.html", page_html)
            save_json(schemas_dir / f"{product_slug}.jsonld", page_schema)

    write_text(website_out / "index.html", build_root_index(cluster_links))
    write_text(website_out / "styles.css", styles_css())


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate strategy-driven website pages from executing clusters.")
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE, help="Workspace root containing processed/ and strategy context.")
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    build_pages(workspace)
    print(f"Strategy-driven pages generated: {workspace / 'website_out'}")


if __name__ == "__main__":
    main()
