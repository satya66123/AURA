
import pytest

from aura.agents.multi_step_reasoning import (
    MultiStepPlan,
    ReasoningStep,
)

from aura.agents.multi_step_workflow import (
    MultiStepToolWorkflow,
    MultiStepWorkflowResult,
)
from aura.agents.multi_step_workflow import MultiStepToolWorkflow
from aura.mcp.execution import MCPToolExecutionResult
from aura.tools.tool_result import ToolResult


class MockMCPExecutor:
    def __init__(self, results=None, fail_on=None):
        self.results = results or {}
        self.fail_on = fail_on
        self.calls = []

    async def execute_tool(self, tool_name, arguments):
        self.calls.append((tool_name, arguments))

        if tool_name == self.fail_on:
            raise RuntimeError("Execution failed")

        return self.results.get(
            tool_name,
            MCPToolExecutionResult(
                tool_name=tool_name,
                arguments=arguments,
                content=("Executed successfully",),
                is_error=False,
            ),
        )


@pytest.fixture
def workflow():
    return MultiStepToolWorkflow()


@pytest.fixture
def plan():
    return MultiStepPlan(
        steps=(
            ReasoningStep("get_weather", {"city": "Hyderabad"}),
            ReasoningStep("create_report", {"city": "Hyderabad"}),
        ),
        explanation="Get weather and create a report.",
    )


@pytest.mark.asyncio
async def test_execute_all_plan_steps_in_order(workflow, plan):
    executor = MockMCPExecutor()

    results = await workflow.execute(plan, executor)

    assert len(results) == 2
    assert [call[0] for call in executor.calls] == [
        "get_weather",
        "create_report",
    ]


@pytest.mark.asyncio
async def test_collect_results_for_each_step(workflow, plan):
    executor = MockMCPExecutor()

    results = await workflow.execute(plan, executor)

    assert all(isinstance(result, ToolResult) for result in results)
    assert all(not result.is_error for result in results)


@pytest.mark.asyncio
async def test_stop_execution_after_tool_failure(workflow, plan):
    executor = MockMCPExecutor(fail_on="get_weather")

    results = await workflow.execute(plan, executor)

    assert len(results) == 1
    assert results[0].is_error is True
    assert len(executor.calls) == 1


@pytest.mark.asyncio
async def test_preserve_mcp_error_result(workflow, plan):
    error_result = MCPToolExecutionResult(
        tool_name="get_weather",
        arguments={"city": "Hyderabad"},
        content=("Weather service unavailable",),
        is_error=True,
    )

    executor = MockMCPExecutor(
        results={"get_weather": error_result}
    )

    results = await workflow.execute(plan, executor)

    assert len(results) == 1
    assert results[0].is_error is True
    assert "Weather service unavailable" in results[0].content
    assert len(executor.calls) == 1


@pytest.mark.asyncio
async def test_execute_empty_plan(workflow):
    plan = MultiStepPlan(steps=())
    executor = MockMCPExecutor()

    results = await workflow.execute(plan, executor)

    assert results == ()
    assert executor.calls == []


@pytest.mark.asyncio
async def test_reject_invalid_plan(workflow):
    with pytest.raises(TypeError):
        await workflow.execute("invalid", MockMCPExecutor())


@pytest.mark.asyncio
async def test_reject_invalid_executor(workflow, plan):
    with pytest.raises(TypeError):
        await workflow.execute(plan, object())


@pytest.mark.asyncio
async def test_collect_structured_workflow_results(workflow, plan):
    executor = MockMCPExecutor()

    summary = await workflow.execute_with_summary(plan, executor)

    assert isinstance(summary, MultiStepWorkflowResult)
    assert summary.planned_steps == 2
    assert summary.completed_steps == 2
    assert summary.successful_steps == 2
    assert summary.failed_steps == 0
    assert summary.skipped_steps == 0
    assert summary.is_successful is True


@pytest.mark.asyncio
async def test_summary_preserves_plan_explanation(workflow, plan):
    summary = await workflow.execute_with_summary(
        plan,
        MockMCPExecutor(),
    )

    assert summary.plan_explanation == plan.explanation


@pytest.mark.asyncio
async def test_summary_tracks_failed_and_skipped_steps(workflow, plan):
    executor = MockMCPExecutor(fail_on="get_weather")

    summary = await workflow.execute_with_summary(plan, executor)

    assert summary.planned_steps == 2
    assert summary.completed_steps == 1
    assert summary.successful_steps == 0
    assert summary.failed_steps == 1
    assert summary.skipped_steps == 1
    assert summary.is_successful is False


@pytest.mark.asyncio
async def test_summary_handles_empty_plan(workflow):
    plan = MultiStepPlan(steps=())

    summary = await workflow.execute_with_summary(
        plan,
        MockMCPExecutor(),
    )

    assert summary.planned_steps == 0
    assert summary.completed_steps == 0
    assert summary.skipped_steps == 0
    assert summary.is_successful is True


def test_summary_converts_results_to_dictionary(plan):
    result = ToolResult(
        tool_name="get_weather",
        content='{"temperature": 30}',
    )

    summary = MultiStepWorkflowResult(
        plan_explanation=plan.explanation,
        planned_steps=2,
        results=(result,),
    )

    data = summary.to_dict()

    assert data["planned_steps"] == 2
    assert data["completed_steps"] == 1
    assert data["successful_steps"] == 1
    assert data["skipped_steps"] == 1
    assert data["results"][0]["tool_name"] == "get_weather"


def test_summary_rejects_invalid_results():
    with pytest.raises(TypeError):
        MultiStepWorkflowResult(
            plan_explanation="Test",
            planned_steps=1,
            results=("invalid",),
        )


@pytest.mark.asyncio
async def test_reject_invalid_mcp_execution_result(workflow, plan):
    class InvalidExecutor:
        async def execute_tool(self, tool_name, arguments):
            return "invalid result"

    results = await workflow.execute(plan, InvalidExecutor())

    assert len(results) == 1
    assert results[0].is_error is True
    assert "invalid execution result" in results[0].content.lower()


@pytest.mark.asyncio
async def test_summary_stops_after_invalid_execution_result(workflow, plan):
    class InvalidExecutor:
        def __init__(self):
            self.calls = []

        async def execute_tool(self, tool_name, arguments):
            self.calls.append(tool_name)
            return "invalid result"

    executor = InvalidExecutor()

    summary = await workflow.execute_with_summary(plan, executor)

    assert summary.planned_steps == 2
    assert summary.completed_steps == 1
    assert summary.failed_steps == 1
    assert summary.skipped_steps == 1
    assert summary.is_successful is False
    assert len(executor.calls) == 1

