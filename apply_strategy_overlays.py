#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_WORKSPACE = Path(__file__).resolve().parent


CLUSTER_DEFINITIONS: dict[str, dict[str, Any]] = {
    "strat_2026_04_20_cluster_priority": {
        "cluster_id": "laparoscopic_access_and_closure",
        "cluster_name": "腹腔镜通路与闭合优先集群",
        "signal_refs": ["sig_2026_04_20_gkp_laparoscopic_demand"],
        "product_roles": {
            "product_004": "建立手术通路",
            "product_005": "保护切口并维持暴露",
            "product_006": "取出标本组织",
            "product_003": "闭合深层筋膜",
            "product_001": "补充结扎/闭合场景",
        },
        "workflow_edges": [
            {
                "from": "product_004",
                "to": "product_005",
                "relation": "next_step",
                "label": "建立通路后保护切口",
            },
            {
                "from": "product_005",
                "to": "product_006",
                "relation": "next_step",
                "label": "切口保护后进入标本取出",
            },
            {
                "from": "product_006",
                "to": "product_003",
                "relation": "next_step",
                "label": "标本取出后闭合筋膜",
            },
            {
                "from": "product_001",
                "to": "product_004",
                "relation": "adjacent_support",
                "label": "在腹腔镜链路中作为相关结扎器械补充",
            },
        ],
    }
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def product_id_from_target(target: str) -> str | None:
    target_path = Path(target)
    if target_path.parent.name != "processed":
        return None
    if not target_path.name.startswith("product_") or target_path.suffix.lower() != ".json":
        return None
    return target_path.stem


def build_workflow_links(product_id: str, cluster_definition: dict[str, Any]) -> list[dict[str, str]]:
    records: list[dict[str, str]] = []
    for edge in cluster_definition.get("workflow_edges", []):
        if edge["from"] == product_id:
            records.append(
                {
                    "from": edge["from"],
                    "to": edge["to"],
                    "type": "workflow_link",
                    "relation": edge["relation"],
                    "direction": "outgoing",
                    "label": edge["label"],
                }
            )
        if edge["to"] == product_id:
            records.append(
                {
                    "from": edge["to"],
                    "to": edge["from"],
                    "type": "workflow_link",
                    "relation": edge["relation"],
                    "direction": "incoming",
                    "label": edge["label"],
                }
            )
    return records


def apply_cluster_strategy(workspace: Path, strategy: dict[str, Any], cluster_definition: dict[str, Any]) -> None:
    processed_dir = workspace / "processed"
    targets = strategy.get("targets", [])
    target_product_ids = [product_id for target in targets if (product_id := product_id_from_target(target))]
    product_files = {product_id: processed_dir / f"{product_id}.json" for product_id in target_product_ids}

    for product_id, product_file in product_files.items():
        if not product_file.exists():
            continue

        payload = load_json(product_file)
        payload["strategy_context"] = {
            "cluster_id": cluster_definition["cluster_id"],
            "cluster_name": cluster_definition["cluster_name"],
            "priority": "tier_1",
            "role_in_cluster": cluster_definition["product_roles"].get(product_id, "集群成员"),
            "source_strategy": strategy["id"],
            "signal_refs": cluster_definition.get("signal_refs", []),
        }

        relationships = payload.setdefault("relationships", {})
        relationships["workflow_links"] = build_workflow_links(product_id, cluster_definition)
        save_json(product_file, payload)


def apply_index_overlays(workspace: Path, executing_strategies: list[dict[str, Any]]) -> None:
    index_path = workspace / "processed" / "fabric_index.json"
    if not index_path.exists():
        return

    index_payload = load_json(index_path)
    products_index = index_payload.get("products_index", [])

    strategy_summary: list[dict[str, Any]] = []
    clustered_products: dict[str, dict[str, str]] = {}

    for strategy in executing_strategies:
        cluster_definition = CLUSTER_DEFINITIONS.get(strategy["id"])
        if not cluster_definition:
            continue

        strategy_summary.append(
            {
                "strategy_id": strategy["id"],
                "strategy_name": strategy.get("name"),
                "cluster_id": cluster_definition["cluster_id"],
                "cluster_name": cluster_definition["cluster_name"],
                "priority": "tier_1",
                "signal_refs": cluster_definition.get("signal_refs", []),
            }
        )

        for target in strategy.get("targets", []):
            product_id = product_id_from_target(target)
            if not product_id:
                continue
            clustered_products[product_id] = {
                "strategic_cluster": cluster_definition["cluster_id"],
                "strategic_cluster_name": cluster_definition["cluster_name"],
                "strategic_priority": "tier_1",
            }

    for record in products_index:
        overlay = clustered_products.get(record.get("product_id"))
        if overlay:
            record.update(overlay)

    index_payload["strategy_summary"] = strategy_summary
    save_json(index_path, index_payload)


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply strategy overlays to FABRIC processed outputs.")
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE, help="Workspace root containing processed/ and strategy_wiki/.")
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    strategies_dir = workspace / "strategy_wiki" / "strategies"
    if not strategies_dir.exists():
        raise FileNotFoundError(f"未找到 strategies 目录: {strategies_dir}")

    executing_strategies: list[dict[str, Any]] = []
    for path in sorted(strategies_dir.glob("*.json")):
        payload = load_json(path)
        if payload.get("status") == "executing":
            executing_strategies.append(payload)

    for strategy in executing_strategies:
        cluster_definition = CLUSTER_DEFINITIONS.get(strategy["id"])
        if cluster_definition:
            apply_cluster_strategy(workspace, strategy, cluster_definition)

    apply_index_overlays(workspace, executing_strategies)
    print(f"Applied strategy overlays for {len(executing_strategies)} executing strategies.")


if __name__ == "__main__":
    main()
