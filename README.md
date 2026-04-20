# FABRIC KG Workspace

This workspace contains a local FABRIC-style medical device knowledge graph prototype.

## Maintenance Guide

Start here if you need to explain or maintain the whole PDF-to-website workflow:

- [docs/00_maintenance_guide.md](docs/00_maintenance_guide.md)

## What It Does

- Stores structured product graph data in `processed/`
- Applies strategy-driven overlays from `strategy_wiki/` into the processed graph
- Rebuilds an Obsidian-readable knowledge vault in `obsidian_vault/`
- Generates strategy-driven cluster pages in `website_out/`
- Provides a small query demo in `query_example.py`

## Quick Start

```bash
python run_pipeline.py
python query_example.py
python ingest_signal_bundle.py --help
python validate_processed_json.py --workspace .
python generate_strategy_pages.py --workspace .
python generate_askcatalog_hub.py --workspace .
```

## Rebuild Steps

```bash
python create_product_jsons.py --workspace .
python apply_strategy_overlays.py --workspace .
python build_obsidian_vault.py --input-dir processed --output-dir obsidian_vault
python generate_strategy_pages.py --workspace .
python generate_askcatalog_hub.py --workspace .
python validate_processed_json.py --workspace .
```

## Notes

- The scripts now resolve paths from the current project directory instead of hard-coded `/tmp/...` locations.
- `processed/` and `obsidian_vault/` should be treated as generated outputs that can be rebuilt.
- `strategy_wiki/` is now an active input layer: executing strategies can change the graph and the generated vault.
- New external evidence can be normalized into machine-readable signals with `ingest_signal_bundle.py`.
- `validate_processed_json.py` checks that `processed/*.json` and `processed/fabric_index.json` stay structurally consistent.
- AskCatalog visual changes should be made in `design_system/viasurg/styles-viasurg.css` or `generate_askcatalog_hub.py`, then regenerated with `python generate_askcatalog_hub.py --workspace .`.
