"""Stage 1 — Fetch: pull raw data from mocked external integrations."""

from pydantic import BaseModel

from midyear.integrations.family_bio import FamilyBio, fetch_family_bio
from midyear.integrations.google_docs import WealthHistory, fetch_wealth_history


class WealthHistoryFetchResult(BaseModel):
    """Raw data retrieved from all source integrations.

    Attributes:
        wealth_history: Annual wealth snapshots from the Google Sheets ledger.
        family_bio: Structured client profile from the Notion bio page.

    """

    wealth_history: WealthHistory
    family_bio: FamilyBio


def run_fetch() -> WealthHistoryFetchResult:
    """Fetch raw data from all mocked integrations.

    Returns:
        A ``WealthHistoryFetchResult`` containing wealth history and the family bio.

    """
    return WealthHistoryFetchResult(
        wealth_history=fetch_wealth_history(),
        family_bio=fetch_family_bio(),
    )
