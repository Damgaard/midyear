"""Stage 4 — Validate: LLM sanity-check before data reaches humans.

Asks Claude a yes/no question: do the cleaned wealth figures look roughly
consistent with the family's known profile? Returns a structured result so
the caller can decide whether to surface a warning or halt the pipeline.
"""

import json

from anthropic import Anthropic
from anthropic.types import TextBlock
from loguru import logger
from pydantic import BaseModel

from midyear.common.llm import run_local_llm
from midyear.common.settings import Settings
from midyear.integrations.family_bio import FamilyBio
from midyear.report.pipeline.wealth_history.clean import CleanWealthRow

_MODEL = "claude-haiku-4-5-20251001"

_SYSTEM = """\
You are a financial data sanity-checking system for a family office.
Given a family profile and their historical annual wealth figures, determine \
whether the numbers look roughly plausible for this family.
Focus on order of magnitude and consistency with the stated profile — not precision.
Respond ONLY with a single-line JSON object:
{"passed": true, "explanation": "..."} or {"passed": false, "explanation": "..."}
Keep the explanation under 40 words.\
"""


class ValidationResult(BaseModel):
    """Outcome of the LLM sanity check.

    Attributes:
        passed: True if the LLM judges the numbers plausible for this family.
        explanation: One-sentence rationale from the model.

    """

    passed: bool
    explanation: str


def _build_wealth_summary(rows: list[CleanWealthRow]) -> str:
    lines = [f"  {row.year}: ${row.total_wealth_m:.1f}M total wealth" for row in rows if row.total_wealth_m is not None]
    return "\n".join(lines)


_MOCK_RESULT = ValidationResult(passed=True, explanation="Mock validation: data accepted (MOCK_LLM=true).")


def run_validate(rows: list[CleanWealthRow], bio: FamilyBio, settings: Settings) -> ValidationResult:
    """Run the LLM sanity check against the family bio.

    When ``settings.mock_llm`` is ``True``, skips the API call and returns a
    canned passing result — useful for local development and testing.

    Args:
        rows: Cleaned annual wealth records from the clean stage.
        bio: Family profile used as the reference context.
        settings: Application settings; ``anthropic_api_key`` must be set when
            ``mock_llm`` is ``False``.

    Returns:
        A ``ValidationResult`` with ``passed`` and a short explanation.

    Raises:
        ValueError: If ``mock_llm`` is ``False`` and ``anthropic_api_key`` is not configured.
        ValueError: If the model returns an unparseable response.

    """
    if settings.mock_llm:
        logger.debug("MOCK_LLM enabled — skipping validation API call")
        return _MOCK_RESULT

    user_content = f"""\
Family profile:
- Family: {bio.family}
- Wealth 2025: {bio.wealth_2025}
- Origin: {bio.origin}
- Start of fortune: {bio.start_of_fortune}
- Intent: {bio.intent}
- Target above inflation: {bio.target_above_inflation_pct}

Historical annual wealth figures (USD millions):
{_build_wealth_summary(rows)}

Are these wealth figures roughly consistent with this family's profile?\
"""

    if settings.use_local_llm:
        logger.debug("USE_LOCAL_LLM enabled — running validation via `claude -p`")
        raw = run_local_llm(_SYSTEM, user_content)
    else:
        if settings.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY must be set to run validation")

        client = Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
        logger.debug("Running validation LLM call ({} rows)", len(rows))
        response = client.messages.create(
            model=_MODEL,
            max_tokens=150,
            system=_SYSTEM,
            messages=[{"role": "user", "content": user_content}],
        )

        block = response.content[0]
        if not isinstance(block, TextBlock):
            raise ValueError(f"Unexpected content block type: {type(block)}")

        raw = block.text.strip()

    # Strip markdown code fences if the model wraps its output
    if raw.startswith("```"):
        raw = "\n".join(line for line in raw.splitlines() if not line.startswith("```")).strip()

    result_dict: dict[str, object] = json.loads(raw)
    passed = bool(result_dict["passed"])
    explanation = str(result_dict["explanation"])

    level = "info" if passed else "warning"
    logger.log(level.upper(), "Validation {}: {}", "PASSED" if passed else "FAILED", explanation)

    return ValidationResult(passed=passed, explanation=explanation)
