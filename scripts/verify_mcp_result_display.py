
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp import StdioServerParameters

from aura.mcp.execution import MCPToolExecutor
from aura.mcp.result_display import MCPToolResultFormatter


async def main():
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "aura.mcp.server"],
    )

    executor = MCPToolExecutor(server_parameters)

    # Execute addition tool
    addition_result = await executor.execute_tool(
        "add_numbers",
        {"a": 10, "b": 20},
    )

    print("\n=== Addition Tool Result ===")
    print(MCPToolResultFormatter.format_result(addition_result))

    # Execute greeting tool
    greeting_result = await executor.execute_tool(
        "greet_user",
        {"name": "AURA"},
    )

    print("\n=== Greeting Tool Result ===")
    print(MCPToolResultFormatter.format_result(greeting_result))


if __name__ == "__main__":
    asyncio.run(main())
