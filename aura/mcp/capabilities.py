
"""Educational registry for MCP capabilities."""

from dataclasses import dataclass


@dataclass(frozen=True)
class MCPTool:
    """Represents an action exposed by an MCP server."""

    name: str
    description: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Tool description cannot be empty.")


@dataclass(frozen=True)
class MCPResource:
    """Represents data exposed by an MCP server."""

    uri: str
    name: str
    description: str

    def __post_init__(self):
        if not self.uri or not self.uri.strip():
            raise ValueError("Resource URI cannot be empty.")

        if not self.name or not self.name.strip():
            raise ValueError("Resource name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Resource description cannot be empty.")


@dataclass(frozen=True)
class MCPPrompt:
    """Represents a reusable prompt template."""

    name: str
    description: str
    template: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Prompt name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Prompt description cannot be empty.")

        if not self.template or not self.template.strip():
            raise ValueError("Prompt template cannot be empty.")


class MCPCapabilityRegistry:
    """Stores and discovers basic MCP capability definitions."""

    def __init__(self):
        self._tools = {}
        self._resources = {}
        self._prompts = {}

    def register_tool(self, tool: MCPTool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")

        self._tools[tool.name] = tool

    def register_resource(self, resource: MCPResource) -> None:
        if resource.uri in self._resources:
            raise ValueError(
                f"Resource already registered: {resource.uri}"
            )

        self._resources[resource.uri] = resource

    def register_prompt(self, prompt: MCPPrompt) -> None:
        if prompt.name in self._prompts:
            raise ValueError(
                f"Prompt already registered: {prompt.name}"
            )

        self._prompts[prompt.name] = prompt

    def list_tools(self) -> list[MCPTool]:
        return list(self._tools.values())

    def list_resources(self) -> list[MCPResource]:
        return list(self._resources.values())

    def list_prompts(self) -> list[MCPPrompt]:
        return list(self._prompts.values())

    def get_summary(self) -> dict:
        return {
            "tools": [tool.name for tool in self.list_tools()],
            "resources": [
                resource.uri for resource in self.list_resources()
            ],
            "prompts": [
                prompt.name for prompt in self.list_prompts()
            ],
        }
