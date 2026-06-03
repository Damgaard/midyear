"""Stage 4 — Validate: LLM quality-check of the inferred presentation copy.

Checks that every extracted item is short, uses presentation-register tone,
and contains no LLM thinking artefacts before the copy reaches humans.
"""

import json

from anthropic import Anthropic
from anthropic.types import TextBlock
from loguru import logger
from pydantic import BaseModel

from midyear.common.llm import run_local_llm
from midyear.common.settings import Settings
from midyear.report.pipeline.notion_report.infer import InferredPoints

_MODEL = "claude-haiku-4-5-20251001"

_SYSTEM = """\
You are a quality-control system for a family-office slide deck.
You will receive a JSON object containing text items extracted by an LLM.
Your job is to check whether the copy meets the following criteria:

LENGTH
- Every description, detail, and sub field must be a single sentence of at most 20 words.
- Every name, heading, and what field must be 2–6 words with no trailing punctuation.

TONE
- Copy must be written as the family office speaking directly — not as a summary of a document.
- No hedging phrases ("it appears", "it seems", "may", "might", "approximately" is fine).
- No meta-language referencing the source ("according to the report", "the document states",
  "based on the provided text", "as mentioned").
- No LLM thinking-out-loud ("I have extracted", "here are the points", "in summary").
- No academic or marketing register — must read as confident, factual slide copy.

COMPLETENESS
- All three categories (watching, updates, decisions) must have at least one item.

Respond ONLY with a single-line JSON object:
{"passed": true, "explanation": "..."} or {"passed": false, "explanation": "..."}
If failing, name the first offending field and the specific rule it breaks. Under 40 words.\
"""

_MOCK_RESULT: "ValidationResult"


class ValidationResult(BaseModel):
    """Outcome of the copy quality check.

    Attributes:
        passed: True if all items pass the length, tone, and completeness checks.
        explanation: One-sentence rationale from the model.

    """

    passed: bool
    explanation: str


_MOCK_RESULT = ValidationResult(passed=True, explanation="Mock validation: copy accepted (MOCK_LLM=true).")


def run_validate(points: InferredPoints, settings: Settings) -> ValidationResult:
    """Run the LLM copy-quality check on the inferred presentation points.

    When ``settings.mock_llm`` is ``True``, skips the API call and returns a
    canned passing result.

    Args:
        points: Structured items from the inference stage.
        settings: Application settings; ``anthropic_api_key`` must be set when
            ``mock_llm`` is ``False``.

    Returns:
        A ``ValidationResult`` with ``passed`` and a short explanation.

    Raises:
        ValueError: If ``mock_llm`` is ``False`` and ``anthropic_api_key`` is not configured.
        ValueError: If the model returns an unparseable response.

    """
    if settings.mock_llm:
        logger.debug("MOCK_LLM enabled — skipping notion validation API call")
        return _MOCK_RESULT

    user_content = points.model_dump_json(indent=2)

    if settings.use_local_llm:
        logger.debug("USE_LOCAL_LLM enabled — running notion validation via `claude -p`")
        raw = run_local_llm(_SYSTEM, user_content)
    else:
        if settings.anthropic_api_key is None:
            raise ValueError("ANTHROPIC_API_KEY must be set to run validation")

        client = Anthropic(api_key=settings.anthropic_api_key.get_secret_value())
        logger.debug("Running notion validation LLM call")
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

    if raw.startswith("```"):
        raw = "\n".join(line for line in raw.splitlines() if not line.startswith("```")).strip()

    result_dict: dict[str, object] = json.loads(raw)
    passed = bool(result_dict["passed"])
    explanation = str(result_dict["explanation"])

    level = "info" if passed else "warning"
    logger.log(level.upper(), "Notion copy validation {}: {}", "PASSED" if passed else "FAILED", explanation)

    return ValidationResult(passed=passed, explanation=explanation)
