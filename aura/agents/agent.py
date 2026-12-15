
from dataclasses import dataclass

@dataclass(frozen=True)
class AgentConfig:
    """Basic configuration for an AI agent."""

    name: str
    description: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Agent name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Agent description cannot be empty.")

class AIAgent:
    """Basic AI agent foundation for AURA."""

    def __init__(self, config: AgentConfig):
        self.config = config

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def description(self) -> str:
        return self.config.description

    def get_status(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "status": "initialized",
        }