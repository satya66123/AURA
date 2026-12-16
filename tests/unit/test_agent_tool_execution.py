
from unittest.mock import AsyncMock, MagicMock

import pytest

from aura.agents.agent import AIAgent, AgentConfig
from aura.tools.tool_selection import ToolCall, ToolSelectionResult


@pytest.fixture
def tool_schema():
    from aura.tools.tool_schema import ToolSchema

    return ToolSchema(
        name="add_numbers",
        description="Add two numbers",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number"},
                "b": {"type": "number"},
            },
            "required": ["a", "b"],
        },
    )


@pytest.fixture
def agent_dependencies():
    selector = MagicMock()
    workflow = MagicMock()
    executor = MagicMock()

    workflow.execute_mcp_tools = AsyncMock()

    return selector, workflow, executor


@pytest.fixture
def agent(agent_dependencies):
    selector, workflow, executor = agent_dependencies

    return AIAgent(
        config=AgentConfig(
            name="AURA Assistant",
            description="Agent-driven MCP assistant",
        ),
        tool_selector=selector,
        tool_workflow=workflow,
        tool_executor=executor,
    )


@pytest.mark.asyncio
async def test_agent_selects_and_executes_mcp_tool(
    agent,
    agent_dependencies,
    tool_schema,
):
    selector, workflow, executor = agent_dependencies

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall(
                name="add_numbers",
                arguments={"a": 10, "b": 20},
            ),
        )
    )

    results = (MagicMock(),)

    selector.select_tool.return_value = selection
    workflow.execute_mcp_tools.return_value = results
    workflow.get_final_response.return_value = "The result is 30."

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        [tool_schema],
    )

    selector.select_tool.assert_called_once_with(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        [tool_schema],
    )

    workflow.execute_mcp_tools.assert_awaited_once_with(
        selection,
        executor,
    )

    workflow.get_final_response.assert_called_once_with(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        results,
    )

    assert response["tool_results"] == results
    assert response["final_response"] == "The result is 30."


@pytest.mark.asyncio
async def test_agent_returns_direct_response_when_no_tool_is_selected(
    agent,
    agent_dependencies,
):
    selector, workflow, executor = agent_dependencies

    selector.select_tool.return_value = ToolSelectionResult(
        tool_calls=(),
        content="I can answer this without using a tool.",
    )

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "What is an AI agent?",
        [],
    )

    assert response["tool_results"] == ()
    assert response["final_response"] == (
        "I can answer this without using a tool."
    )

    workflow.execute_mcp_tools.assert_not_awaited()
    workflow.get_final_response.assert_not_called()


@pytest.mark.asyncio
async def test_agent_handles_multiple_selected_tools(
    agent,
    agent_dependencies,
    tool_schema,
):
    selector, workflow, executor = agent_dependencies

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 5, "b": 10}),
            ToolCall("add_numbers", {"a": 20, "b": 30}),
        )
    )

    results = (MagicMock(), MagicMock())

    selector.select_tool.return_value = selection
    workflow.execute_mcp_tools.return_value = results
    workflow.get_final_response.return_value = "Both calculations completed."

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "Perform two calculations",
        [tool_schema],
    )

    workflow.execute_mcp_tools.assert_awaited_once_with(
        selection,
        executor,
    )

    assert len(response["tool_results"]) == 2
    assert response["final_response"] == "Both calculations completed."


@pytest.mark.asyncio
async def test_agent_rejects_missing_tool_selector():
    agent = AIAgent(
        AgentConfig("AURA", "Test agent"),
    )

    with pytest.raises(RuntimeError, match="No LLM tool selector"):
        await agent.execute_request(
            "ollama",
            "qwen2.5:1.5b",
            "Add 10 and 20",
            [],
        )


@pytest.mark.asyncio
async def test_agent_rejects_invalid_tool_selection(
    agent,
    agent_dependencies,
):
    selector, workflow, executor = agent_dependencies

    selector.select_tool.return_value = {"tool_calls": []}

    with pytest.raises(
        TypeError,
        match="invalid selection result",
    ):
        await agent.execute_request(
            "ollama",
            "qwen2.5:1.5b",
            "Add 10 and 20",
            [],
        )

    workflow.execute_mcp_tools.assert_not_awaited()


@pytest.mark.asyncio
async def test_agent_returns_mcp_execution_error_to_final_response(
    agent,
    agent_dependencies,
    tool_schema,
):
    selector, workflow, executor = agent_dependencies

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    error_result = MagicMock()
    error_result.tool_name = "add_numbers"
    error_result.content = "MCP connection failed."
    error_result.is_error = True

    results = (error_result,)

    selector.select_tool.return_value = selection
    workflow.execute_mcp_tools.return_value = results
    workflow.get_final_response.return_value = (
        "The calculation could not be completed because "
        "the MCP connection failed."
    )

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        [tool_schema],
    )

    assert response["tool_results"] == results
    assert response["tool_results"][0].is_error is True

    workflow.get_final_response.assert_called_once_with(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        results,
    )

    assert "MCP connection failed" in response["final_response"]


@pytest.mark.asyncio
async def test_agent_preserves_mixed_success_and_error_results(
    agent,
    agent_dependencies,
    tool_schema,
):
    selector, workflow, executor = agent_dependencies

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
            ToolCall("add_numbers", {"a": 5, "b": 5}),
        )
    )

    successful_result = MagicMock()
    successful_result.tool_name = "add_numbers"
    successful_result.content = "30"
    successful_result.is_error = False

    failed_result = MagicMock()
    failed_result.tool_name = "add_numbers"
    failed_result.content = "Invalid input"
    failed_result.is_error = True

    results = (successful_result, failed_result)

    selector.select_tool.return_value = selection
    workflow.execute_mcp_tools.return_value = results
    workflow.get_final_response.return_value = (
        "One operation succeeded and another failed."
    )

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "Perform two calculations",
        [tool_schema],
    )

    assert len(response["tool_results"]) == 2
    assert response["tool_results"][0].is_error is False
    assert response["tool_results"][1].is_error is True

    workflow.get_final_response.assert_called_once_with(
        "ollama",
        "qwen2.5:1.5b",
        "Perform two calculations",
        results,
    )


@pytest.mark.asyncio
async def test_agent_returns_final_response_from_workflow(
    agent,
    agent_dependencies,
    tool_schema,
):
    selector, workflow, executor = agent_dependencies

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    results = (MagicMock(),)

    selector.select_tool.return_value = selection
    workflow.execute_mcp_tools.return_value = results
    workflow.get_final_response.return_value = (
        "The answer is 30."
    )

    response = await agent.execute_request(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        [tool_schema],
    )

    assert response["final_response"] == "The answer is 30."
    assert response["tool_results"] is results



