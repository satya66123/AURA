
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp import StdioServerParameters

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.llm_tool_selector import LLMToolSelector
from aura.agents.mcp_tool_workflow import MCPToolWorkflow
from aura.mcp.execution import MCPToolExecutor
from aura.tools.tool_schema import ToolSchema


async def main():
    provider_name = "ollama"
    model_name = "qwen2.5:1.5b"

    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=["-m", "aura.mcp.server"],
    )

    available_tools = [
        ToolSchema(
            name="add_numbers",
            description="Add two numbers and return their sum.",
            parameters={
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        ),
        ToolSchema(
            name="greet_user",
            description="Generate a greeting for a user.",
            parameters={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                },
                "required": ["name"],
            },
        ),
    ]

    selector = LLMToolSelector()

    workflow = MCPToolWorkflow(
        tool_runner=lambda name, arguments: None
    )

    executor = MCPToolExecutor(server_parameters)

    agent = AIAgent(
        config=AgentConfig(
            name="AURA Demonstration Agent",
            description="Demonstrates LLM-driven MCP tool execution.",
        ),
        tool_selector=selector,
        tool_workflow=workflow,
        tool_executor=executor,
    )

    user_request = "Add 10 and 20 using the available addition tool."

    print("\n=== AURA Agentic Tool Workflow ===")
    print("Provider:", provider_name)
    print("Model:", model_name)
    print("User request:", user_request)

    result = await agent.execute_request(
        provider_name=provider_name,
        model_name=model_name,
        user_request=user_request,
        available_tools=available_tools,
    )

    print("\n=== MCP Tool Execution Results ===")

    for tool_result in result["tool_results"]:
        print("Selected tool:", tool_result.tool_name)
        print("Output:", tool_result.content)
        print("Error:", tool_result.is_error)

    print("\n=== LLM Final Response ===")
    print(result["final_response"])


if __name__ == "__main__":
    asyncio.run(main())
