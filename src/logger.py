"""Logging setup — console + file handlers."""

import logging


def setup_logging(level: str = "INFO", log_file: str = "portfolio-assistant.log") -> None:
    """Configure logging to console and file.

    Args:
        level: Log level name (DEBUG, INFO, WARNING, ERROR).
        log_file: Path to the log file. Skipped on OSError.
    """
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"

    handlers: list[logging.Handler] = [logging.StreamHandler()]
    try:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    except OSError:
        pass  # Read-only filesystem or permission denied

    logging.basicConfig(level=numeric_level, format=fmt, handlers=handlers)
