from dataclasses import dataclass

from aura.agents.multi_step_reasoning import MultiStepPlan
from aura.mcp.execution import (
    MCPToolExecutionResult,
    MCPToolExecutor,
)
from aura.tools.tool_result import ToolResult, ToolResultProcessor


@dataclass(frozen=True)
class MultiStepWorkflowResult:
    """Structured summary of a multi-step workflow execution."""

    plan_explanation: str
    planned_steps: int
    results: tuple[ToolResult, ...]

    def __post_init__(self):
        if not isinstance(self.plan_explanation, str):
            raise TypeError("Plan explanation must be a string.")

        if not isinstance(self.planned_steps, int) or self.planned_steps < 0:
            raise ValueError("Planned steps must be a non-negative integer.")

        if not isinstance(self.results, tuple):
            raise TypeError("Results must be a tuple.")

        if not all(isinstance(result, ToolResult) for result in self.results):
            raise TypeError("Every result must be a ToolResult.")

        if len(self.results) > self.planned_steps:
            raise ValueError("Results cannot exceed planned steps.")

    @property
    def completed_steps(self) -> int:
        return len(self.results)

    @property
    def successful_steps(self) -> int:
        return sum(not result.is_error for result in self.results)

    @property
    def failed_steps(self) -> int:
        return sum(result.is_error for result in self.results)

    @property
    def skipped_steps(self) -> int:
        return self.planned_steps - self.completed_steps

    @property
    def is_successful(self) -> bool:
        return (
            self.completed_steps == self.planned_steps
            and self.failed_steps == 0
        )

    def to_dict(self) -> dict:
        return {
            "plan_explanation": self.plan_explanation,
            "planned_steps": self.planned_steps,
            "completed_steps": self.completed_steps,
            "successful_steps": self.successful_steps,
            "failed_steps": self.failed_steps,
            "skipped_steps": self.skipped_steps,
            "is_successful": self.is_successful,
            "results": [
                result.to_dict() for result in self.results
            ],
        }


class MultiStepToolWorkflow:
    """Executes a validated multi-step plan through an MCP executor."""

    async def execute(
        self,
        plan: MultiStepPlan,
        executor: MCPToolExecutor,
    ) -> tuple[ToolResult, ...]:

        if not isinstance(plan, MultiStepPlan):
            raise TypeError("Expected a MultiStepPlan.")

        if not callable(getattr(executor, "execute_tool", None)):
            raise TypeError("MCP executor must provide execute_tool.")

        results = []

        for step in plan.steps:
            try:
                execution_result = await executor.execute_tool(
                    step.tool_name,
                    step.arguments,
                )

                if not isinstance(
                    execution_result,
                    MCPToolExecutionResult,
                ):
                    raise TypeError(
                        "MCP executor returned an invalid execution result."
                    )

                if execution_result.is_error:
                    result = ToolResult(
                        tool_name=step.tool_name,
                        content="\n".join(execution_result.content)
                        or "MCP tool execution failed.",
                        is_error=True,
                    )
                else:
                    result = ToolResultProcessor.process(
                        tool_name=step.tool_name,
                        result="\n".join(execution_result.content),
                    )

            except Exception as exc:
                result = ToolResultProcessor.process(
                    tool_name=step.tool_name,
                    error=exc,
                )

            results.append(result)

            if result.is_error:
                break

        return tuple(results)

    async def execute_with_summary(
        self,
        plan: MultiStepPlan,
        executor: MCPToolExecutor,
    ) -> MultiStepWorkflowResult:
        """Execute a plan and return a structured execution summary."""

        results = await self.execute(plan, executor)

        return MultiStepWorkflowResult(
            plan_explanation=plan.explanation,
            planned_steps=len(plan.steps),
            results=results,
        )
