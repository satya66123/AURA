
import logging

from aura.config.logging_config import configure_logging


def test_logger_is_created():
    logger = configure_logging()

    assert isinstance(logger, logging.Logger)
    assert logger.name == "aura"


def test_logger_level():
    logger = configure_logging(logging.DEBUG)

    assert logger.level == logging.DEBUG


def test_console_handler_exists():
    logger = configure_logging()

    assert any(
        isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, logging.FileHandler)
        for handler in logger.handlers
    )


def test_file_logging(tmp_path):
    log_file = tmp_path / "logs" / "aura.log"

    logger = configure_logging(
        log_file=log_file
    )

    logger.info("AURA test message")

    for handler in logger.handlers:
        handler.flush()

    assert log_file.exists()
    assert "AURA test message" in log_file.read_text(
        encoding="utf-8"
    )
