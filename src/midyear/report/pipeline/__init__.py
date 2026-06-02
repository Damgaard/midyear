"""Data ingestion pipelines — one per source, each with the same four stages.

Each pipeline lives in its own sub-package and exposes:
  run_fetch()    Stage 1 — pull raw data from mocked integrations
  run_clean()    Stage 2 — deterministic normalisation, noise removal
                 Stage 3 — LLM inference (added per-pipeline when needed)
  run_validate() Stage 4 — LLM sanity-check before data reaches humans

Pipelines
---------
wealth_history  Annual snapshots from Google Sheets  →  WealthHistoryResult
assets          Current holdings from asset register  →  AssetsResult
"""

from midyear.report.pipeline.assets import AssetsResult, run_assets_pipeline
from midyear.report.pipeline.wealth_history import WealthHistoryResult, run_wealth_history_pipeline

__all__ = [
    "AssetsResult",
    "WealthHistoryResult",
    "run_assets_pipeline",
    "run_wealth_history_pipeline",
]
