
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ToolSchema:
    """Defines a provider-independent LLM tool schema."""

    name: str
    description: str
    parameters: dict[str, Any]

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not self.name.replace("_", "").isalnum():
            raise ValueError(
                "Tool name must contain only letters, numbers, and underscores."
            )

        if not self.description or not self.description.strip():
            raise ValueError("Tool description cannot be empty.")

        if not isinstance(self.parameters, dict):
            raise TypeError("Tool parameters must be a dictionary.")

        if self.parameters.get("type") != "object":
            raise ValueError("Tool parameters must have type 'object'.")

        properties = self.parameters.get("properties")

        if not isinstance(properties, dict):
            raise ValueError("Tool parameters must contain a properties dictionary.")

        required = self.parameters.get("required", [])

        if not isinstance(required, list):
            raise TypeError("Required parameters must be a list.")

        for parameter_name in required:
            if parameter_name not in properties:
                raise ValueError(
                    f"Required parameter '{parameter_name}' "
                    "is not defined in properties."
                )

    def to_dict(self) -> dict[str, Any]:
        """Convert the schema into a dictionary."""

        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters.copy(),
        }
