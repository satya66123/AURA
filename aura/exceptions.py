
import logging


class AuraError(Exception):
    """Base exception for AURA application errors."""


def log_error(
    logger: logging.Logger,
    message: str,
    error: Exception
) -> None:
    """Record an application error in the log."""

    logger.error(
        "%s: %s",
        message,
        error,
        exc_info=(
            type(error),
            error,
            error.__traceback__
        )
    )
