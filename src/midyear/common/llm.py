"""Shared helper for dispatching LLM calls to a local Claude Code instance."""

import subprocess


def run_local_llm(system: str, user_content: str) -> str:
    """Run an LLM call via `claude -p`, combining system and user prompts."""
    full_prompt = f"{system}\n\n{user_content}"
    result = subprocess.run(  # noqa: S603
        ["claude", "-p", full_prompt],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()
