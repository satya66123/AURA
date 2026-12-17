
import asyncio
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp import StdioServerParameters

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.multi_step_reasoning import MultiStepReasoner
from aura.agents.multi_step_workflow import MultiStepToolWorkflow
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

    agent = AIAgent(
        config=AgentConfig(
            name="AURA Multi-Step Agent",
            description="Demonstrates multi-step MCP workflows.",
        ),
        multi_step_reasoner=MultiStepReasoner(),
        multi_step_workflow=MultiStepToolWorkflow(),
        tool_executor=MCPToolExecutor(server_parameters),
    )

    user_request = (
        "First add 10 and 20 using the addition tool. "
        "Then greet the user named AURA using the greeting tool."
    )

    print("\n=== AURA Multi-Step Agentic Workflow ===")
    print("Provider:", provider_name)
    print("Model:", model_name)
    print("User request:", user_request)

    result = await agent.execute_multi_step_request(
        provider_name=provider_name,
        model_name=model_name,
        user_request=user_request,
        available_tools=available_tools,
    )

    plan = result["plan"]
    workflow_result = result["workflow_result"]

    print("\n=== LLM Generated Execution Plan ===")
    print("Explanation:", plan.explanation)

    for index, step in enumerate(plan.steps, start=1):
        print(f"Step {index}: {step.tool_name}")
        print("Arguments:", step.arguments)

    print("\n=== MCP Execution Results ===")

    for index, tool_result in enumerate(
        workflow_result.results,
        start=1,
    ):
        print(f"Step {index}: {tool_result.tool_name}")
        print("Output:", tool_result.content)
        print("Error:", tool_result.is_error)

    print("\n=== Workflow Summary ===")
    print("Planned steps:", workflow_result.planned_steps)
    print("Completed steps:", workflow_result.completed_steps)
    print("Successful steps:", workflow_result.successful_steps)
    print("Failed steps:", workflow_result.failed_steps)
    print("Skipped steps:", workflow_result.skipped_steps)
    print("Workflow successful:", workflow_result.is_successful)


if __name__ == "__main__":
    asyncio.run(main())
