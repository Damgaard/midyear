import click

from midyear.common.logging import configure_logging
from midyear.common.settings import Settings


@click.group()
@click.pass_context
def cli(ctx: click.Context) -> None:
    """Midyear wealth report generation tool."""
    ctx.ensure_object(dict)
    settings = Settings()
    configure_logging(settings)
    ctx.obj["settings"] = settings
