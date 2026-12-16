
import json
from dataclasses import dataclass

from aura.agents.conversation_history import ConversationHistory
from aura.agents.instructions import (
    AgentInstructions,
    SystemPromptBuilder,
)
from aura.providers.llm_service import LLMService


@dataclass(frozen=True)
class ReasoningRequest:
    goal: str
    context: str = ""

    def __post_init__(self):
        if not isinstance(self.goal, str) or not self.goal.strip():
            raise ValueError("Reasoning goal cannot be empty.")

        if not isinstance(self.context, str):
            raise TypeError("Reasoning context must be a string.")


@dataclass(frozen=True)
class AgentDecision:
    action: str
    explanation: str

    def __post_init__(self):
        if not isinstance(self.action, str):
            raise TypeError("Decision action must be a string.")

        if not self.action.strip():
            raise ValueError("Decision action cannot be empty.")

        if not isinstance(self.explanation, str):
            raise TypeError("Decision explanation must be a string.")

        if not self.explanation.strip():
            raise ValueError("Decision explanation cannot be empty.")


class AgentReasoner:
    """Creates reasoning requests and obtains LLM-based decisions."""

    REQUIRED_DECISION_FIELDS = {"action", "explanation"}

    def __init__(self, llm_service=None):
        self.llm_service = llm_service or LLMService()

    @staticmethod
    def create_request(goal: str, context: str = "") -> ReasoningRequest:
        return ReasoningRequest(goal=goal, context=context)

    @staticmethod
    def create_decision(action: str, explanation: str) -> AgentDecision:
        return AgentDecision(
            action=action,
            explanation=explanation,
        )

    @staticmethod
    def format_conversation_history(
        conversation_history: ConversationHistory,
        limit: int = 10,
    ) -> str:
        """Format recent conversation messages for an LLM prompt."""
        if not isinstance(conversation_history, ConversationHistory):
            raise TypeError("Expected a ConversationHistory instance.")

        messages = conversation_history.get_recent_messages(limit)

        if not messages:
            return "No previous conversation messages."

        return "\n".join(
            f"{message.role.capitalize()}: {message.content}"
            for message in messages
        )

    @classmethod
    def parse_decision_response(cls, response: str) -> AgentDecision:
        """Validate and convert an LLM JSON response into an AgentDecision."""
        if not isinstance(response, str) or not response.strip():
            raise ValueError("LLM returned an empty reasoning response.")

        try:
            decision_data = json.loads(response)
        except json.JSONDecodeError as error:
            raise ValueError(
                "LLM returned an invalid JSON decision."
            ) from error

        if not isinstance(decision_data, dict):
            raise ValueError("LLM decision must be a JSON object.")

        actual_fields = set(decision_data.keys())

        if actual_fields != cls.REQUIRED_DECISION_FIELDS:
            raise ValueError(
                "LLM decision must contain exactly "
                "'action' and 'explanation' fields."
            )

        action = decision_data["action"]
        explanation = decision_data["explanation"]

        if not isinstance(action, str):
            raise TypeError("Decision action must be a string.")

        if not isinstance(explanation, str):
            raise TypeError("Decision explanation must be a string.")

        if not action.strip():
            raise ValueError("Decision action cannot be empty.")

        if not explanation.strip():
            raise ValueError("Decision explanation cannot be empty.")

        return cls.create_decision(
            action=action.strip(),
            explanation=explanation.strip(),
        )

    def reason(
        self,
        request: ReasoningRequest,
        provider_name: str,
        model_name: str,
        instructions: AgentInstructions | None = None,
        conversation_history: ConversationHistory | None = None,
        history_limit: int = 10,
    ) -> AgentDecision:
        """Use an LLM to reason about a goal and return a structured decision."""
        if not isinstance(request, ReasoningRequest):
            raise TypeError("Expected a ReasoningRequest instance.")

        if not isinstance(provider_name, str) or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not isinstance(model_name, str) or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if conversation_history is not None:
            if not isinstance(conversation_history, ConversationHistory):
                raise TypeError("Expected a ConversationHistory instance.")

            conversation_context = self.format_conversation_history(
                conversation_history,
                history_limit,
            )
        else:
            conversation_context = "No previous conversation messages."

        if instructions is None:
            instructions = AgentInstructions(
                role="AI Reasoning Agent",
                objective=(
                    "Analyze the user's goal, context, and conversation history, "
                    "then determine the most appropriate action."
                ),
                rules=(
                    "Return only valid JSON.",
                    "Include an action field.",
                    "Include an explanation field.",
                    "Use conversation history when it is relevant.",
                    "Do not include Markdown formatting.",
                ),
            )

        system_prompt = SystemPromptBuilder.build(instructions)

        prompt = (
            f"{system_prompt}\n\n"
            "Analyze the following reasoning request.\n\n"
            f"Goal: {request.goal}\n"
            f"Context: {request.context or 'No additional context'}\n\n"
            "Recent conversation history:\n"
            f"{conversation_context}\n\n"
            "Return a JSON object with exactly these fields:\n"
            '{"action": "appropriate_action", '
            '"explanation": "reason for selecting this action"}'
        )

        response = self.llm_service.generate_response(
            provider_name=provider_name,
            model_name=model_name,
            prompt=prompt,
        )

        return self.parse_decision_response(response)


