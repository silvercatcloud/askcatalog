#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


DEFAULT_WORKSPACE = Path(__file__).resolve().parent


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def relative_to_workspace(workspace: Path, path: Path) -> str:
    try:
        return path.resolve().relative_to(workspace.resolve()).as_posix()
    except ValueError:
        return path.resolve().as_posix()


def upsert_graph_signal(strategy_graph: dict[str, Any], signal_id: str, summary: str) -> None:
    nodes = strategy_graph.setdefault("nodes", [])
    if not any(node.get("id") == signal_id for node in nodes):
        nodes.append(
            {
                "id": signal_id,
                "type": "signal",
                "status": "adopted",
                "timestamp": "2026-04-20",
                "desc": summary,
            }
        )


def upsert_graph_edge(strategy_graph: dict[str, Any], source: str, target: str, relation: str) -> None:
    edges = strategy_graph.setdefault("edges", [])
    if not any(edge.get("source") == source and edge.get("target") == target and edge.get("relation") == relation for edge in edges):
        edges.append({"source": source, "target": target, "relation": relation})


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalize a raw external evidence bundle into a signal JSON file.")
    parser.add_argument("--workspace", type=Path, default=DEFAULT_WORKSPACE, help="Workspace root containing strategy_wiki/.")
    parser.add_argument("--bundle-path", type=Path, required=True, help="Directory containing the raw evidence bundle.")
    parser.add_argument("--signal-id", required=True, help="Stable signal id, e.g. sig_2026_04_20_gkp_laparoscopic_demand")
    parser.add_argument("--source", required=True, help="Signal source label, e.g. Google Keywords Planner")
    parser.add_argument("--signal-type", default="External Market Signal", help="Signal category label.")
    parser.add_argument("--summary", required=True, help="One-line summary of the demand, risk, or opportunity.")
    parser.add_argument("--status", default="adopted", help="Signal status.")
    parser.add_argument("--captured-at", default="2026-04-20", help="Capture date in YYYY-MM-DD format.")
    parser.add_argument("--strategy-id", default="strat_2026_04_20_signal_ingestion", help="Strategy to attach this signal to in strategy_graph.json.")
    parser.add_argument("--implication", action="append", default=[], help="Add one implication line. Can be passed multiple times.")
    parser.add_argument("--product", action="append", default=[], help="Relevant product id. Can be passed multiple times.")
    args = parser.parse_args()

    workspace = args.workspace.resolve()
    bundle_path = args.bundle_path.resolve()
    signals_dir = workspace / "strategy_wiki" / "signals"
    graph_path = workspace / "strategy_wiki" / "strategy_graph.json"
    signal_path = signals_dir / f"{args.signal_id}.json"

    if not bundle_path.exists():
        raise FileNotFoundError(f"未找到原始证据目录: {bundle_path}")

    evidence_files = [
        relative_to_workspace(workspace, path)
        for path in sorted(bundle_path.rglob("*"))
        if path.is_file()
    ]

    payload = {
        "id": args.signal_id,
        "type": args.signal_type,
        "source": args.source,
        "status": args.status,
        "captured_at": args.captured_at,
        "evidence_bundle": relative_to_workspace(workspace, bundle_path),
        "evidence_files": evidence_files,
        "summary": args.summary,
        "implications": args.implication,
        "relevant_products": args.product,
    }
    save_json(signal_path, payload)

    strategy_graph = load_json(graph_path)
    upsert_graph_signal(strategy_graph, args.signal_id, args.summary)
    upsert_graph_edge(strategy_graph, args.signal_id, args.strategy_id, "feeds")
    save_json(graph_path, strategy_graph)

    print(f"Normalized signal written to {signal_path}")


if __name__ == "__main__":
    main()
