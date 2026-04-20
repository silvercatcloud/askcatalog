#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


DEFAULT_WORKSPACE = Path(__file__).resolve().parent
VALID_LEVELS = {"Engineering Level", "Marketing Level"}
REQUIRED_TOP_LEVEL_KEYS = {"metadata", "product", "related_entities", "relationships", "engineering_data"}
REQUIRED_ENTITY_GROUPS = {"materials", "procedures", "departments", "companies", "standards"}
REQUIRED_RELATION_GROUPS = {"manufactured_by", "used_in", "applicable_in", "contains_material", "complies_with"}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def expect(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def validate_product_file(path: Path) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    payload = load_json(path)

    missing = REQUIRED_TOP_LEVEL_KEYS - payload.keys()
    expect(not missing, f"{path.name}: 缺少顶层字段 {sorted(missing)}", errors)

    metadata = payload.get("metadata", {})
    product = payload.get("product", {})
    related = payload.get("related_entities", {})
    relationships = payload.get("relationships", {})
    engineering = payload.get("engineering_data", {})

    expect(metadata.get("product_id") == product.get("id"), f"{path.name}: metadata.product_id 与 product.id 不一致", errors)
    expect(metadata.get("data_level") in VALID_LEVELS, f"{path.name}: metadata.data_level 非法", errors)
    expect(isinstance(metadata.get("source_files"), list), f"{path.name}: metadata.source_files 必须是数组", errors)

    missing_groups = REQUIRED_ENTITY_GROUPS - related.keys()
    expect(not missing_groups, f"{path.name}: related_entities 缺少 {sorted(missing_groups)}", errors)
    missing_rel_groups = REQUIRED_RELATION_GROUPS - relationships.keys()
    expect(not missing_rel_groups, f"{path.name}: relationships 缺少 {sorted(missing_rel_groups)}", errors)

    for key in REQUIRED_ENTITY_GROUPS:
        if key in related:
            expect(isinstance(related[key], list), f"{path.name}: related_entities.{key} 必须是数组", errors)

    for key in REQUIRED_RELATION_GROUPS:
        if key in relationships:
            expect(isinstance(relationships[key], list), f"{path.name}: relationships.{key} 必须是数组", errors)
            for item in relationships[key]:
                expect(isinstance(item, dict), f"{path.name}: relationships.{key} 项必须是对象", errors)
                if isinstance(item, dict):
                    expect(all(field in item for field in ("from", "to", "type")), f"{path.name}: relationships.{key} 项缺少 from/to/type", errors)

    workflow_links = relationships.get("workflow_links", [])
    expect(isinstance(workflow_links, list), f"{path.name}: relationships.workflow_links 必须是数组", errors)
    for item in workflow_links:
        expect(isinstance(item, dict), f"{path.name}: workflow_links 项必须是对象", errors)
        if isinstance(item, dict):
            expect(all(field in item for field in ("from", "to", "type", "relation", "direction", "label")), f"{path.name}: workflow_links 项字段不完整", errors)

    expect(isinstance(engineering.get("tolerances", {}), dict), f"{path.name}: engineering_data.tolerances 必须是对象", errors)
    expect(isinstance(engineering.get("sterilization", {}), dict), f"{path.name}: engineering_data.sterilization 必须是对象", errors)
    expect(isinstance(engineering.get("packaging", {}), dict), f"{path.name}: engineering_data.packaging 必须是对象", errors)
    expect(isinstance(engineering.get("certifications", {}), dict), f"{path.name}: engineering_data.certifications 必须是对象", errors)

    strategy_context = payload.get("strategy_context")
    if strategy_context is not None:
        expect(isinstance(strategy_context, dict), f"{path.name}: strategy_context 必须是对象", errors)
        if isinstance(strategy_context, dict):
            required_strategy_fields = {"cluster_id", "cluster_name", "priority", "role_in_cluster", "source_strategy", "signal_refs"}
            missing_strategy = required_strategy_fields - strategy_context.keys()
            expect(not missing_strategy, f"{path.name}: strategy_context 缺少 {sorted(missing_strategy)}", errors)
            expect(isinstance(strategy_context.get("signal_refs", []), list), f"{path.name}: strategy_context.signal_refs 必须是数组", errors)

    return payload, errors


def validate_index_file(index_path: Path, product_payloads: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    index_payload = load_json(index_path)

    for key in ("metadata", "products_index", "data_categories", "processing_status"):
        expect(key in index_payload, f"fabric_index.json: 缺少字段 {key}", errors)

    products_index = index_payload.get("products_index", [])
    expect(isinstance(products_index, list), "fabric_index.json: products_index 必须是数组", errors)

    indexed_ids = set()
    engineering_count = 0
    marketing_count = 0

    for record in products_index:
        expect(isinstance(record, dict), "fabric_index.json: products_index 项必须是对象", errors)
        if not isinstance(record, dict):
            continue
        product_id = record.get("product_id")
        indexed_ids.add(product_id)
        expect(product_id in product_payloads, f"fabric_index.json: 找不到对应产品 {product_id}", errors)
        if product_id in product_payloads:
            payload = product_payloads[product_id]
            expect(record.get("product_name") == payload["metadata"].get("product_name"), f"fabric_index.json: {product_id} 的 product_name 与产品文件不一致", errors)
            expect(record.get("data_level") == payload["metadata"].get("data_level"), f"fabric_index.json: {product_id} 的 data_level 与产品文件不一致", errors)
        if record.get("data_level") == "Engineering Level":
            engineering_count += 1
        if record.get("data_level") == "Marketing Level":
            marketing_count += 1

    expect(indexed_ids == set(product_payloads.keys()), "fabric_index.json: products_index 与实际 product_*.json 集合不一致", errors)

    status = index_payload.get("processing_status", {})
    expect(status.get("total_products") == len(product_payloads), "fabric_index.json: processing_status.total_products 不正确", errors)
    expect(status.get("engineering_level") == engineering_count, "fabric_index.json: processing_status.engineering_level 不正确", errors)
    expect(status.get("marketing_level") == marketing_count, "fabric_index.json: processing_status.marketing_level 不正确", errors)

    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate FABRIC processed JSON outputs.")
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE, help="Workspace root containing processed/.")
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    processed_dir = workspace / "processed"
    product_files = sorted(processed_dir.glob("product_*.json"))
    if not product_files:
        raise FileNotFoundError(f"未找到 product_*.json: {processed_dir}")

    all_errors: list[str] = []
    product_payloads: dict[str, dict[str, Any]] = {}
    for path in product_files:
        payload, errors = validate_product_file(path)
        product_payloads[payload.get("metadata", {}).get("product_id", path.stem)] = payload
        all_errors.extend(errors)

    all_errors.extend(validate_index_file(processed_dir / "fabric_index.json", product_payloads))

    if all_errors:
        print("VALIDATION FAILED")
        for error in all_errors:
            print(f"- {error}")
        sys.exit(1)

    print(f"VALIDATION OK: {len(product_files)} product files and fabric_index.json passed.")


if __name__ == "__main__":
    main()
