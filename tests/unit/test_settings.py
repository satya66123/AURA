
from pathlib import Path

from aura.config.settings import load_settings


def test_default_app_name(monkeypatch):
    monkeypatch.delenv("AURA_APP_NAME", raising=False)

    settings = load_settings()

    assert settings.app_name == (
        "AURA - AI Unified Reasoning Assistant"
    )


def test_default_environment(monkeypatch):
    monkeypatch.delenv("AURA_ENVIRONMENT", raising=False)

    settings = load_settings()

    assert settings.environment == "development"


def test_debug_enabled(monkeypatch):
    monkeypatch.setenv("AURA_DEBUG", "true")

    settings = load_settings()

    assert settings.debug is True


def test_debug_disabled(monkeypatch):
    monkeypatch.setenv("AURA_DEBUG", "false")

    settings = load_settings()

    assert settings.debug is False


def test_custom_data_directory(monkeypatch, tmp_path):
    custom_path = tmp_path / "aura_data"

    monkeypatch.setenv(
        "AURA_DATA_DIR",
        str(custom_path)
    )

    settings = load_settings()

    assert settings.data_dir == custom_path


def test_settings_are_immutable():
    settings = load_settings()

    try:
        settings.debug = True
        assert False, "Settings should be immutable"
    except AttributeError:
        pass
