"""
Logging utilities
Configures structured logging for the application
"""

import os
import sys
from pathlib import Path
from loguru import logger

# Internal flag to avoid duplicate setup
_LOGGER_CONFIGURED = False


def setup_logger(name: str | None = None):
    """
    Setup and configure Loguru logger safely.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Bound logger instance
    """
    global _LOGGER_CONFIGURED

    if not _LOGGER_CONFIGURED:
        _configure_handlers()
        _LOGGER_CONFIGURED = True

    return logger.bind(module=name) if name else logger


def _configure_handlers():
    """Configure log handlers (run once)."""

    # Remove default Loguru handler only once
    logger.remove()

    # Environment configuration
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    log_dir = Path(os.getenv("LOG_DIR", "logs"))
    log_dir.mkdir(parents=True, exist_ok=True)

    # -------------------------------------------------
    # Console Logging
    # -------------------------------------------------
    logger.add(
        sys.stdout,
        level=log_level,
        colorize=True,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level:<8}</level> | "
            "<cyan>{extra[module]}</cyan> | "
            "<level>{message}</level>"
        ),
    )

    # -------------------------------------------------
    # Application Log File
    # -------------------------------------------------
    logger.add(
        log_dir / "app.log",
        level="DEBUG",
        format=(
            "{time:YYYY-MM-DD HH:mm:ss} | "
            "{level:<8} | "
            "{extra[module]}:{function}:{line} | "
            "{message}"
        ),
        rotation="100 MB",
        retention="7 days",
        compression="zip",
        enqueue=True,   # safe for async / multiprocess
        backtrace=True,
        diagnose=True,
    )

    # -------------------------------------------------
    # Error Log File
    # -------------------------------------------------
    logger.add(
        log_dir / "errors.log",
        level="ERROR",
        format=(
            "{time:YYYY-MM-DD HH:mm:ss} | "
            "{level:<8} | "
            "{extra[module]}:{function}:{line} | "
            "{message}"
        ),
        rotation="50 MB",
        retention="30 days",
        compression="zip",
        enqueue=True,
    )
