"""Developer utilities for the midyear report tool."""

import json
import random as _random
from pathlib import Path
from typing import Any

import click

from midyear.report.generator import generate_report_from_dict

_SKIP_KEYS = frozenset({"slideCount"})


def _jitter(value: float) -> float:
    return value * _random.uniform(0.9, 1.1)


def _randomize(obj: Any, key: str | None = None) -> Any:
    """Recursively walk obj and apply ±10% jitter to every int/float."""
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
