from dataclasses import dataclass

from mcp.server.fastmcp import FastMCP


@dataclass(frozen=True)
class MCPServerConfig:
    name: str = "AURA MCP Server"
    version: str = "1.0.0"

    def __post_init__(self):
        if not self.name.strip():
            raise ValueError("Server name cannot be empty")

        if not self.version.strip():
            raise ValueError("Server version cannot be empty")


class AURAMCPServer:
    def __init__(self, config: MCPServerConfig | None = None):
        self.config = config or MCPServerConfig()
        self.server = FastMCP(self.config.name)

    def get_server(self):
        return self.server

    def get_status(self):
        return {
            "server_name": self.config.name,
            "server_version": self.config.version,
            "server_type": "FastMCP",
            "initialized": self.server is not None,
        }

    def run(self):
        self.server.run()

    def register_tool(self, name: str, description: str):
        if not name.strip():
            raise ValueError("Tool name cannot be empty")

        if not description.strip():
            raise ValueError("Tool description cannot be empty")

        def decorator(function):
            self.server.tool(name=name, description=description)(function)
            return function

        return decorator

    def register_resource(self, config, content: str):
        if not content:
            raise ValueError("Resource content cannot be empty")

        @self.server.resource(
            config.uri,
            name=config.name,
            description=config.description,
            mime_type=config.mime_type,
        )
        def resource_handler() -> str:
            return content

        return resource_handler

    async def list_resources(self):
        return await self.server.list_resources()

    def register_prompt(self, config):
        if not config.name.strip():
            raise ValueError("Prompt name cannot be empty")

        if not config.template.strip():
            raise ValueError("Prompt template cannot be empty")

        required_arguments = sorted(config.get_required_arguments())

        def prompt_handler(**arguments):
            from aura.mcp.prompts import MCPPromptRegistry

            registry = MCPPromptRegistry()
            registry.register_prompt(config)

            return registry.get_prompt(config.name, arguments)

        prompt_handler.__name__ = config.name

        self.server.prompt(
            name=config.name,
            description=config.description,
        )(prompt_handler)

        return prompt_handler

    async def list_prompts(self):
        return await self.server.list_prompts()

    async def list_tools(self):
        return await self.server.list_tools()


def create_server(config: MCPServerConfig | None = None):
    return AURAMCPServer(config)


mcp_server = create_server()
mcp = mcp_server.get_server()


if __name__ == "__main__":
    from aura.mcp.tools import register_default_tools

    register_default_tools(mcp_server)
    mcp_server.run()