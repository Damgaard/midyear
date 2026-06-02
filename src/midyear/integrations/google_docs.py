"""Google Docs integration for historical family wealth data.

Provides a mock implementation that reads wealth history from a local
JSON file simulating a Google Docs spreadsheet export.
"""

import json
from pathlib import Path

from pydantic import BaseModel

_MOCK_DATA_PATH = Path(__file__).parent / "mock_data" / "google_docs_wealth.json"


class WealthRow(BaseModel):
    """A single year's wealth snapshot from the family ledger spreadsheet.

    Attributes:
        year: Calendar year this row represents.
        total_wealth_m: Total wealth in £M. Null for incomplete years.
        legacy_m: Legacy operating-company stake in £M. Null for incomplete years.
        real_estate_m: Real estate portfolio in £M. Null for incomplete years.
        cash_equivalents_m: Cash and near-cash holdings in £M. Null for incomplete years.
        public_equities_m: Listed equities in £M. Null for incomplete years.
        private_equity_ventures_m: Private equity and venture positions in £M. Null for incomplete years.
        fixed_income_credit_m: Fixed income and credit in £M. Null for incomplete years.
        target_legacy_pct: Target allocation to legacy stake as an integer percentage.
        target_real_estate_pct: Target allocation to real estate as an integer percentage.
        target_cash_pct: Target allocation to cash as an integer percentage.
        target_public_equities_pct: Target allocation to public equities as an integer percentage.
        target_private_equity_pct: Target allocation to private equity as an integer percentage.
        target_fixed_income_pct: Target allocation to fixed income as an integer percentage.
        actual_legacy_pct: Actual end-of-year legacy allocation percentage. Null for incomplete years.
        actual_real_estate_pct: Actual end-of-year real estate allocation percentage. Null for incomplete years.
        actual_cash_pct: Actual end-of-year cash allocation percentage. Null for incomplete years.
        actual_public_equities_pct: Actual end-of-year public equities allocation percentage. Null for incomplete years.
        actual_private_equity_pct: Actual end-of-year private equity allocation percentage. Null for incomplete years.
        actual_fixed_income_pct: Actual end-of-year fixed income allocation percentage. Null for incomplete years.
        lead_accountant: Name of the lead accountant for this reporting period.
        audit_firm: Name of the external audit firm.
        yoy_change_pct: Year-over-year change in total wealth as a percentage. Null for the first year.
        reporting_currency: ISO 4217 currency code for all monetary values.
        valuation_date: ISO 8601 date string of the valuation snapshot.
        notes: Free-text notes from the accountant. Empty string if none.
        review_status: Workflow status, e.g. "Final" or "In Progress".

    """

    year: int
    total_wealth_m: float | None
    legacy_m: float | None
    real_estate_m: float | None
    cash_equivalents_m: float | None
    public_equities_m: float | None
    private_equity_ventures_m: float | None
    fixed_income_credit_m: float | None
    target_legacy_pct: int
    target_real_estate_pct: int
    target_cash_pct: int
    target_public_equities_pct: int
    target_private_equity_pct: int
    target_fixed_income_pct: int
    actual_legacy_pct: int | None
    actual_real_estate_pct: int | None
    actual_cash_pct: int | None
    actual_public_equities_pct: int | None
    actual_private_equity_pct: int | None
    actual_fixed_income_pct: int | None
    lead_accountant: str
    audit_firm: str
    yoy_change_pct: float | None
    reporting_currency: str
    valuation_date: str
    notes: str
    review_status: str


class WealthHistory(BaseModel):
    """Container for the full historical wealth series.

    Attributes:
        rows: Ordered list of annual wealth snapshots, one per year.

    """

    rows: list[WealthRow]


def fetch_wealth_history() -> WealthHistory:
    """Load and return the historical family wealth data from the mock spreadsheet.

    Reads the local JSON file that simulates a Google Docs spreadsheet export
    and validates the contents against the ``WealthHistory`` schema.

    Returns:
        A ``WealthHistory`` instance containing one ``WealthRow`` per year
        for 2021 through the current reporting period.

    Raises:
        FileNotFoundError: If the mock data file cannot be found.
        pydantic.ValidationError: If the JSON data does not conform to the schema.

    """
    raw = json.loads(_MOCK_DATA_PATH.read_text(encoding="utf-8"))
    return WealthHistory.model_validate({"rows": raw["rows"]})
