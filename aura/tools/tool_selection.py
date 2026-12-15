
from dataclasses import dataclass
from typing import Any

from aura.tools.tool_schema import ToolSchema


@dataclass(frozen=True)
class ToolCall:
    """Represents one normalized LLM tool-call request."""

    name: str
    arguments: dict[str, Any]


@dataclass(frozen=True)
class ToolSelectionResult:
    """Represents the normalized result of an LLM tool-selection response."""

    tool_calls: tuple[ToolCall, ...]
    content: str | None = None

    @property
    def has_tool_calls(self) -> bool:
        return bool(self.tool_calls)


class ToolSelectionParser:
    """Parse normalized LLM responses into tool-selection results."""

    @staticmethod
    def parse(
        response: dict[str, Any],
        available_tools: list[ToolSchema],
    ) -> ToolSelectionResult:
        if not isinstance(response, dict):
            raise TypeError("LLM response must be a dictionary.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        content = response.get("content")

        if content is not None and not isinstance(content, str):
            raise TypeError("Response content must be a string.")

        raw_calls = response.get("tool_calls", [])

        if not isinstance(raw_calls, list):
            raise TypeError("Tool calls must be provided as a list.")

        tool_map = {tool.name: tool for tool in available_tools}

        if len(tool_map) != len(available_tools):
            raise ValueError("Available tool names must be unique.")

        parsed_calls = []

        for raw_call in raw_calls:
            if not isinstance(raw_call, dict):
                raise TypeError("Each tool call must be a dictionary.")

            name = raw_call.get("name")
            arguments = raw_call.get("arguments")

            if not isinstance(name, str) or not name.strip():
                raise ValueError("Tool call name cannot be empty.")

            if name not in tool_map:
                raise ValueError(f"Unknown tool selected: {name}")

            if not isinstance(arguments, dict):
                raise TypeError("Tool arguments must be a dictionary.")

            schema = tool_map[name]
            properties = schema.parameters["properties"]
            required = schema.parameters.get("required", [])

            missing = [
                parameter
                for parameter in required
                if parameter not in arguments
            ]

            if missing:
                raise ValueError(
                    f"Missing required arguments for '{name}': "
                    f"{', '.join(missing)}"
                )

            unexpected = [
                parameter
                for parameter in arguments
                if parameter not in properties
            ]

            if unexpected:
                raise ValueError(
                    f"Unexpected arguments for '{name}': "
                    f"{', '.join(unexpected)}"
                )

            parsed_calls.append(
                ToolCall(
                    name=name,
                    arguments=arguments.copy(),
                )
            )

        return ToolSelectionResult(
            tool_calls=tuple(parsed_calls),
            content=content,
        )
