"""Unit tests for deterministic clean stages across all three pipelines."""

import pytest

from midyear.integrations.assets import Asset, AssetRegister
from midyear.integrations.google_docs import WealthHistory, WealthRow
from midyear.integrations.notion import NotionReport
from midyear.report.pipeline.assets.clean import CleanAsset
from midyear.report.pipeline.assets.clean import run_clean as assets_run_clean
from midyear.report.pipeline.notion_report.clean import run_clean as notion_run_clean
from midyear.report.pipeline.wealth_history.clean import CleanWealthRow
from midyear.report.pipeline.wealth_history.clean import run_clean as wealth_run_clean


def _make_asset(
    asset_id: str = "EQ-001",
    asset_type: str = "public_equities",
    current_value_m: float = 10.0,
) -> Asset:
    return Asset(
        asset_id=asset_id,
        name="Test Asset",
        asset_type=asset_type,
        current_value_m=current_value_m,
        currency="GBP",
        acquisition_date="2020-01-01",
        custodian="Test Bank",
        manager="Test Manager",
        isin="GB0000001234",
        last_valuation_date="2025-01-01",
        valuation_method="Market price",
        liquidity_bucket="liquid",
        jurisdiction="GB",
        notes="Some notes here",
    )


def _make_wealth_row(year: int, complete: bool = True) -> WealthRow:
    return WealthRow(
        year=year,
        total_wealth_m=100.0 if complete else None,
        legacy_m=10.0 if complete else None,
        real_estate_m=20.0 if complete else None,
        cash_equivalents_m=5.0 if complete else None,
        public_equities_m=40.0 if complete else None,
        private_equity_ventures_m=15.0 if complete else None,
        fixed_income_credit_m=10.0 if complete else None,
        target_legacy_pct=10,
        target_real_estate_pct=20,
        target_cash_pct=5,
        target_public_equities_pct=35,
        target_private_equity_pct=15,
        target_fixed_income_pct=15,
        actual_legacy_pct=11 if complete else None,
        actual_real_estate_pct=19 if complete else None,
        actual_cash_pct=4 if complete else None,
        actual_public_equities_pct=36 if complete else None,
        actual_private_equity_pct=14 if complete else None,
        actual_fixed_income_pct=16 if complete else None,
        lead_accountant="John Doe",
        audit_firm="Big Four",
        yoy_change_pct=5.0 if complete else None,
        reporting_currency="GBP",
        valuation_date="2021-12-31" if complete else "2026-06-01",
        notes="",
        review_status="Final" if complete else "In Progress",
    )


def _make_notion_report(sections: dict[str, str]) -> NotionReport:
    return NotionReport(
        title="Test Report",
        last_updated="2026-01-01",
        raw_content="",
        sections=sections,
    )


_FULL_SECTIONS = {
    "Things We Are Watching": "Market risk content",
    "Updates Since Last Review": "Recent changes content",
    "What Needs a Decision This Year": "Pending decisions content",
}


def test_assets_clean_strips_noise_fields() -> None:
    result = assets_run_clean(AssetRegister(assets=[_make_asset()]))
    assert len(result) == 1
    clean = result[0]
    assert isinstance(clean, CleanAsset)
    assert clean.asset_id == "EQ-001"
    assert clean.current_value_m == 10.0
    noise = {
        "custodian",
        "acquisition_date",
        "isin",
        "last_valuation_date",
        "valuation_method",
        "jurisdiction",
        "notes",
    }
    assert not noise.intersection(set(CleanAsset.model_fields))


def test_assets_clean_sorted_by_type_then_desc_value() -> None:
    assets = [
        _make_asset("EQ-001", "public_equities", 5.0),
        _make_asset("EQ-002", "public_equities", 20.0),
        _make_asset("RE-001", "real_estate", 50.0),
    ]
    result = assets_run_clean(AssetRegister(assets=assets))
    assert result[0].asset_type == "public_equities"
    assert result[0].current_value_m == 20.0
    assert result[1].current_value_m == 5.0
    assert result[2].asset_type == "real_estate"


def test_notion_clean_extracts_sections() -> None:
    sections = notion_run_clean(_make_notion_report(_FULL_SECTIONS))
    assert sections.things_watching == "Market risk content"
    assert sections.updates == "Recent changes content"
    assert sections.decisions == "Pending decisions content"


def test_notion_clean_raises_on_missing_section() -> None:
    incomplete = {k: v for k, v in _FULL_SECTIONS.items() if k != "What Needs a Decision This Year"}
    with pytest.raises(ValueError, match="missing required section"):
        notion_run_clean(_make_notion_report(incomplete))


def test_notion_clean_raises_on_empty_section() -> None:
    report = _make_notion_report({**_FULL_SECTIONS, "Updates Since Last Review": "   "})
    with pytest.raises(ValueError, match="empty"):
        notion_run_clean(report)


def test_wealth_history_clean_strips_noise_and_sorts_by_year() -> None:
    history = WealthHistory(rows=[_make_wealth_row(2023), _make_wealth_row(2021), _make_wealth_row(2022)])
    result = wealth_run_clean(history)
    assert [r.year for r in result] == [2021, 2022, 2023]
    noise = {"lead_accountant", "audit_firm", "yoy_change_pct", "reporting_currency", "valuation_date", "review_status"}
    for row in result:
        assert not noise.intersection(set(CleanWealthRow.model_fields))


def test_wealth_history_clean_preserves_nulls_for_incomplete_year() -> None:
    history = WealthHistory(rows=[_make_wealth_row(2026, complete=False)])
    result = wealth_run_clean(history)
    row = result[0]
    assert row.total_wealth_m is None
    assert row.actual_public_equities_pct is None
    assert row.target_public_equities_pct == 35
