"""Stage 3 — Infer: LLM extraction of top presentation points from each section.

Sends the three raw section bodies to Claude and asks it to distil each into
a small set of short, self-contained bullets ready for a slide deck. The
prompt is deliberately prescriptive about length and tone so the output
matches the register of the existing presentation copy.
"""

import json

from anthropic import Anthropic
from anthropic.types import TextBlock
from loguru import logger
from pydantic import BaseModel

from midyear.common.llm import run_local_llm
from midyear.common.settings import Settings
from midyear.report.pipeline.notion_report.clean import ExtractedSections

_MODEL = "claude-haiku-4-5-20251001"

# ---------------------------------------------------------------------------
# Output schema
# ---------------------------------------------------------------------------


class WatchItem(BaseModel):
    """A single "Things We Are Watching" entry.

    Attributes:
        name: Two-to-four word title, e.g. "Concentration".
        description: One crisp sentence (≤ 20 words). No preamble.
        level: Severity label — one of "Elevated", "Moderate", or "Building".
        severity: Integer 1 (low) to 3 (high), matching ``level``.

    """

    name: str
    description: str
    level: str
    severity: int


class UpdateItem(BaseModel):
    """A single "Updates Since Last Review" entry.

    Attributes:
        heading: Two-to-four word action title, e.g. "Concentration reduced".
        detail: One crisp sentence (≤ 20 words) saying what changed and why it matters.

    """

    heading: str
    detail: str


class DecisionItem(BaseModel):
    """A single "What Needs a Decision This Year" entry.

    Attributes:
        when: Time reference, e.g. "Q3 2026" or "2026–27".
        what: Three-to-six word action title, e.g. "Reinvest maturing bonds".
        sub: One crisp sentence (≤ 20 words) describing the decision and its stakes.

    """

    when: str
    what: str
    sub: str


class InferredPoints(BaseModel):
    """Structured presentation points extracted from the three Notion sections.

    Attributes:
        watching: Watch items ordered by descending severity.
        updates: Key updates since the last review, most consequential first.
        decisions: Pending decisions ordered by urgency.

    """

    watching: list[WatchItem]
    updates: list[UpdateItem]
    decisions: list[DecisionItem]


# ---------------------------------------------------------------------------
# Mock result — matches the current deck-data.json exactly
# ---------------------------------------------------------------------------

_MOCK_RESULT = InferredPoints(
    watching=[
        WatchItem(
            name="Concentration",
            description="The legacy operating-company stake is still about 19% of total wealth.",
            level="Elevated",
            severity=3,
        ),
        WatchItem(
            name="Liquidity timing",
            description="About $9M of private-market capital calls fall due across 2026–27.",
            level="Moderate",
            severity=2,
        ),
        WatchItem(
            name="Market & rate sensitivity",
            description="Public markets and real estate carry the usual risk of a drawdown.",
            level="Moderate",
            severity=2,
        ),
        WatchItem(
            name="Generational readiness",
            description="Governance and onboarding of the next generation is underway.",
            level="Building",
            severity=1,
        ),
    ],
    updates=[
        UpdateItem(
            heading="Concentration reduced",
            detail="A partial sale of the legacy stake brought it down from 23% to 19% of total wealth.",
        ),
        UpdateItem(
            heading="New private-credit sleeve",
            detail="A diversified, five-year commitment was added to strengthen steady income.",
        ),
        UpdateItem(
            heading="Estate documents refreshed",
            detail="Trustees were confirmed and key documents were updated this spring.",
        ),
    ],
    decisions=[
        DecisionItem(
            when="Q3 2026",
            what="Reinvest maturing bonds",
            sub="Roughly $6M of fixed income matures and needs a new home.",
        ),
        DecisionItem(
            when="Q4 2026",
            what="Approve the next private-markets commitment",
            sub="A ~$4M allocation to continue building long-term growth.",
        ),
        DecisionItem(
            when="2026–27",
            what="Begin the next-generation program",
            sub="A structured introduction to the family's wealth and how it is stewarded.",
        ),
    ],
)

# ---------------------------------------------------------------------------
# Prompt
# ---------------------------------------------------------------------------

_SYSTEM = """\
You are a family-office analyst preparing slide-deck copy from a longer internal report.
Extract the key points from each section provided. Follow these rules exactly:

FORMATTING
- Each item must fit on a single slide card — keep descriptions short.
- Descriptions and details: exactly ONE sentence, maximum 20 words.
- Headings and names: 2–4 words, title case, no trailing punctuation.
- "when" fields for decisions: concise time reference only (e.g. "Q3 2026", "2026–27").

TONE
- Factual and direct. Write as the office, not as an analyst summarising a document.
- No hedging ("it appears", "seems to"), no meta-language ("this section discusses").
- Past tense for updates; present/future tense for watch items and decisions.
- Presentation register: confident, concise, adult — not marketing, not academic.

CONTENT
- Select the most material points. Omit administrative or low-stakes detail.
- Watch items: assign level ("Elevated" / "Moderate" / "Building") and severity (3/2/1) \
based on the urgency and magnitude of the risk described.
- Return at most 4 watch items, 4 updates, and 3 decisions.

OUTPUT
- Respond ONLY with a single valid JSON object — no preamble, no explanation, \
no markdown fences. Any text outside the JSON object will cause a parse error.\
"""

_USER_TEMPLATE = """\
THINGS WE ARE WATCHING
{things_watching}

---

UPDATES SINCE LAST REVIEW
{updates}

---

WHAT NEEDS A DECISION THIS YEAR
{decisions}

---

Return JSON matching this schema exactly:
{{
  "watching": [{{"name": str, "description": str, "level": str, "severity": int}}],
  "updates":  [{{"heading": str, "detail": str}}],
  "decisions":[{{"when": str, "what": str, "sub": str}}]
}}\
"""


def run_infer(sections: ExtractedSections, settings: Settings) -> InferredPoints:
    """Extract structured presentation points from the three section bodies.

    When ``settings.mock_llm`` is ``True``, skips the API call and returns
    the mock result that mirrors the current deck-data.json.

    Args:
        sections: Extracted section bodies from the clean stage.
        settings: Application settings; ``anthropic_api_key`` must be set when
            ``mock_llm`` is ``False``.

    Returns:
        An ``InferredPoints`` with structured watch, update, and decision items.

    Raises:
        ValueError: If ``mock_llm`` is ``False`` and ``anthropic_api_key`` is not configured.
        ValueError: If the model returns an unparseable response.

    """
    if settings.mock_llm:
        logger.debug("MOCK_LLM enabled — skipping inference API call")
        return _MOCK_RESULT

    user_content = _USER_TEMPLATE.format(
        things_watching=sections.things_watching,
        updates=sections.updates,
        decisions=sections.decisions,
    )

    if settings.use_local_llm:
        logger.debug("USE_LOCAL_LLM enabled — running inference via `claude -p`")
        raw = run_local_llm(_SYSTEM, user_content)
    else:
        if settings.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY must be set to run inference")

        client = Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
        logger.debug("Running notion inference LLM call")
        response = client.messages.create(
            model=_MODEL,
            max_tokens=1024,
            system=_SYSTEM,
            messages=[{"role": "user", "content": user_content}],
        )

        block = response.content[0]
        if not isinstance(block, TextBlock):
            raise ValueError(f"Unexpected content block type: {type(block)}")

        raw = block.text.strip()

    if raw.startswith("```"):
        raw = "\n".join(line for line in raw.splitlines() if not line.startswith("```")).strip()

    result: dict[str, object] = json.loads(raw)
    return InferredPoints.model_validate(result)
