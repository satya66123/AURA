
from typing import Any, Callable

from aura.providers.llm_service import LLMService
from aura.tools.tool_result import ToolResult, ToolResultProcessor
from aura.tools.tool_selection import ToolSelectionResult
from aura.mcp.execution import (
    MCPToolExecutionResult,
    MCPToolExecutor,
)

class MCPToolWorkflow:
    """Executes selected tools and returns their results to an LLM."""

    def __init__(
        self,
        tool_runner: Callable[[str, dict[str, Any]], Any],
        llm_service: LLMService | None = None,
    ):
        if not callable(tool_runner):
            raise TypeError("Tool runner must be callable.")

        self.tool_runner = tool_runner
        self.llm_service = llm_service or LLMService()

    def execute_tools(
        self,
        selection: ToolSelectionResult,
    ) -> tuple[ToolResult, ...]:

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError("Expected a ToolSelectionResult.")

        results = []

        for tool_call in selection.tool_calls:
            try:
                raw_result = self.tool_runner(
                    tool_call.name,
                    tool_call.arguments,
                )

                result = ToolResultProcessor.process(
                    tool_name=tool_call.name,
                    result=raw_result,
                )

            except Exception as exc:
                result = ToolResultProcessor.process(
                    tool_name=tool_call.name,
                    error=exc,
                )

            results.append(result)

        return tuple(results)


    @staticmethod
    async def execute_mcp_tools(
            selection: ToolSelectionResult,
        executor: MCPToolExecutor,
    ) -> tuple[ToolResult, ...]:
        """Execute selected tools through the asynchronous MCP executor."""

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError("Expected a ToolSelectionResult.")

        if not callable(getattr(executor, "execute_tool", None)):
            raise TypeError("MCP executor must provide execute_tool.")

        results = []

        for tool_call in selection.tool_calls:
            try:
                execution_result = await executor.execute_tool(
                    tool_call.name,
                    tool_call.arguments,
                )

                if not isinstance(
                    execution_result,
                    MCPToolExecutionResult,
                ):
                    raise TypeError(
                        "MCP executor returned an invalid execution result."
                    )

                content = "\n".join(execution_result.content)

                if execution_result.is_error:
                    result = ToolResult(
                        tool_name=tool_call.name,
                        content=content or "MCP tool execution failed.",
                        is_error=True,
                    )
                else:
                    result = ToolResultProcessor.process(
                        tool_name=tool_call.name,
                        result=content,
                    )

            except Exception as exc:
                result = ToolResultProcessor.process(
                    tool_name=tool_call.name,
                    error=exc,
                )

            results.append(result)

        return tuple(results)


    @staticmethod
    def build_followup_prompt(
        user_request: str,
        results: tuple[ToolResult, ...],
    ) -> str:

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(results, tuple):
            raise TypeError("Results must be a tuple.")

        formatted_results = []

        for result in results:
            if not isinstance(result, ToolResult):
                raise TypeError("Every result must be a ToolResult.")

            formatted_results.append({
                "tool_name": result.tool_name,
                "content": result.content,
                "is_error": result.is_error,
            })

        return f"""
You are AURA, an AI assistant.

Original user request:
{user_request}

Tool execution results:
{formatted_results}

Instructions:
1. Review the tool execution results.
2. Explain successful results clearly.
3. If a tool failed, explain the error honestly.
4. Do not invent information that is not present in the results.
5. Provide a helpful final response to the user.
"""

    def get_final_response(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        results: tuple[ToolResult, ...],
    ) -> str:

        prompt = self.build_followup_prompt(
            user_request,
            results,
        )

        return self.llm_service.generate_response(
            provider_name,
            model_name,
            prompt,
        )

    def run(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        selection: ToolSelectionResult,
    ) -> dict[str, Any]:

        results = self.execute_tools(selection)

        final_response = self.get_final_response(
            provider_name,
            model_name,
            user_request,
            results,
        )

        return {
            "tool_results": results,
            "final_response": final_response,
        }
