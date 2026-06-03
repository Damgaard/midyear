"""Shared helpers for dispatching LLM calls with a simple file-based cache.

Cache key: SHA-256 of (system prompt + user content).
Cache store: .llm_cache/ in the working directory, one file per unique prompt pair.
Both the local (claude -p) and API paths go through the same cache.
"""

import hashlib
import subprocess
from pathlib import Path

from anthropic import Anthropic
from anthropic.types import TextBlock
from loguru import logger

MODEL = "claude-haiku-4-5-20251001"

_CACHE_DIR = Path(".llm_cache")


def _cache_key(system: str, user_content: str) -> str:
    return hashlib.sha256(f"{system}\n\n{user_content}".encode()).hexdigest()


def _cache_get(system: str, user_content: str) -> str | None:
    path = _CACHE_DIR / _cache_key(system, user_content)
    if path.exists():
        return path.read_text(encoding="utf-8")
    return None


def _cache_set(system: str, user_content: str, value: str) -> None:
    _CACHE_DIR.mkdir(exist_ok=True)
    (_CACHE_DIR / _cache_key(system, user_content)).write_text(value, encoding="utf-8")


def run_local_llm(system: str, user_content: str) -> str:
    """Run inference via `claude -p`, returning raw text. Results are cached."""
    cached = _cache_get(system, user_content)
    if cached is not None:
        logger.debug("LLM cache hit (local)")
        return cached
    full_prompt = f"{system}\n\n{user_content}"
    result = subprocess.run(  # noqa: S603
        ["claude", "-p", full_prompt],
        capture_output=True,
        text=True,
        check=True,
    )
    raw = result.stdout.strip()
    _cache_set(system, user_content, raw)
    return raw


def run_api_llm(system: str, user_content: str, max_tokens: int, api_key: str) -> str:
    """Run inference via the Anthropic API, returning raw text. Results are cached."""
    cached = _cache_get(system, user_content)
    if cached is not None:
        logger.debug("LLM cache hit (API)")
        return cached
    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user_content}],
    )
    block = response.content[0]
    if not isinstance(block, TextBlock):
        raise ValueError(f"Unexpected content block type: {type(block)}")
    raw = block.text.strip()
    _cache_set(system, user_content, raw)
    return raw
