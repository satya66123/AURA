
import json

from aura.providers.llm_service import LLMService
from aura.tools.tool_schema import ToolSchema
from aura.tools.tool_selection import (
    ToolSelectionParser,
    ToolSelectionResult,
)


class LLMToolSelector:
    """Uses an LLM to select from available tool definitions."""

    def __init__(self, llm_service=None):
        self.llm_service = llm_service or LLMService()

    @staticmethod
    def build_prompt(user_request: str, available_tools: list[ToolSchema]) -> str:
        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        tool_definitions = [
            tool.to_dict() for tool in available_tools
        ]

        return f"""
You are an AI assistant that selects tools to fulfil user requests.

Available tools:
{json.dumps(tool_definitions, indent=2, ensure_ascii=False)}

User request:
{user_request}

Instructions:
1. Select only a tool that is relevant to the user request.
2. Use only the exact tool names provided.
3. Provide arguments matching the tool parameters.
4. If no tool is needed, return an empty tool_calls list.
5. Do not invent tool names or arguments.
6. Return only valid JSON in this exact structure:

{{
    "tool_calls": [
        {{
            "name": "tool_name",
            "arguments": {{}}
        }}
    ],
    "content": "Optional response text"
}}
"""

    def select_tool(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        available_tools: list[ToolSchema],
    ) -> ToolSelectionResult:

        prompt = self.build_prompt(user_request, available_tools)

        response_text = self.llm_service.generate_response(
            provider_name,
            model_name,
            prompt,
        )

        if not isinstance(response_text, str):
            raise TypeError("LLM response must be a string.")

        try:
            normalized_response = json.loads(response_text)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "LLM returned an invalid JSON tool-selection response."
            ) from exc

        return ToolSelectionParser.parse(
            normalized_response,
            available_tools,
        )
