
import logging

from aura.exceptions import AuraError, log_error


def test_aura_error_is_exception():
    error = AuraError("AURA test error")

    assert isinstance(error, Exception)
    assert str(error) == "AURA test error"


def test_log_error_records_message(caplog):
    logger = logging.getLogger("aura.error.test")

    try:
        raise ValueError("Test failure")
    except ValueError as error:
        with caplog.at_level(logging.ERROR, logger="aura.error.test"):
            log_error(logger, "Operation failed", error)

    assert "Operation failed" in caplog.text
    assert "Test failure" in caplog.text
