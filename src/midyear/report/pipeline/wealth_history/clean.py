"""Stage 2 — Clean: deterministic normalisation of raw wealth history.

Strips operational noise columns (accountant names, audit firm, workflow status,
free-text notes, reporting currency, valuation timestamps) and reorders fields
into a consistent layout ordered from broadest to most granular.
"""

from pydantic import BaseModel

from midyear.integrations.google_docs import WealthHistory


class CleanWealthRow(BaseModel):
    """A single year's essential wealth snapshot, free of operational noise.

    Attributes:
        year: Calendar year.
        total_wealth_m: Total wealth in millions. None for an incomplete year.
        public_equities_m: Listed equities in millions. None for an incomplete year.
        private_equity_ventures_m: Private equity and venture in millions. None for incomplete year.
        real_estate_m: Real estate in millions. None for an incomplete year.
        fixed_income_credit_m: Fixed income and credit in millions. None for incomplete year.
        cash_equivalents_m: Cash and near-cash in millions. None for an incomplete year.
        legacy_m: Legacy operating-company stake in millions. None for incomplete year.
        target_public_equities_pct: Target allocation to public equities (integer %).
        target_private_equity_pct: Target allocation to private equity (integer %).
        target_real_estate_pct: Target allocation to real estate (integer %).
        target_fixed_income_pct: Target allocation to fixed income (integer %).
        target_cash_pct: Target allocation to cash (integer %).
        target_legacy_pct: Target allocation to legacy stake (integer %).
        actual_public_equities_pct: Actual end-of-year public equities allocation. None for incomplete year.
        actual_private_equity_pct: Actual end-of-year private equity allocation. None for incomplete year.
        actual_real_estate_pct: Actual end-of-year real estate allocation. None for incomplete year.
        actual_fixed_income_pct: Actual end-of-year fixed income allocation. None for incomplete year.
        actual_cash_pct: Actual end-of-year cash allocation. None for incomplete year.
        actual_legacy_pct: Actual end-of-year legacy allocation. None for incomplete year.

    """

    year: int
    # Absolute values — largest sleeves first
    total_wealth_m: float | None
    public_equities_m: float | None
    private_equity_ventures_m: float | None
    real_estate_m: float | None
    fixed_income_credit_m: float | None
    cash_equivalents_m: float | None
    legacy_m: float | None
    # Target allocation percentages — same order
    target_public_equities_pct: int
    target_private_equity_pct: int
    target_real_estate_pct: int
    target_fixed_income_pct: int
    target_cash_pct: int
    target_legacy_pct: int
    # Actual allocation percentages — same order
    actual_public_equities_pct: int | None
    actual_private_equity_pct: int | None
    actual_real_estate_pct: int | None
    actual_fixed_income_pct: int | None
    actual_cash_pct: int | None
    actual_legacy_pct: int | None


def run_clean(history: WealthHistory) -> list[CleanWealthRow]:
    """Strip noise columns and reorder fields into a consistent layout.

    Dropped fields: ``lead_accountant``, ``audit_firm``, ``yoy_change_pct``,
    ``reporting_currency``, ``valuation_date``, ``notes``, ``review_status``.

    Args:
        history: Raw wealth history from the fetch stage.

    Returns:
        Cleaned rows sorted ascending by year.

    """
    rows = [
        CleanWealthRow(
            year=r.year,
            total_wealth_m=r.total_wealth_m,
            public_equities_m=r.public_equities_m,
            private_equity_ventures_m=r.private_equity_ventures_m,
            real_estate_m=r.real_estate_m,
            fixed_income_credit_m=r.fixed_income_credit_m,
            cash_equivalents_m=r.cash_equivalents_m,
            legacy_m=r.legacy_m,
            target_public_equities_pct=r.target_public_equities_pct,
            target_private_equity_pct=r.target_private_equity_pct,
            target_real_estate_pct=r.target_real_estate_pct,
            target_fixed_income_pct=r.target_fixed_income_pct,
            target_cash_pct=r.target_cash_pct,
            target_legacy_pct=r.target_legacy_pct,
            actual_public_equities_pct=r.actual_public_equities_pct,
            actual_private_equity_pct=r.actual_private_equity_pct,
            actual_real_estate_pct=r.actual_real_estate_pct,
            actual_fixed_income_pct=r.actual_fixed_income_pct,
            actual_cash_pct=r.actual_cash_pct,
            actual_legacy_pct=r.actual_legacy_pct,
        )
        for r in history.rows
    ]
    return sorted(rows, key=lambda row: row.year)
