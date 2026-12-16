
import pytest
from unittest.mock import MagicMock

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.sequential_workflow import SequentialToolWorkflow
from aura.tools.tool_selection import (
    ToolCall,
    ToolSelectionResult,
)

@pytest.fixture
def setup_agent():
    tool_selector = MagicMock()

    tool_runner = MagicMock(
        side_effect=[
            {"value": 10},
            {"value": 20},
            {"value": 30},
        ]
    )

    workflow = SequentialToolWorkflow(tool_runner)

    agent = AIAgent(
        config=AgentConfig(
            name="AURA",
            description="AI Unified Reasoning Assistant",
        ),
        tool_selector=tool_selector,
        sequential_workflow=workflow,
    )

    selection = ToolSelectionResult(
        tool_calls=(
            ToolCall("step_one", {}),
            ToolCall("step_two", {}),
            ToolCall("step_three", {}),
        )
    )

    tool_selector.select_tool.return_value = selection

    return agent, tool_selector, tool_runner, selection

def test_agent_executes_sequential_tools(setup_agent):
    agent, _, runner, _ = setup_agent

    result = agent.execute_sequential_request(
        "ollama",
        "qwen2.5:1.5b",
        "Execute all steps",
        [],
    )

    assert len(result["tool_results"]) == 3
    assert runner.call_count == 3

def test_agent_preserves_tool_execution_order(setup_agent):
    agent, _, runner, _ = setup_agent

    agent.execute_sequential_request(
        "ollama",
        "qwen2.5:1.5b",
        "Execute all steps",
        [],
    )

    assert [
        call.args[0] for call in runner.call_args_list
    ] == ["step_one", "step_two", "step_three"]

def test_agent_uses_llm_tool_selection(setup_agent):
    agent, selector, _, _ = setup_agent

    agent.execute_sequential_request(
        "ollama",
        "qwen2.5:1.5b",
        "Execute all steps",
        [{"name": "step_one"}],
    )

    selector.select_tool.assert_called_once_with(
        "ollama",
        "qwen2.5:1.5b",
        "Execute all steps",
        [{"name": "step_one"}],
    )

def test_agent_rejects_missing_sequential_workflow():
    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        tool_selector=MagicMock(),
    )

    with pytest.raises(RuntimeError, match="No sequential tool workflow"):
        agent.execute_sequential_request(
            "ollama",
            "qwen2.5:1.5b",
            "Execute steps",
            [],
        )

def test_agent_returns_direct_response_without_tools(setup_agent):
    agent, selector, runner, _ = setup_agent

    selector.select_tool.return_value = ToolSelectionResult(
        tool_calls=(),
        content="No tool execution is required.",
    )

    result = agent.execute_sequential_request(
        "ollama",
        "qwen2.5:1.5b",
        "Explain MCP",
        [],
    )

    assert result["tool_results"] == ()
    assert result["final_response"] == "No tool execution is required."
    runner.assert_not_called()

def test_agent_reports_sequential_workflow_status(setup_agent):
    agent, _, _, _ = setup_agent

    assert agent.get_status()["sequential_workflow_configured"] is True