import logging
import os

from pythonjsonlogger.json import JsonFormatter


def setup_logging() -> None:
    """Configure root logging to emit structured JSON to the console."""
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()

    # Format logs as single-line JSON with 'severity' for Google Cloud Logging
    formatter = JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s",
        rename_fields={"levelname": "severity"},
    )

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # force=True ensures existing handlers (such as Uvicorn) use this JSON handler
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        handlers=[console_handler],
        force=True,
    )
