
import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    app_name: str
    environment: str
    debug: bool
    data_dir: Path


def load_settings() -> Settings:
    """Load AURA application configuration."""

    return Settings(
        app_name=os.getenv(
            "AURA_APP_NAME",
            "AURA - AI Unified Reasoning Assistant"
        ),
        environment=os.getenv(
            "AURA_ENVIRONMENT",
            "development"
        ),
        debug=os.getenv(
            "AURA_DEBUG",
            "false"
        ).lower() == "true",
        data_dir=Path(
            os.getenv(
                "AURA_DATA_DIR",
                str(PROJECT_ROOT / "data")
            )
        )
    )


settings = load_settings()
