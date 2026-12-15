
"""Represents the main participants in MCP architecture."""

from dataclasses import dataclass

from aura.mcp.constants import MCP_ROLES


@dataclass(frozen=True)
class MCPParticipant:
    """Describes an MCP participant and its responsibility."""

    role: str
    name: str
    responsibility: str

    def __post_init__(self):
        if self.role not in MCP_ROLES:
            raise ValueError(f"Unsupported MCP role: {self.role}")

        if not self.name or not self.name.strip():
            raise ValueError("Participant name cannot be empty.")

        if not self.responsibility or not self.responsibility.strip():
            raise ValueError("Participant responsibility cannot be empty.")


def create_default_participants() -> tuple[MCPParticipant, ...]:
    """Create the three main participants in AURA's MCP architecture."""

    return (
        MCPParticipant(
            role="host",
            name="AURA Application",
            responsibility=(
                "Manages the AI application, user interaction, "
                "and MCP client connections."
            ),
        ),
        MCPParticipant(
            role="client",
            name="AURA MCP Client",
            responsibility=(
                "Maintains communication with an MCP server "
                "and sends requests to it."
            ),
        ),
        MCPParticipant(
            role="server",
            name="AURA MCP Server",
            responsibility=(
                "Exposes tools, resources, and prompts to "
                "connected MCP clients."
            ),
        ),
    )
