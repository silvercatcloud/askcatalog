# Strategy Wiki

This folder is the strategic layer for `fabric_kg_workspace`.

It sits on top of the existing FABRIC knowledge graph:

- `strategy_wiki/signals/` stores raw market and operating signals.
- `strategy_wiki/insights/` stores interpreted conclusions derived from signals.
- `strategy_wiki/strategies/` stores executable actions for the workspace.
- `strategy_wiki/feedbacks/` is reserved for future GSC, GA4, CRM, or campaign outcomes.
- `strategy_wiki/strategy_graph.json` links the three layers together.

## Operating Rule

- External files such as keyword research, GSC exports, and competitor notes are the preferred strategy inputs.
- Internal graph files such as `processed/*.json` are supporting evidence for execution readiness, not the primary market signal.
- Strategies should always point back to concrete workspace outputs such as `processed/`, `obsidian_vault/`, or later website assets.
