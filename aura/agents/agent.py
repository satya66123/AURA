
from dataclasses import dataclass

from aura.mcp.client import MCPClient
from aura.tools.tool_selection import ToolSelectionResult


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
    """AI agent foundation with MCP client and tool execution support."""

    def __init__(
        self,
        config: AgentConfig,
        mcp_client: MCPClient | None = None,
        tool_selector=None,
        tool_workflow=None,
        tool_executor=None,
    ):
        self.config = config
        self.mcp_client = mcp_client

        self.tool_selector = tool_selector
        self.tool_workflow = tool_workflow
        self.tool_executor = tool_executor

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def description(self) -> str:
        return self.config.description

    def connect_mcp_client(self, mcp_client: MCPClient):
        if not isinstance(mcp_client, MCPClient):
            raise TypeError("Expected an MCPClient instance.")

        if not mcp_client.is_initialized():
            raise RuntimeError("MCP client must be initialized first.")

        self.mcp_client = mcp_client
        return self.mcp_client

    def has_mcp_client(self) -> bool:
        return (
            self.mcp_client is not None
            and self.mcp_client.is_initialized()
        )

    def get_mcp_client(self) -> MCPClient:
        if self.mcp_client is None:
            raise RuntimeError("No MCP client is attached to this agent.")

        if not self.mcp_client.is_initialized():
            raise RuntimeError("MCP client is not initialized.")

        return self.mcp_client

    async def execute_request(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        available_tools: list,
    ) -> dict:
        """Select, execute, and process MCP tools for a user request."""

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        if self.tool_selector is None:
            raise RuntimeError("No LLM tool selector is configured.")

        if self.tool_workflow is None:
            raise RuntimeError("No MCP tool workflow is configured.")

        if self.tool_executor is None:
            raise RuntimeError("No MCP tool executor is configured.")

        selection = self.tool_selector.select_tool(
            provider_name,
            model_name,
            user_request,
            available_tools,
        )

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError(
                "Tool selector returned an invalid selection result."
            )

        # No tool is required: return the LLM's direct response.
        if not selection.has_tool_calls:
            return {
                "tool_results": (),
                "final_response": selection.content or "",
            }

        # Execute selected tools through the asynchronous MCP executor.
        results = await self.tool_workflow.execute_mcp_tools(
            selection,
            self.tool_executor,
        )

        # Ask the LLM to interpret the execution results.
        final_response = self.tool_workflow.get_final_response(
            provider_name,
            model_name,
            user_request,
            results,
        )

        return {
            "tool_results": results,
            "final_response": final_response,
        }

    def get_status(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "status": "initialized",
            "mcp_connected": self.has_mcp_client(),
        }
