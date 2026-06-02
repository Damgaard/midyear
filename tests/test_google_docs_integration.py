"""Tests for the Google Docs mock integration."""

import pytest

from midyear.integrations.google_docs import WealthHistory, WealthRow, fetch_wealth_history


@pytest.fixture()
def wealth_history() -> WealthHistory:
    """Return the loaded wealth history fixture."""
    return fetch_wealth_history()


def test_returns_six_rows(wealth_history: WealthHistory) -> None:
    """fetch_wealth_history returns exactly 6 rows covering 2021–2026."""
    assert len(wealth_history.rows) == 6
    years = [row.year for row in wealth_history.rows]
    assert years == [2021, 2022, 2023, 2024, 2025, 2026]


def test_total_wealth_completed_years(wealth_history: WealthHistory) -> None:
    """Total wealth values match the known figures for completed years."""
    expected: dict[int, float] = {
        2021: 128.0,
        2022: 119.0,
        2023: 141.0,
        2024: 159.0,
        2025: 171.0,
    }
    by_year = {row.year: row for row in wealth_history.rows}
    for year, expected_value in expected.items():
        assert by_year[year].total_wealth_m == pytest.approx(expected_value), (
            f"Year {year}: expected {expected_value}, got {by_year[year].total_wealth_m}"
        )


def test_2026_end_of_year_figures_are_null(wealth_history: WealthHistory) -> None:
    """The 2026 row has null wealth and actual-split figures since the year is incomplete."""
    row_2026 = next(row for row in wealth_history.rows if row.year == 2026)
    assert row_2026.total_wealth_m is None
    assert row_2026.legacy_m is None
    assert row_2026.real_estate_m is None
    assert row_2026.cash_equivalents_m is None
    assert row_2026.public_equities_m is None
    assert row_2026.private_equity_ventures_m is None
    assert row_2026.fixed_income_credit_m is None
    assert row_2026.actual_legacy_pct is None
    assert row_2026.actual_real_estate_pct is None
    assert row_2026.actual_cash_pct is None
    assert row_2026.actual_public_equities_pct is None
    assert row_2026.actual_private_equity_pct is None
    assert row_2026.actual_fixed_income_pct is None


def test_2026_target_splits_are_non_null(wealth_history: WealthHistory) -> None:
    """The 2026 row has non-null target allocation splits set at the start of the year."""
    row_2026 = next(row for row in wealth_history.rows if row.year == 2026)
    assert row_2026.target_public_equities_pct == 32
    assert row_2026.target_private_equity_pct == 20
    assert row_2026.target_real_estate_pct == 15
    assert row_2026.target_fixed_income_pct == 18
    assert row_2026.target_cash_pct == 5
    assert row_2026.target_legacy_pct == 10


def test_completed_years_have_non_null_actual_splits(wealth_history: WealthHistory) -> None:
    """All completed years (2021–2025) have non-null actual allocation splits."""
    completed_rows = [row for row in wealth_history.rows if row.year != 2026]
    assert len(completed_rows) == 5
    for row in completed_rows:
        assert row.actual_legacy_pct is not None, f"Year {row.year}: actual_legacy_pct is None"
        assert row.actual_real_estate_pct is not None, f"Year {row.year}: actual_real_estate_pct is None"
        assert row.actual_cash_pct is not None, f"Year {row.year}: actual_cash_pct is None"
        assert row.actual_public_equities_pct is not None, f"Year {row.year}: actual_public_equities_pct is None"
        assert row.actual_private_equity_pct is not None, f"Year {row.year}: actual_private_equity_pct is None"
        assert row.actual_fixed_income_pct is not None, f"Year {row.year}: actual_fixed_income_pct is None"


def test_noise_columns_present_and_non_empty_for_completed_years(wealth_history: WealthHistory) -> None:
    """Noise/metadata columns are present and non-empty for all completed years."""
    completed_rows = [row for row in wealth_history.rows if row.year != 2026]
    for row in completed_rows:
        assert row.lead_accountant, f"Year {row.year}: lead_accountant is empty"
        assert row.audit_firm, f"Year {row.year}: audit_firm is empty"
        assert row.reporting_currency, f"Year {row.year}: reporting_currency is empty"
        assert row.valuation_date, f"Year {row.year}: valuation_date is empty"
        assert row.review_status, f"Year {row.year}: review_status is empty"


def test_completed_years_have_final_review_status(wealth_history: WealthHistory) -> None:
    """All completed years carry a 'Final' review status."""
    completed_rows = [row for row in wealth_history.rows if row.year != 2026]
    for row in completed_rows:
        assert row.review_status == "Final", f"Year {row.year}: expected 'Final', got '{row.review_status}'"


def test_2026_is_in_progress(wealth_history: WealthHistory) -> None:
    """The 2026 row has review_status 'In Progress'."""
    row_2026 = next(row for row in wealth_history.rows if row.year == 2026)
    assert row_2026.review_status == "In Progress"


def test_yoy_change_null_for_2021(wealth_history: WealthHistory) -> None:
    """The 2021 row has a null yoy_change_pct since there is no prior year."""
    row_2021 = next(row for row in wealth_history.rows if row.year == 2021)
    assert row_2021.yoy_change_pct is None


def test_wealth_row_is_pydantic_model(wealth_history: WealthHistory) -> None:
    """Each row in the history is a validated WealthRow Pydantic model instance."""
    for row in wealth_history.rows:
        assert isinstance(row, WealthRow)
