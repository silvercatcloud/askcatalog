#!/usr/bin/env python3
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


WORKSPACE = Path(__file__).resolve().parent


def run_step(label: str, command: list[str]) -> None:
    print(f"[RUN] {label}")
    subprocess.run(command, check=True, cwd=WORKSPACE)


def main() -> None:
    parser = argparse.ArgumentParser(description="Rebuild FABRIC processed outputs and Obsidian vault.")
    parser.add_argument(
        "--skip-product-jsons",
        action="store_true",
        help="Skip regenerating processed/product_*.json files.",
    )
    parser.add_argument(
        "--skip-vault",
        action="store_true",
        help="Skip rebuilding the Obsidian vault.",
    )
    parser.add_argument(
        "--skip-strategy-overlays",
        action="store_true",
        help="Skip applying strategy overlays to processed outputs.",
    )
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip validating processed JSON outputs.",
    )
    parser.add_argument(
        "--skip-pages",
        action="store_true",
        help="Skip generating strategy-driven website pages.",
    )
    parser.add_argument(
        "--skip-askcatalog",
        action="store_true",
        help="Skip generating AskCatalog HUB (engineering-grade procurement platform).",
    )
    args = parser.parse_args()

    if not args.skip_product_jsons:
        run_step(
            "Generate per-product JSON files",
            [sys.executable, "create_product_jsons.py", "--workspace", str(WORKSPACE)],
        )

    if not args.skip_strategy_overlays:
        run_step(
            "Apply strategy overlays",
            [sys.executable, "apply_strategy_overlays.py", "--workspace", str(WORKSPACE)],
        )

    if not args.skip_vault:
        run_step(
            "Build Obsidian vault",
            [
                sys.executable,
                "build_obsidian_vault.py",
                "--input-dir",
                str(WORKSPACE / "processed"),
                "--output-dir",
                str(WORKSPACE / "obsidian_vault"),
            ],
        )

    if not args.skip_pages:
        run_step(
            "Generate strategy-driven pages",
            [sys.executable, "generate_strategy_pages.py", "--workspace", str(WORKSPACE)],
        )

    if not args.skip_askcatalog:
        run_step(
            "Generate AskCatalog HUB (ViaSurg Design System)",
            [sys.executable, "generate_askcatalog_hub.py", "--workspace", str(WORKSPACE)],
        )

    if not args.skip_validation:
        run_step(
            "Validate processed JSON outputs",
            [sys.executable, "validate_processed_json.py", "--workspace", str(WORKSPACE)],
        )

    print("[DONE] FABRIC pipeline rebuild complete.")


if __name__ == "__main__":
    main()
