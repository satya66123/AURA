
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp import StdioServerParameters

from aura.mcp.execution import MCPToolExecutor


async def main():
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "aura.mcp.server"],
    )

    executor = MCPToolExecutor(server_parameters)

    # Execute add_numbers
    print("\nExecuting add_numbers...")
    addition_result = await executor.execute_tool(
        "add_numbers",
        {"a": 10, "b": 20},
    )

    print(f"Tool: {addition_result.tool_name}")
    print(f"Result: {addition_result.content}")
    print(f"Error: {addition_result.is_error}")

    # Execute greet_user
    print("\nExecuting greet_user...")
    greeting_result = await executor.execute_tool(
        "greet_user",
        {"name": "AURA"},
    )

    print(f"Tool: {greeting_result.tool_name}")
    print(f"Result: {greeting_result.content}")
    print(f"Error: {greeting_result.is_error}")


if __name__ == "__main__":
    asyncio.run(main())
