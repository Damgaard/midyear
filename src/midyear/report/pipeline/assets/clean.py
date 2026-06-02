"""Stage 2 — Clean: deterministic normalisation of raw asset register data.

Strips operational noise columns (acquisition date, custodian, ISIN, last
valuation date, valuation method, jurisdiction, and free-text notes) and
reorders fields from broadest to most granular.
"""

from pydantic import BaseModel

from midyear.integrations.assets import AssetRegister


class CleanAsset(BaseModel):
    """A single asset holding, free of operational noise.

    Attributes:
        asset_id: Short unique identifier, e.g. "EQ-001".
        name: Human-readable name of the asset.
        asset_type: Asset class: "public_equities", "private_equity_ventures",
            "real_estate", "fixed_income_credit", "cash_equivalents",
            "legacy", "hedge_absolute_return", or "other".
        current_value_m: Current value in millions.
        currency: ISO 4217 currency code.
        manager: Fund manager name, or ``None`` for direct holdings.
        liquidity_bucket: "liquid", "semi_liquid", or "illiquid".

    """

    asset_id: str
    name: str
    asset_type: str
    current_value_m: float
    currency: str
    manager: str | None
    liquidity_bucket: str


def run_clean(register: AssetRegister) -> list[CleanAsset]:
    """Strip noise columns and reorder fields into a consistent layout.

    Dropped fields: ``acquisition_date``, ``custodian``, ``isin``,
    ``last_valuation_date``, ``valuation_method``, ``jurisdiction``, ``notes``.

    Args:
        register: Raw asset register from the fetch stage.

    Returns:
        Cleaned assets sorted by ``asset_type`` then descending ``current_value_m``.

    """
    return sorted(
        [
            CleanAsset(
                asset_id=a.asset_id,
                name=a.name,
                asset_type=a.asset_type,
                current_value_m=a.current_value_m,
                currency=a.currency,
                manager=a.manager,
                liquidity_bucket=a.liquidity_bucket,
            )
            for a in register.assets
        ],
        key=lambda a: (a.asset_type, -a.current_value_m),
    )
