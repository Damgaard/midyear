import sys
from pathlib import Path

from loguru import logger

from midyear.common.settings import Settings


def configure_logging(settings: Settings) -> None:
    """Configure console and file logging for the application."""
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    logger.remove()
    logger.add(sys.stderr, level=settings.log_level)
    logger.add(logs_dir / "midyear.log", level=settings.log_level, rotation="1 week")
