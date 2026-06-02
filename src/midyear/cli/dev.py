"""Developer utilities for the midyear report tool."""

import json
import random as _random
import re
from pathlib import Path
from typing import Any

import click

from midyear.report.generator import generate_report_from_dict

_SKIP_KEYS = frozenset({"slideCount"})

# Matches financial numbers in strings: $184.2M, $9M, $4 — or standalone percentages: 4.1%, 46%
# Deliberately excludes bare integers (years, ranks) to avoid mangling "2026", "Q3 2026", "01".
_FINANCIAL_RE = re.compile(r"(\$)(\d+(?:\.\d+)?)([MB]?)|(\d+(?:\.\d+)?)(%)")


def _jitter(value: float) -> float:
    return value * _random.uniform(0.9, 1.1)


def _jitter_str(text: str) -> str:
    """Apply ±10% jitter to financial numbers ($X.YM, X.Y%) embedded in a string."""

    def _replace(m: re.Match[str]) -> str:
        if m.group(1):  # dollar amount: $X[MB]
            prefix, num_str, suffix = m.group(1), m.group(2), m.group(3)
        else:  # percentage: X%
            prefix, num_str, suffix = "", m.group(4), m.group(5)
        val = float(num_str)
        jittered = _jitter(val)
        if "." in num_str:
            decimals = len(num_str.split(".")[1])
            formatted = f"{jittered:.{decimals}f}"
        else:
            formatted = str(round(jittered))
        return f"{prefix}{formatted}{suffix}"

    return _FINANCIAL_RE.sub(_replace, text)


def _randomize(obj: Any, key: str | None = None) -> Any:
    """Recursively walk obj and apply ±10% jitter to every numeric value."""
    if key in _SKIP_KEYS:
        return obj
    if isinstance(obj, dict):
        return {k: _randomize(v, key=k) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_randomize(item) for item in obj]
    if isinstance(obj, bool):
        return obj
    if isinstance(obj, int):
        return round(_jitter(obj))
    if isinstance(obj, float):
        return round(_jitter(obj), 2)
    if isinstance(obj, str):
        return _jitter_str(obj)
    return obj


def _fix_growth_axis(data: dict[str, Any]) -> None:
    """Recalculate yAxis bounds from the (already jittered) series values."""
    growth = data.get("growth", {})
    series = growth.get("series", [])
    values = [pt["value"] for pt in series if isinstance(pt.get("value"), (int, float))]
    if not values:
        return
    spread = max(values) - min(values)
    margin = max(spread * 0.15, 5.0)
    growth["yAxis"]["min"] = round(min(values) - margin)
    growth["yAxis"]["max"] = round(max(values) + margin)


@click.group()
def dev() -> None:
    """Developer utilities."""


@dev.command("random")
@click.option("--data", "data_path", default="design/deck-data.json", show_default=True, help="Path to deck-data.json.")
@click.option(
    "--output",
    "output_path",
    default="output/report-random.html",
    show_default=True,
    help="Path for the generated HTML file.",
)
@click.option("--seed", type=int, default=None, help="Random seed for reproducibility.")
def random_cmd(data_path: str, output_path: str, seed: int | None) -> None:
    """Generate report with all numeric values randomized ±10%."""
    if seed is not None:
        _random.seed(seed)

    raw: dict[str, Any] = json.loads(Path(data_path).read_text(encoding="utf-8"))
    jittered: dict[str, Any] = _randomize(raw)  # type: ignore[assignment]
    _fix_growth_axis(jittered)

    dst = Path(output_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    generate_report_from_dict(jittered, dst)
    click.echo(f"Randomized report written to {dst}")
