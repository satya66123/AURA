
from dataclasses import dataclass

@dataclass(frozen=True)
class ReasoningRequest:
    goal: str
    context: str = ""

    def __post_init__(self):
        if not self.goal or not self.goal.strip():
            raise ValueError("Reasoning goal cannot be empty.")

@dataclass(frozen=True)
class AgentDecision:
    action: str
    explanation: str

    def __post_init__(self):
        if not self.action or not self.action.strip():
            raise ValueError("Decision action cannot be empty.")

        if not self.explanation or not self.explanation.strip():
            raise ValueError("Decision explanation cannot be empty.")

class AgentReasoner:
    """Prepares reasoning requests and records agent decisions."""

    @staticmethod
    def create_request(goal: str, context: str = "") -> ReasoningRequest:
        return ReasoningRequest(goal=goal, context=context)

    @staticmethod
    def create_decision(action: str, explanation: str) -> AgentDecision:
        return AgentDecision(action=action, explanation=explanation)