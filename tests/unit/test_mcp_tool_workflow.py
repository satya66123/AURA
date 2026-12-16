
import pytest

from aura.agents.mcp_tool_workflow import MCPToolWorkflow
from aura.tools.tool_selection import (
    ToolCall,
    ToolSelectionResult,
)
from aura.mcp.execution import MCPToolExecutionResult


class MockToolRunner:
    def __init__(self):
        self.calls = []

    def __call__(self, tool_name, arguments):
        self.calls.append((tool_name, arguments))

        if tool_name == "add_numbers":
            return {"result": arguments["a"] + arguments["b"]}

        if tool_name == "failing_tool":
            raise RuntimeError("Tool execution failed")

        return "Hello from AURA"


class MockLLMService:
    def __init__(self):
        self.last_call = None

    def generate_response(self, provider_name, model_name, prompt):
        self.last_call = (provider_name, model_name, prompt)
        return "The final answer is 30."


@pytest.fixture
def tool_runner():
    return MockToolRunner()


@pytest.fixture
def llm_service():
    return MockLLMService()


@pytest.fixture
def workflow(tool_runner, llm_service):
    return MCPToolWorkflow(tool_runner, llm_service)


def test_execute_single_tool(workflow):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    results = workflow.execute_tools(selection)

    assert len(results) == 1
    assert results[0].tool_name == "add_numbers"
    assert results[0].content == '{"result": 30}'
    assert results[0].is_error is False


def test_execute_multiple_tools(workflow, tool_runner):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 2, "b": 3}),
            ToolCall("greet_user", {}),
        )
    )

    results = workflow.execute_tools(selection)

    assert len(results) == 2
    assert len(tool_runner.calls) == 2


def test_tool_execution_error_is_processed(workflow):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("failing_tool", {}),
        )
    )

    results = workflow.execute_tools(selection)

    assert results[0].is_error is True
    assert results[0].content == "Tool execution failed"


def test_reject_invalid_selection(workflow):
    with pytest.raises(TypeError):
        workflow.execute_tools("invalid")


def test_build_followup_prompt():
    from aura.tools.tool_result import ToolResult

    results = (
        ToolResult("add_numbers", '{"result": 30}'),
    )

    prompt = MCPToolWorkflow.build_followup_prompt(
        "Add 10 and 20",
        results,
    )

    assert "Add 10 and 20" in prompt
    assert "add_numbers" in prompt
    assert '{"result": 30}' in prompt


def test_reject_empty_user_request():
    with pytest.raises(ValueError):
        MCPToolWorkflow.build_followup_prompt("", ())


def test_reject_invalid_result_type():
    with pytest.raises(TypeError):
        MCPToolWorkflow.build_followup_prompt(
            "Test request",
            ("invalid",),
        )


def test_send_results_to_llm(workflow, llm_service):
    from aura.tools.tool_result import ToolResult

    results = (
        ToolResult("add_numbers", '{"result": 30}'),
    )

    response = workflow.get_final_response(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        results,
    )

    assert response == "The final answer is 30."
    assert llm_service.last_call[0] == "ollama"
    assert llm_service.last_call[1] == "qwen2.5:1.5b"


def test_run_complete_workflow(workflow, tool_runner):
    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    result = workflow.run(
        "ollama",
        "qwen2.5:1.5b",
        "Add 10 and 20",
        selection,
    )

    assert result["final_response"] == "The final answer is 30."
    assert len(result["tool_results"]) == 1
    assert len(tool_runner.calls) == 1


def test_reject_invalid_tool_runner():
    with pytest.raises(TypeError):
        MCPToolWorkflow("invalid")



import asyncio

from unittest.mock import AsyncMock

from aura.mcp.execution import MCPToolExecutionResult


def test_execute_mcp_tool_successfully():
    executor = AsyncMock()
    executor.execute_tool.return_value = MCPToolExecutionResult(
        tool_name="add_numbers",
        arguments={"a": 10, "b": 20},
        content=("30",),
        is_error=False,
    )

    workflow = MCPToolWorkflow(lambda name, args: None)

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    results = asyncio.run(
        workflow.execute_mcp_tools(selection, executor)
    )

    assert len(results) == 1
    assert results[0].tool_name == "add_numbers"
    assert results[0].content == "30"
    assert results[0].is_error is False

    executor.execute_tool.assert_awaited_once_with(
        "add_numbers",
        {"a": 10, "b": 20},
    )


def test_execute_mcp_tool_error_result():
    executor = AsyncMock()
    executor.execute_tool.return_value = MCPToolExecutionResult(
        tool_name="add_numbers",
        arguments={"a": 10, "b": 20},
        content=("Invalid input",),
        is_error=True,
    )

    workflow = MCPToolWorkflow(lambda name, args: None)

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    results = asyncio.run(
        workflow.execute_mcp_tools(selection, executor)
    )

    assert results[0].content == "Invalid input"
    assert results[0].is_error is True


def test_execute_mcp_tool_handles_execution_exception():
    executor = AsyncMock()
    executor.execute_tool.side_effect = RuntimeError(
        "MCP connection failed."
    )

    workflow = MCPToolWorkflow(lambda name, args: None)

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("add_numbers", {"a": 10, "b": 20}),
        )
    )

    results = asyncio.run(
        workflow.execute_mcp_tools(selection, executor)
    )

    assert results[0].is_error is True
    assert results[0].content == "MCP connection failed."


def test_execute_mcp_tools_rejects_invalid_executor():
    workflow = MCPToolWorkflow(lambda name, args: None)

    selection = ToolSelectionResult(tool_calls=())

    with pytest.raises(TypeError, match="MCP executor"):
        asyncio.run(
            workflow.execute_mcp_tools(selection, None)
        )



from aura.tools.tool_result import ToolResultProcessor


def test_process_multiple_mcp_content_blocks():
    result = MCPToolExecutionResult(
        tool_name="example_tool",
        arguments={},
        content=("First result", "Second result"),
        is_error=False,
    )

    processed = ToolResultProcessor.process_mcp_result(result)

    assert processed.tool_name == "example_tool"
    assert processed.content == "First result\nSecond result"
    assert processed.is_error is False


def test_process_mcp_error_result():
    result = MCPToolExecutionResult(
        tool_name="failing_tool",
        arguments={},
        content=("Invalid input",),
        is_error=True,
    )

    processed = ToolResultProcessor.process_mcp_result(result)

    assert processed.is_error is True
    assert processed.content == "Invalid input"


def test_process_mcp_result_rejects_invalid_input():
    with pytest.raises(TypeError, match="MCPToolExecutionResult"):
        ToolResultProcessor.process_mcp_result("invalid")

