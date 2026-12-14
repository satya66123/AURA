
import logging

import pytest

from aura.config.logging_config import configure_logging
from aura.exceptions import AuraError, log_error


def test_logging_and_exception_integration(tmp_path):
    log_file = tmp_path / "logs" / "aura.log"

    logger = configure_logging(
        log_level=logging.INFO,
        log_file=log_file
    )

    with pytest.raises(AuraError):
        try:
            raise AuraError("MCP connection failed")
        except AuraError as error:
            log_error(logger, "MCP operation error", error)
            raise

    for handler in logger.handlers:
        handler.flush()

    assert log_file.exists()

    content = log_file.read_text(encoding="utf-8")

    assert "MCP operation error" in content
    assert "MCP connection failed" in content
