"""Unit tests for the file-based LLM cache in midyear.common.llm."""

from pathlib import Path

import pytest

from midyear.common import llm as llm_module


def test_cache_hit_returns_cached_value(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(llm_module, "_CACHE_DIR", tmp_path)
    system = "You are a helpful assistant."
    user = "What is 2 + 2?"
    llm_module._cache_set(system, user, "4")
    assert llm_module._cache_get(system, user) == "4"


def test_cache_key_differs_by_content() -> None:
    key_a = llm_module._cache_key("system", "user content A")
    key_b = llm_module._cache_key("system", "user content B")
    key_c = llm_module._cache_key("other system", "user content A")
    assert key_a != key_b
    assert key_a != key_c
