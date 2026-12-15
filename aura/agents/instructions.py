
from dataclasses import dataclass


@dataclass(frozen=True)
class AgentInstructions:
    role: str
    objective: str
    rules: tuple[str, ...] = ()

    def __post_init__(self):
        if not self.role or not self.role.strip():
            raise ValueError("Agent role cannot be empty.")

        if not self.objective or not self.objective.strip():
            raise ValueError("Agent objective cannot be empty.")


class SystemPromptBuilder:
    """Builds a system prompt from agent instructions."""

    @staticmethod
    def build(instructions: AgentInstructions) -> str:
        lines = [
            f"Role: {instructions.role}",
            f"Objective: {instructions.objective}",
        ]

        if instructions.rules:
            lines.append("Rules:")
            lines.extend(f"- {rule}" for rule in instructions.rules)

        return "\n".join(lines)
