# Signal Templates

Use this folder when a new external evidence bundle arrives.

## Preferred Workflow

1. Copy the raw export into `strategy_wiki/signals/<source>/<bundle-name>/`
2. Run `python ingest_signal_bundle.py ...`
3. Review the generated `sig_*.json`
4. Link the resulting signal to a new or existing insight and strategy

## Example

```bash
python ingest_signal_bundle.py ^
  --workspace . ^
  --bundle-path "strategy_wiki/signals/Google Keywords Planner/基础品类" ^
  --signal-id sig_2026_04_20_gkp_laparoscopic_demand ^
  --source "Google Keywords Planner" ^
  --summary "Commercial demand clusters around laparoscopic access, closure, and consumables." ^
  --implication "Prioritize the current laparoscopic workflow cluster first." ^
  --product product_001 ^
  --product product_003 ^
  --product product_004 ^
  --product product_005 ^
  --product product_006
```
