import asyncio
import sys
from pathlib import Path

# Add the AURA project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp import StdioServerParameters

from aura.mcp.discovery import MCPToolDiscovery


async def main():
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "aura.mcp.server"],
    )

    discovery = MCPToolDiscovery(server_parameters)

    tools = await discovery.discover_tools()


    print("\nDiscovered MCP Tools and Input Schemas:")

    for tool in tools:
        print(f"\nTool: {tool.name}")
        print(f"Description: {tool.description}")
        print(f"Input Schema: {tool.input_schema}")
        print(f"Required Parameters: {tool.required_parameters}")
        print(f"Parameter Types: {tool.parameter_types}")

    print(f"\nTotal tools discovered: {len(tools)}")



if __name__ == "__main__":
    asyncio.run(main())