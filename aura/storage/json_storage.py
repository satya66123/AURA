
import json
from pathlib import Path
from typing import Any


class JSONStorage:
    """Basic JSON file storage for AURA."""

    def __init__(self, storage_dir: Path):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def save(self, filename: str, data: Any) -> Path:
        """Save Python data as a JSON file."""

        if Path(filename).name != filename:
            raise ValueError("Invalid filename")

        if not filename.endswith(".json"):
            raise ValueError("Filename must end with .json")

        file_path = self.storage_dir / filename

        with file_path.open("w", encoding="utf-8") as file:
            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return file_path

    def load(self, filename: str) -> Any:
        """Load data from a JSON file."""

        if Path(filename).name != filename:
            raise ValueError("Invalid filename")

        if not filename.endswith(".json"):
            raise ValueError("Filename must end with .json")

        file_path = self.storage_dir / filename

        if not file_path.exists():
            raise FileNotFoundError(file_path)

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    def delete(self, filename: str) -> bool:
        """Delete a JSON file."""

        if Path(filename).name != filename:
            raise ValueError("Invalid filename")

        if not filename.endswith(".json"):
            raise ValueError("Filename must end with .json")

        file_path = self.storage_dir / filename

        if not file_path.exists():
            return False

        file_path.unlink()
        return True
