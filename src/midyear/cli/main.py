import json
from pathlib import Path

import click

from midyear.common.logging import configure_logging
from midyear.common.settings import Settings
from midyear.report.deck_builder import build_deck_data
from midyear.report.generator import generate_report, generate_report_from_dict
from midyear.report.models import DeckData
from midyear.report.pipeline import run_assets_pipeline, run_notion_report_pipeline, run_wealth_history_pipeline


@click.group()
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Midyear wealth report generation tool."""
    ctx.ensure_object(dict)
    settings = Settings()
    configure_logging(settings)
    ctx.obj["settings"] = settings


_MOCK_DATA_PATH = Path(__file__).parent.parent / "integrations/mock_data/deck-data.json"


@cli.command()
@click.option("--data", "data_path", default="design/deck-data.json", show_default=True, help="Path to deck-data.json.")
@click.option(
    "--output",
    "output_path",
    default="output/report.html",
    show_default=True,
    help="Path for the generated HTML file.",
)
@click.option(
    "--mock",
    "use_mock",
    is_flag=True,
    default=False,
    help="Skip pipelines and render mock_data/deck-data.json as-is.",
)
@click.pass_context
def generate(ctx: click.Context, data_path: str, output_path: str, use_mock: bool) -> None:
    """Generate the HTML deck, pulling live data from all pipelines."""
    dst = Path(output_path)
    dst.parent.mkdir(parents=True, exist_ok=True)

    if use_mock:
        generate_report(_MOCK_DATA_PATH, dst)
        click.echo(f"Report written to {dst} (mock data from {_MOCK_DATA_PATH})")
        return

    settings: Settings = ctx.obj["settings"]
    base = DeckData.model_validate(json.loads(Path(data_path).read_text(encoding="utf-8")))

    click.echo("Running pipelines…")
    wealth = run_wealth_history_pipeline(settings)
    assets = run_assets_pipeline(settings)
    notion = run_notion_report_pipeline(settings)

    deck = build_deck_data(base, wealth, assets, notion)
    generate_report_from_dict(deck.model_dump(), dst)
    click.echo(f"Report written to {dst}")
