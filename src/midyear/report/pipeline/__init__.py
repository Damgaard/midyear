"""Data ingestion pipelines — one per source, each with the same four stages.

Each pipeline lives in its own sub-package and exposes:
  run_fetch()    Stage 1 — pull raw data from mocked integrations
  run_clean()    Stage 2 — deterministic normalisation / section extraction
  run_infer()    Stage 3 — LLM extraction or summarisation (where needed)
  run_validate() Stage 4 — LLM sanity-check before data reaches humans

Pipelines
---------
wealth_history  Annual snapshots from Google Sheets    →  WealthHistoryResult
assets          Current holdings from asset register   →  AssetsResult
notion_report   Internal Notion midyear report         →  NotionReportResult
                (full 4-stage pipeline; stages 1–2 are deterministic,
                 stage 3 extracts watch/update/decision points via LLM,
                 stage 4 validates copy quality)
"""

from midyear.report.pipeline.assets import AssetsResult, run_assets_pipeline
from midyear.report.pipeline.notion_report import NotionReportResult, run_notion_report_pipeline
from midyear.report.pipeline.wealth_history import WealthHistoryResult, run_wealth_history_pipeline

__all__ = [
    "AssetsResult",
    "NotionReportResult",
    "WealthHistoryResult",
    "run_assets_pipeline",
    "run_notion_report_pipeline",
    "run_wealth_history_pipeline",
]
