"""Stage 1 — Fetch: pull raw data from mocked external integrations."""

from pydantic import BaseModel

from midyear.integrations.assets import AssetRegister, fetch_asset_register
from midyear.integrations.family_bio import FamilyBio, fetch_family_bio


class AssetsFetchResult(BaseModel):
    """Raw data retrieved from all source integrations.

    Attributes:
        asset_register: Individual asset holdings from the asset register.
        family_bio: Structured client profile from the Notion bio page.

    """

    asset_register: AssetRegister
    family_bio: FamilyBio


def run_fetch() -> AssetsFetchResult:
    """Fetch raw data from all mocked integrations.

    Returns:
        An ``AssetsFetchResult`` containing the asset register and family bio.

    """
    return AssetsFetchResult(
        asset_register=fetch_asset_register(),
        family_bio=fetch_family_bio(),
    )
