
import logging
from pathlib import Path


def configure_logging(
    log_level: int = logging.INFO,
    log_file: Path | None = None
) -> logging.Logger:
    """Configure console and optional file logging for AURA."""

    logger = logging.getLogger("aura")
    logger.setLevel(log_level)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )

    # Add console handler only once
    console_exists = any(
        type(handler) is logging.StreamHandler
        for handler in logger.handlers
    )

    if not console_exists:
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    # Add file handler when requested
    if log_file is not None:
        log_path = Path(log_file).resolve()
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_exists = any(
            isinstance(handler, logging.FileHandler)
            and Path(handler.baseFilename) == log_path
            for handler in logger.handlers
        )

        if not file_exists:
            file_handler = logging.FileHandler(
                log_path,
                encoding="utf-8"
            )
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)

    return logger
