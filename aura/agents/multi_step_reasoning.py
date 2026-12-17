
import json
from dataclasses import dataclass
from typing import Any

from aura.providers.llm_service import LLMService
from aura.tools.tool_schema import ToolSchema
from aura.agents.conversation_history import ConversationHistory


@dataclass(frozen=True)
class ReasoningStep:
    tool_name: str
    arguments: dict[str, Any]

    def __post_init__(self):
        if not self.tool_name or not self.tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(self.arguments, dict):
            raise TypeError("Step arguments must be a dictionary.")


@dataclass(frozen=True)
class MultiStepPlan:
    steps: tuple[ReasoningStep, ...]
    explanation: str = ""

    def __post_init__(self):
        if not isinstance(self.steps, tuple):
            raise TypeError("Plan steps must be a tuple.")

        if not all(isinstance(step, ReasoningStep) for step in self.steps):
            raise TypeError("Every plan step must be a ReasoningStep.")

        if not isinstance(self.explanation, str):
            raise TypeError("Explanation must be a string.")


class MultiStepReasoner:
    """Generates and validates ordered tool-execution plans."""

    def __init__(self, llm_service=None):
        self.llm_service = llm_service or LLMService()

    @staticmethod
    def build_prompt(
                user_request: str,
                available_tools: list[ToolSchema],
                conversation_history: ConversationHistory | None = None,
                history_limit: int = 10,
        ) -> str:
        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        if not all(isinstance(tool, ToolSchema) for tool in available_tools):
            raise TypeError("Every available tool must be a ToolSchema.")

        definitions = [tool.to_dict() for tool in available_tools]

        if not isinstance(history_limit, int) or isinstance(history_limit, bool) or history_limit < 0:
            raise ValueError("History limit must be a non-negative integer.")

        if conversation_history is not None:
            if not isinstance(conversation_history, ConversationHistory):
                raise TypeError("Expected a ConversationHistory instance.")

            recent_messages = conversation_history.get_recent_messages(history_limit)

            conversation_context = (
                "\n".join(
                    f"{message.role.capitalize()}: {message.content}"
                    for message in recent_messages
                )
                if recent_messages
                else "No previous conversation messages."
            )
        else:
            conversation_context = "No previous conversation messages."

        return f"""
You are AURA, an AI assistant that plans multi-step tool workflows.

User request:
{user_request}

Available tools:
{json.dumps(definitions, indent=2, ensure_ascii=False)}

Previous conversation:
{conversation_context}

Instructions:
1. Break the request into an ordered sequence of tool calls.
2. Use only tools from the available tools list.
3. Provide arguments matching each tool's schema.
4. Do not invent tools or arguments.
5. If no tool is required, return an empty steps list.
6. Return only valid JSON using this structure:

{{
    "explanation": "Brief explanation of the plan",
    "steps": [
        {{
            "tool_name": "tool_name",
            "arguments": {{}}
        }}
    ]
}}
"""

    @staticmethod
    def parse_plan(
            response: str,
            available_tools: list[ToolSchema],
    ) -> MultiStepPlan:
        if not isinstance(response, str):
            raise TypeError("LLM response must be a string.")

        if not response.strip():
            raise ValueError("LLM response cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        normalized_response = response.strip()

        # Remove Markdown JSON code fences when present.
        if normalized_response.startswith("```"):
            lines = normalized_response.splitlines()

            lines = lines[1:]

            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]

            normalized_response = "\n".join(lines).strip()

        try:
            data = json.loads(normalized_response)
        except json.JSONDecodeError as exc:
            raise ValueError("LLM returned invalid JSON.") from exc

        if not isinstance(data, dict):
            raise TypeError("LLM plan must be a JSON object.")

        raw_steps = data.get("steps")
        if not isinstance(raw_steps, list):
            raise ValueError("Plan must contain a steps list.")

        explanation = data.get("explanation", "")
        if not isinstance(explanation, str):
            raise TypeError("Plan explanation must be a string.")

        tool_map = {tool.name: tool for tool in available_tools}

        if len(tool_map) != len(available_tools):
            raise ValueError("Duplicate available tool names.")

        steps = []

        for raw_step in raw_steps:
            if not isinstance(raw_step, dict):
                raise TypeError("Each plan step must be an object.")

            tool_name = raw_step.get("tool_name")
            arguments = raw_step.get("arguments")

            if not isinstance(tool_name, str) or not tool_name.strip():
                raise ValueError("Step tool name cannot be empty.")

            if tool_name not in tool_map:
                raise ValueError(f"Unknown tool: {tool_name}")

            if not isinstance(arguments, dict):
                raise TypeError("Step arguments must be an object.")

            schema = tool_map[tool_name]
            properties = schema.parameters["properties"]
            required = schema.parameters.get("required", [])

            missing = [key for key in required if key not in arguments]
            unexpected = [key for key in arguments if key not in properties]

            if missing:
                raise ValueError(
                    f"Missing required arguments for {tool_name}: {missing}"
                )

            if unexpected:
                raise ValueError(
                    f"Unexpected arguments for {tool_name}: {unexpected}"
                )

            steps.append(
                ReasoningStep(
                    tool_name=tool_name,
                    arguments=arguments.copy(),
                )
            )

        return MultiStepPlan(
            steps=tuple(steps),
            explanation=explanation,
        )

    def create_plan(
                self,
                provider_name: str,
                model_name: str,
                user_request: str,
                available_tools: list[ToolSchema],
                conversation_history: ConversationHistory | None = None,
                history_limit: int = 10,
        ) -> MultiStepPlan:

        prompt = self.build_prompt(
            user_request,
            available_tools,
            conversation_history,
            history_limit,
        )

        response = self.llm_service.generate_response(
            provider_name,
            model_name,
            prompt,
        )

        print("\n=== RAW LLM RESPONSE ===")
        print(repr(response))
        print("=== END RAW LLM RESPONSE ===\n")



        return self.parse_plan(response, available_tools)
