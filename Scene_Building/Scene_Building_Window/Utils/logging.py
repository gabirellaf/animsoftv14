"""
AnimSoft v14 – Scene Building
Logging Utilities

Purpose:
- Centralized logging configuration
- Consistent logging across UI, engine, and tools
- Easy to extend to file logging or debug panels later
"""

from __future__ import annotations

import logging
from typing import Optional


_LOGGERS: dict[str, logging.Logger] = {}


def get_logger(name: str, level: int = logging.DEBUG) -> logging.Logger:
    """
    Get (or create) a named logger for AnimSoft.

    Args:
        name: Logger name (usually __name__)
        level: Logging level

    Returns:
        Configured logger instance
    """
    if name in _LOGGERS:
        return _LOGGERS[name]

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "[%(levelname)s] %(name)s: %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    logger.propagate = False
    _LOGGERS[name] = logger
    return logger

