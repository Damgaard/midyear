"""Asset register integration for the midyear report.

Loads individual asset holdings from the mock asset register JSON file
and exposes them through a typed Pydantic model.
"""

import json
from pathlib import Path

from pydantic import BaseModel


class Asset(BaseModel):
    """A single asset holding in the family asset register.

    Attributes:
        asset_id: Short unique identifier, e.g. "EQ-001".
        name: Descriptive human-readable name of the asset.
        asset_type: Asset class category. One of: "public_equities",
            "private_equity_ventures", "real_estate",
            "fixed_income_credit", "cash_equivalents", "legacy",
            "hedge_absolute_return", "other".
        current_value_m: Current market or appraised value in £M.
        currency: ISO 4217 currency code, e.g. "GBP", "USD", "EUR".
        acquisition_date: ISO 8601 date when the asset was acquired.
        custodian: Name of the custodian or holding institution.
        manager: Fund manager name, or None for direct holdings.
        isin: ISIN code for listed securities, or None for alternatives.
        last_valuation_date: ISO 8601 date of the last formal valuation.
        valuation_method: Methodology used for valuation, e.g.
            "Market price", "NAV", "Independent appraisal".
        liquidity_bucket: Liquidity classification: "liquid",
            "semi_liquid", or "illiquid".
        jurisdiction: ISO 3166-1 alpha-2 country code for the asset's
            legal domicile, e.g. "GB", "US", "IE".
        notes: Free-text commentary; may be empty.

    """

    asset_id: str
    name: str
    asset_type: str
    current_value_m: float
    currency: str
    acquisition_date: str
    custodian: str
    manager: str | None
    isin: str | None
    last_valuation_date: str
    valuation_method: str
    liquidity_bucket: str
    jurisdiction: str
    notes: str


class AssetRegister(BaseModel):
    """A collection of all family asset holdings.

    Attributes:
        assets: List of individual Asset records.

    """

    assets: list[Asset]

    @property
    def total_value_m(self) -> float:
        """Sum of current_value_m across all assets in £M.

        Returns:
            Total portfolio value in millions of GBP (or equivalent).

        """
        return sum(asset.current_value_m for asset in self.assets)


_MOCK_DATA_PATH = Path(__file__).parent / "mock_data" / "assets.json"


def fetch_asset_register() -> AssetRegister:
    """Load and return the asset register from the mock JSON data file.

    Reads the bundled mock asset register export and validates each
    record against the Asset schema.

    Returns:
        An AssetRegister containing all individual asset holdings.

    Raises:
        FileNotFoundError: If the mock data file cannot be found.
        pydantic.ValidationError: If any record fails schema validation.

    """
    raw: list[object] = json.loads(_MOCK_DATA_PATH.read_text(encoding="utf-8"))
    assets = [Asset.model_validate(item) for item in raw]
    return AssetRegister(assets=assets)
