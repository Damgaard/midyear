from pathlib import Path

import click

from midyear.common.logging import configure_logging
from midyear.common.settings import Settings
from midyear.report.generator import generate_report


@click.group()
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Midyear wealth report generation tool."""
    ctx.ensure_object(dict)
    settings = Settings()
    configure_logging(settings)
    ctx.obj["settings"] = settings


@cli.command()
@click.option("--data", "data_path", default="design/deck-data.json", show_default=True, help="Path to deck-data.json.")
@click.option(
    "--output",
    "output_path",
    default="output/report.html",
    show_default=True,
    help="Path for the generated HTML file.",
)
def generate(data_path: str, output_path: str) -> None:
    """Generate the HTML deck from deck-data.json."""
    src = Path(data_path)
    dst = Path(output_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    generate_report(src, dst)
    click.echo(f"Report written to {dst}")
