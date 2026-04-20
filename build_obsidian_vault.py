from __future__ import annotations

import argparse
import json
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_WORKSPACE = Path(__file__).resolve().parent
INPUT_DIR = DEFAULT_WORKSPACE / "processed"
OUTPUT_DIR = DEFAULT_WORKSPACE / "obsidian_vault"


DIR_INDEX = "00-索引控制台"
DIR_PRODUCTS = "01-产品节点"
DIR_MATERIALS = "02-材质中枢"
DIR_PROCEDURES = "03-临床术式"
DIR_DEPARTMENTS = "04-应用科室"
DIR_COMPANIES = "05-生产厂家"

VAULT_DIRS = [
    DIR_INDEX,
    DIR_PRODUCTS,
    DIR_MATERIALS,
    DIR_PROCEDURES,
    DIR_DEPARTMENTS,
    DIR_COMPANIES,
]


@dataclass
class EntityNode:
    name: str
    category: str
    data: dict[str, Any] = field(default_factory=dict)
    products: set[str] = field(default_factory=set)


def resolve_workspace_path(path_str: str) -> Path:
    raw = Path(path_str)
    if raw.exists():
        return raw

    cleaned = str(path_str).replace("\\", "/").strip()
    if cleaned.startswith("/fabric_kg_workspace/"):
        relative = cleaned.replace("/fabric_kg_workspace/", "", 1)
        candidate = Path.cwd() / relative
        if candidate.exists() or not raw.is_absolute():
            return candidate

    if cleaned.startswith("fabric_kg_workspace/"):
        relative = cleaned.replace("fabric_kg_workspace/", "", 1)
        return Path.cwd() / relative

    return raw


def ensure_dirs(output_dir: Path) -> None:
    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for directory in VAULT_DIRS:
        (output_dir / directory).mkdir(parents=True, exist_ok=True)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, content: str) -> None:
    path.write_text(content.strip() + "\n", encoding="utf-8")


def slugify_filename(name: str) -> str:
    sanitized = re.sub(r'[<>:"/\\|?*]', "_", name).strip()
    sanitized = re.sub(r"\s+", " ", sanitized)
    return sanitized or "未命名节点"


def normalize_value(value: Any) -> str:
    if value is None:
        return "未提供"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, list):
        items = [normalize_value(item) for item in value if item not in (None, "", [], {})]
        return "、".join(items) if items else "未提供"
    if isinstance(value, dict):
        items = []
        for key, item in value.items():
            if item in (None, "", [], {}):
                continue
            items.append(f"{key}: {normalize_value(item)}")
        return "；".join(items) if items else "未提供"

    text = str(value).strip()
    if not text or text.lower() in {"none", "null", "n/a", "na"}:
        return "未提供"
    return text


def yaml_escape(value: Any) -> str:
    text = normalize_value(value)
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def wikilink(directory: str, name: str) -> str:
    filename = slugify_filename(name)
    return f"[[{directory}/{filename}|{name}]]"


def bullet_list(items: list[str], empty_text: str = "暂无") -> str:
    if not items:
        return f"- {empty_text}"
    return "\n".join(f"- {item}" for item in items)


def render_key_values(data: dict[str, Any], preferred_order: list[str] | None = None) -> str:
    if not data:
        return "- 暂无"

    ordered_keys: list[str] = []
    seen: set[str] = set()
    for key in preferred_order or []:
        if key in data and key not in seen:
            ordered_keys.append(key)
            seen.add(key)
    for key in data:
        if key not in seen:
            ordered_keys.append(key)

    lines = []
    for key in ordered_keys:
        value = data.get(key)
        if value in (None, "", [], {}):
            continue
        lines.append(f"- **{key}**: {normalize_value(value)}")
    return "\n".join(lines) if lines else "- 暂无"


def extract_product_payload(data: dict[str, Any]) -> dict[str, Any]:
    product = data.get("product") or {}
    metadata = data.get("metadata") or {}
    engineering = data.get("engineering_data") or {}
    related = data.get("related_entities") or {}
    relationships = data.get("relationships") or {}

    return {
        "metadata": metadata,
        "product": product,
        "engineering_data": engineering,
        "related_entities": related,
        "relationships": relationships,
    }


def extract_name(entity: dict[str, Any], fallback: str = "未命名") -> str:
    for key in ("name", "product_name", "title", "label"):
        value = entity.get(key)
        if value:
            return str(value).strip()
    return fallback


def collect_entities(
    product_data: list[dict[str, Any]],
) -> tuple[
    dict[str, EntityNode],
    dict[str, EntityNode],
    dict[str, EntityNode],
    dict[str, EntityNode],
]:
    materials: dict[str, EntityNode] = {}
    procedures: dict[str, EntityNode] = {}
    departments: dict[str, EntityNode] = {}
    companies: dict[str, EntityNode] = {}

    entity_maps = {
        "materials": materials,
        "procedures": procedures,
        "departments": departments,
        "companies": companies,
    }

    for data in product_data:
        payload = extract_product_payload(data)
        product = payload["product"]
        product_name = extract_name(product)
        related = payload["related_entities"]

        for group_name, target_map in entity_maps.items():
            for entity in related.get(group_name, []) or []:
                entity_name = extract_name(entity)
                node = target_map.setdefault(
                    entity_name,
                    EntityNode(name=entity_name, category=group_name, data=dict(entity)),
                )
                node.products.add(product_name)
                for key, value in entity.items():
                    if key not in node.data or node.data[key] in (None, "", [], {}):
                        node.data[key] = value

        company_name = normalize_value(product.get("company"))
        if company_name != "未提供":
            node = companies.setdefault(
                company_name,
                EntityNode(name=company_name, category="companies", data={"name": company_name}),
            )
            node.products.add(product_name)

        for material_name in infer_names_from_relationships(data, "contains_material"):
            node = materials.setdefault(
                material_name,
                EntityNode(name=material_name, category="materials", data={"name": material_name}),
            )
            node.products.add(product_name)

    return materials, procedures, departments, companies


def infer_names_from_relationships(data: dict[str, Any], relation_key: str) -> list[str]:
    payload = extract_product_payload(data)
    related = payload["related_entities"]
    relationships = payload["relationships"]
    relation_records = relationships.get(relation_key, []) or []

    if not relation_records:
        return []

    id_to_name: dict[str, str] = {}
    for group_name in ("materials", "procedures", "departments", "companies", "standards"):
        for entity in related.get(group_name, []) or []:
            entity_id = entity.get("id")
            name = extract_name(entity, "")
            if entity_id and name:
                id_to_name[str(entity_id)] = name

    names: list[str] = []
    for relation in relation_records:
        target_id = str(relation.get("to", "")).strip()
        if target_id in id_to_name:
            names.append(id_to_name[target_id])
    return names


def build_frontmatter(product: dict[str, Any], engineering: dict[str, Any]) -> str:
    models = product.get("models", [])
    certifications = engineering.get("certifications", {})
    lines = [
        "---",
        f"型号: {yaml_escape(models)}",
        f"Tolerances: {yaml_escape(engineering.get('tolerances'))}",
        f"Shelf_life: {yaml_escape(engineering.get('shelf_life'))}",
        f"国际认证状态: {yaml_escape((certifications or {}).get('international'))}",
        "---",
    ]
    return "\n".join(lines)


def build_product_markdown(data: dict[str, Any]) -> tuple[str, str]:
    payload = extract_product_payload(data)
    metadata = payload["metadata"]
    product = payload["product"]
    engineering = payload["engineering_data"]
    related = payload["related_entities"]
    relationships = payload["relationships"]
    strategy_context = data.get("strategy_context") or {}

    product_name = extract_name(product, metadata.get("product_name", "未命名产品"))
    materials = [wikilink(DIR_MATERIALS, extract_name(item)) for item in related.get("materials", []) or []]
    procedures = [wikilink(DIR_PROCEDURES, extract_name(item)) for item in related.get("procedures", []) or []]
    departments = [wikilink(DIR_DEPARTMENTS, extract_name(item)) for item in related.get("departments", []) or []]

    company_name = normalize_value(product.get("company"))
    company_link = wikilink(DIR_COMPANIES, company_name) if company_name != "未提供" else "未提供"

    models = [str(item) for item in (product.get("models") or [])]
    product_specs = product.get("specifications") or {}
    tolerances = engineering.get("tolerances") or {}
    certifications = engineering.get("certifications") or {}
    workflow_links = relationships.get("workflow_links") or []
    workflow_items = [
        f"{normalize_value(link.get('direction'))} -> {normalize_value(link.get('to'))}: {normalize_value(link.get('label'))}"
        for link in workflow_links
    ]

    content = f"""
{build_frontmatter(product, engineering)}

# {product_name}

## 基础信息
- **产品ID**: {normalize_value(product.get("id") or metadata.get("product_id"))}
- **产品类型**: {normalize_value(product.get("type"))}
- **型号**: {normalize_value(models)}
- **生产厂家**: {company_link}
- **注册标准/备案**: {normalize_value(product.get("standard"))}
- **源文件**: {normalize_value(product.get("source_file") or metadata.get("source_files"))}

## 战略上下文
{render_key_values(
    {
        "战略集群": strategy_context.get("cluster_name"),
        "优先级": strategy_context.get("priority"),
        "集群角色": strategy_context.get("role_in_cluster"),
        "来源策略": strategy_context.get("source_strategy"),
    }
)}

## 材质中枢关联
{bullet_list(materials, "未识别到材质节点")}

## 手术链路关联
### 临床术式
{bullet_list(procedures, "未识别到术式节点")}

### 应用科室
{bullet_list(departments, "未识别到科室节点")}

### 协同产品链路
{bullet_list(workflow_items, "暂无协同产品链路")}

## 产品规格
{render_key_values(product_specs)}

## 工程数据
### 物理公差
{render_key_values(tolerances)}

### 灭菌与包装
{render_key_values(
    {
        "灭菌方式": (engineering.get("sterilization") or {}).get("method"),
        "灭菌指标": (engineering.get("sterilization") or {}).get("indicator"),
        "包装形式": (engineering.get("packaging") or {}).get("type"),
        "无菌": (engineering.get("packaging") or {}).get("sterile"),
        "一次性使用": (engineering.get("packaging") or {}).get("single_use"),
        "有效期": engineering.get("shelf_life"),
    }
)}

### 认证状态
{render_key_values(
    {
        "国际认证状态": certifications.get("international"),
        "国内认证状态": certifications.get("domestic"),
    }
)}

## 导航
- 返回总览: [[{DIR_INDEX}/产品总览|产品总览]]
- 查看手术全链路: [[{DIR_INDEX}/手术全链路图谱|手术全链路图谱]]
"""
    return product_name, content


def build_material_markdown(node: EntityNode) -> str:
    products = sorted(wikilink(DIR_PRODUCTS, name) for name in node.products)
    attributes = dict(node.data)
    attributes.pop("used_in", None)
    attributes.pop("applicable_products", None)
    attributes.pop("source_file", None)
    attributes.pop("source_files", None)

    return f"""
# {node.name}

## 节点说明
{render_key_values(attributes, preferred_order=['name', 'type', 'material_status', 'description'])}

## 关联产品
{bullet_list(products, "暂无关联产品")}

## 导航
- 返回产品总览: [[{DIR_INDEX}/产品总览|产品总览]]
- 返回材质中枢: [[{DIR_INDEX}/手术全链路图谱|手术全链路图谱]]
"""


def build_procedure_markdown(node: EntityNode) -> str:
    products = sorted(wikilink(DIR_PRODUCTS, name) for name in node.products)
    return f"""
# {node.name}

## 术式说明
{render_key_values(dict(node.data), preferred_order=['name', 'type', 'description'])}

## 相关产品
{bullet_list(products, "暂无关联产品")}

## 导航
- 返回手术全链路: [[{DIR_INDEX}/手术全链路图谱|手术全链路图谱]]
"""


def build_department_markdown(node: EntityNode) -> str:
    products = sorted(wikilink(DIR_PRODUCTS, name) for name in node.products)
    return f"""
# {node.name}

## 科室说明
{render_key_values(dict(node.data), preferred_order=['name', 'type', 'description'])}

## 适用产品
{bullet_list(products, "暂无关联产品")}

## 导航
- 返回手术全链路: [[{DIR_INDEX}/手术全链路图谱|手术全链路图谱]]
"""


def build_company_markdown(node: EntityNode) -> str:
    products = sorted(wikilink(DIR_PRODUCTS, name) for name in node.products)
    attributes = dict(node.data)
    attributes.pop("products", None)
    attributes.pop("source_files", None)
    return f"""
# {node.name}

## 厂家介绍
{render_key_values(
    attributes,
    preferred_order=['name', 'type', 'address', 'sales_phone', 'service_phone', 'description'],
)}

## 关联产品
{bullet_list(products, "暂无关联产品")}

## 导航
- 返回产品总览: [[{DIR_INDEX}/产品总览|产品总览]]
"""


def build_product_index(product_names: list[str]) -> str:
    product_links = [wikilink(DIR_PRODUCTS, name) for name in sorted(product_names)]
    return f"""
# 产品总览

## GTOS 医疗器械 FABRIC 产品索引
{bullet_list(product_links, "暂无产品")}

## 使用说明
- 产品页中已自动关联材质、术式、科室与生产厂家。
- 可结合 Obsidian 的 Dataview 插件读取产品页 YAML 元数据。
- 可通过下方链路图谱快速跳转到材质中枢与临床路径节点。

## 快速入口
- 手术全链路图谱: [[{DIR_INDEX}/手术全链路图谱|手术全链路图谱]]
"""


def build_graph_index(
    materials: dict[str, EntityNode],
    procedures: dict[str, EntityNode],
    departments: dict[str, EntityNode],
    companies: dict[str, EntityNode],
    strategy_summary: list[dict[str, Any]],
) -> str:
    material_links = [wikilink(DIR_MATERIALS, name) for name in sorted(materials)]
    procedure_links = [wikilink(DIR_PROCEDURES, name) for name in sorted(procedures)]
    department_links = [wikilink(DIR_DEPARTMENTS, name) for name in sorted(departments)]
    company_links = [wikilink(DIR_COMPANIES, name) for name in sorted(companies)]
    strategy_items = [
        f"{normalize_value(item.get('cluster_name'))} ({normalize_value(item.get('priority'))}) <- {normalize_value(item.get('strategy_name'))}"
        for item in strategy_summary
    ]

    return f"""
# 手术全链路图谱

## 当前战略优先集群
{bullet_list(strategy_items, "暂无战略优先集群")}

## 材质中枢
{bullet_list(material_links, "暂无材质节点")}

## 临床术式
{bullet_list(procedure_links, "暂无术式节点")}

## 应用科室
{bullet_list(department_links, "暂无科室节点")}

## 生产厂家
{bullet_list(company_links, "暂无厂家节点")}

## 使用建议
- 从材质页进入，可查看该材质汇聚到哪些产品。
- 从术式页进入，可查看某类手术对应的器械集合。
- 从科室页进入，可快速浏览科室常用产品。
"""


def generate_vault(input_dir: Path, output_dir: Path) -> None:
    index_data = load_json(input_dir / "fabric_index.json")
    product_files = sorted(input_dir.glob("product_*.json"))
    product_data = [load_json(path) for path in product_files]
    strategy_summary = index_data.get("strategy_summary") or []

    ensure_dirs(output_dir)

    materials, procedures, departments, companies = collect_entities(product_data)
    product_names: list[str] = []

    for data in product_data:
        product_name, content = build_product_markdown(data)
        product_names.append(product_name)
        write_text(output_dir / DIR_PRODUCTS / f"{slugify_filename(product_name)}.md", content)

    for name, node in sorted(materials.items()):
        write_text(output_dir / DIR_MATERIALS / f"{slugify_filename(name)}.md", build_material_markdown(node))

    for name, node in sorted(procedures.items()):
        write_text(output_dir / DIR_PROCEDURES / f"{slugify_filename(name)}.md", build_procedure_markdown(node))

    for name, node in sorted(departments.items()):
        write_text(output_dir / DIR_DEPARTMENTS / f"{slugify_filename(name)}.md", build_department_markdown(node))

    for name, node in sorted(companies.items()):
        write_text(output_dir / DIR_COMPANIES / f"{slugify_filename(name)}.md", build_company_markdown(node))

    write_text(output_dir / DIR_INDEX / "产品总览.md", build_product_index(product_names))
    write_text(
        output_dir / DIR_INDEX / "手术全链路图谱.md",
        build_graph_index(materials, procedures, departments, companies, strategy_summary),
    )

    summary = {
        "source_project": (index_data.get("metadata") or {}).get("project"),
        "total_products": len(product_names),
        "total_materials": len(materials),
        "total_procedures": len(procedures),
        "total_departments": len(departments),
        "total_companies": len(companies),
    }
    write_text(
        output_dir / DIR_INDEX / "Vault构建摘要.md",
        "# Vault构建摘要\n\n" + render_key_values(summary),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build an Obsidian vault from FABRIC processed JSON files.")
    parser.add_argument("--input-dir", type=Path, default=INPUT_DIR, help="Directory containing fabric_index.json and product_*.json files.")
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR, help="Directory to write the Obsidian vault into.")
    args = parser.parse_args()

    input_dir = resolve_workspace_path(str(args.input_dir))
    output_dir = resolve_workspace_path(str(args.output_dir))

    if not input_dir.exists():
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")
    if not (input_dir / "fabric_index.json").exists():
        raise FileNotFoundError(f"未找到 fabric_index.json: {input_dir / 'fabric_index.json'}")

    generate_vault(input_dir=input_dir, output_dir=output_dir)
    print(f"Obsidian Vault 已生成: {output_dir}")


if __name__ == "__main__":
    main()
