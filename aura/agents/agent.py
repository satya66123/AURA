import json
from dataclasses import dataclass

from aura.mcp.client import MCPClient
from aura.tools.tool_selection import ToolSelectionResult
from aura.knowledge.context_builder import BuiltContext, ContextBuilder
from aura.knowledge.query_processor import QueryProcessor
from aura.knowledge.retrieval_ranker import RetrievalRanker
from aura.agents.reasoning import AgentReasoner, AgentDecision, ReasoningRequest
from aura.agents.conversation_history import ConversationHistory
from aura.agents.sequential_workflow import SequentialToolWorkflow
from aura.agents.conditional_workflow import (
    ConditionalToolWorkflow,
    ToolCondition,
)
from aura.tools.tool_result import ToolResult
from aura.agents.multi_step_reasoning import (
    MultiStepReasoner,
)
from aura.agents.multi_step_workflow import (
    MultiStepToolWorkflow,
)
from aura.tools.tool_schema import ToolSchema


@dataclass(frozen=True)
class AgentConfig:
    """Basic configuration for an AI agent."""

    name: str
    description: str

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("Agent name cannot be empty.")

        if not self.description or not self.description.strip():
            raise ValueError("Agent description cannot be empty.")


class AIAgent:
    """AI agent foundation with MCP, RAG, and reasoning support."""

    def __init__(
        self,
        config: AgentConfig,
        mcp_client: MCPClient | None = None,
        tool_selector=None,
        tool_workflow=None,
        tool_executor=None,
        query_processor: QueryProcessor | None = None,
        retrieval_ranker: RetrievalRanker | None = None,
        context_builder: ContextBuilder | None = None,
        reasoner: AgentReasoner | None = None,
        sequential_workflow: SequentialToolWorkflow | None = None,
        conditional_workflow: ConditionalToolWorkflow | None = None,
        multi_step_reasoner: MultiStepReasoner | None = None,
        multi_step_workflow: MultiStepToolWorkflow | None = None,
    ):
        self.config = config
        self.mcp_client = mcp_client
        self.sequential_workflow = sequential_workflow
        self.conditional_workflow = conditional_workflow
        self.tool_selector = tool_selector
        self.tool_workflow = tool_workflow
        self.tool_executor = tool_executor
        self.multi_step_reasoner = multi_step_reasoner
        self.multi_step_workflow = multi_step_workflow

        self.query_processor = query_processor
        self.retrieval_ranker = retrieval_ranker
        self.context_builder = context_builder

        self.reasoner = reasoner

    @property
    def name(self) -> str:
        return self.config.name

    @property
    def description(self) -> str:
        return self.config.description

    def connect_mcp_client(self, mcp_client: MCPClient):
        if not isinstance(mcp_client, MCPClient):
            raise TypeError("Expected an MCPClient instance.")

        if not mcp_client.is_initialized():
            raise RuntimeError("MCP client must be initialized first.")

        self.mcp_client = mcp_client
        return self.mcp_client


    async def execute_multi_step_request(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        available_tools: list[ToolSchema],
        conversation_history: ConversationHistory | None = None,
        history_limit: int = 10,
    ) -> dict:
        """Generate and execute a conversation-aware multi-step MCP workflow."""

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        if not all(
            isinstance(tool, ToolSchema) for tool in available_tools
        ):
            raise TypeError("Every available tool must be a ToolSchema.")

        if conversation_history is not None:
            if not isinstance(conversation_history, ConversationHistory):
                raise TypeError("Expected a ConversationHistory instance.")

            if (
                not isinstance(history_limit, int)
                or isinstance(history_limit, bool)
                or history_limit < 0
            ):
                raise ValueError(
                    "History limit must be a non-negative integer."
                )

        if self.multi_step_reasoner is None:
            raise RuntimeError("No multi-step reasoner is configured.")

        if self.multi_step_workflow is None:
            raise RuntimeError("No multi-step workflow is configured.")

        if self.tool_executor is None:
            raise RuntimeError("No MCP tool executor is configured.")

        # Generate the plan using previous conversation history.
        plan = self.multi_step_reasoner.create_plan(
            provider_name=provider_name,
            model_name=model_name,
            user_request=user_request,
            available_tools=available_tools,
            conversation_history=conversation_history,
            history_limit=history_limit,
        )

        # Record the current request after planning.
        if conversation_history is not None:
            conversation_history.add_user_message(user_request)

        # Step 3: Execute the plan and collect structured results.
        workflow_result = (
            await self.multi_step_workflow.execute_with_summary(
                plan=plan,
                executor=self.tool_executor,
            )
        )

        # Step 4: Record individual tool execution results.
        if conversation_history is not None:
            for result in workflow_result.results:
                conversation_history.add_tool_message(
                    json.dumps(result.to_dict(), ensure_ascii=False)
                )

            # Step 5: Record AURA's final workflow summary.
            conversation_history.add_assistant_message(
                json.dumps(
                    workflow_result.to_dict(),
                    ensure_ascii=False,
                )
            )

        # Step 6: Return the plan and execution summary.
        return {
            "plan": plan,
            "workflow_result": workflow_result,
        }



    def has_mcp_client(self) -> bool:
        return (
            self.mcp_client is not None
            and self.mcp_client.is_initialized()
        )

    def get_mcp_client(self) -> MCPClient:
        if self.mcp_client is None:
            raise RuntimeError("No MCP client is attached to this agent.")

        if not self.mcp_client.is_initialized():
            raise RuntimeError("MCP client is not initialized.")

        return self.mcp_client

    def retrieve_knowledge(
        self,
        query: str,
        top_k: int = 5,
        min_similarity: float | None = None,
    ) -> BuiltContext:
        """Retrieve, rank, and build knowledge context for a query."""

        if self.query_processor is None:
            raise RuntimeError("No RAG query processor is configured.")

        if self.retrieval_ranker is None:
            raise RuntimeError("No RAG retrieval ranker is configured.")

        if self.context_builder is None:
            raise RuntimeError("No RAG context builder is configured.")

        processed_query = self.query_processor.process(
            query,
            top_k=top_k,
        )

        ranked_results = self.retrieval_ranker.rank(
            processed_query.results,
            top_k=top_k,
            min_similarity=min_similarity,
        )

        return self.context_builder.build(ranked_results)

    def reason_with_knowledge(
        self,
        user_request: str,
        provider_name: str,
        model_name: str,
        top_k: int = 5,
        min_similarity: float | None = None,
        conversation_history: ConversationHistory | None = None,
        history_limit: int = 10,
    ) -> AgentDecision:
        """Retrieve relevant knowledge and inject it into LLM reasoning."""

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if self.reasoner is None:
            raise RuntimeError("No AI reasoning component is configured.")

        # Step 1: Retrieve relevant knowledge.
        built_context = self.retrieve_knowledge(
            query=user_request,
            top_k=top_k,
            min_similarity=min_similarity,
        )

        # Step 2: Create a reasoning request with retrieved context.
        reasoning_request = ReasoningRequest(
            goal=user_request,
            context=built_context.context,
        )

        # Step 3: Pass the request and context to the LLM reasoner.
        return self.reasoner.reason(
            request=reasoning_request,
            provider_name=provider_name,
            model_name=model_name,
            conversation_history=conversation_history,
            history_limit=history_limit,
        )

    async def execute_request(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        available_tools: list,
    ) -> dict:
        """Select, execute, and process MCP tools for a user request."""

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        if self.tool_selector is None:
            raise RuntimeError("No LLM tool selector is configured.")

        if self.tool_workflow is None:
            raise RuntimeError("No MCP tool workflow is configured.")

        if self.tool_executor is None:
            raise RuntimeError("No MCP tool executor is configured.")

        selection = self.tool_selector.select_tool(
            provider_name,
            model_name,
            user_request,
            available_tools,
        )

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError(
                "Tool selector returned an invalid selection result."
            )

        if not selection.has_tool_calls:
            return {
                "tool_results": (),
                "final_response": selection.content or "",
            }

        results = await self.tool_workflow.execute_mcp_tools(
            selection,
            self.tool_executor,
        )

        final_response = self.tool_workflow.get_final_response(
            provider_name,
            model_name,
            user_request,
            results,
        )

        return {
            "tool_results": results,
            "final_response": final_response,
        }


    def execute_sequential_request(
        self,
        provider_name: str,
        model_name: str,
        user_request: str,
        available_tools: list,
    ) -> dict:
        """Select and execute multiple tools sequentially."""

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not isinstance(available_tools, list):
            raise TypeError("Available tools must be a list.")

        if self.tool_selector is None:
            raise RuntimeError("No LLM tool selector is configured.")

        if self.sequential_workflow is None:
            raise RuntimeError(
                "No sequential tool workflow is configured."
            )

        selection = self.tool_selector.select_tool(
            provider_name,
            model_name,
            user_request,
            available_tools,
        )

        if not isinstance(selection, ToolSelectionResult):
            raise TypeError(
                "Tool selector returned an invalid selection result."
            )

        if not selection.has_tool_calls:
            return {
                "tool_results": (),
                "final_response": selection.content or "",
            }

        results = self.sequential_workflow.execute(selection)

        return {
            "tool_results": results,
            "final_response": selection.content or "",
        }

    def execute_conditional_request(
        self,
        tool_name: str,
        arguments: dict,
        condition: ToolCondition,
        previous_result: ToolResult,
    ) -> ToolResult | None:
        """Execute a tool when the previous result satisfies a condition."""

        if not tool_name or not tool_name.strip():
            raise ValueError("Tool name cannot be empty.")

        if not isinstance(arguments, dict):
            raise TypeError("Tool arguments must be a dictionary.")

        if not isinstance(condition, ToolCondition):
            raise TypeError("Expected a ToolCondition.")

        if not isinstance(previous_result, ToolResult):
            raise TypeError("Expected a ToolResult.")

        if self.conditional_workflow is None:
            raise RuntimeError(
                "No conditional tool workflow is configured."
            )

        return self.conditional_workflow.execute(
            tool_name=tool_name,
            arguments=arguments,
            condition=condition,
            previous_result=previous_result,
        )


    def get_status(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "status": "initialized",
            "mcp_connected": self.has_mcp_client(),
            "rag_configured": (
                self.query_processor is not None
                and self.retrieval_ranker is not None
                and self.context_builder is not None
            ),
            "reasoning_configured": self.reasoner is not None,
            "sequential_workflow_configured": (
                    self.sequential_workflow is not None
            ),
            "conditional_workflow_configured": (
                    self.conditional_workflow is not None
            ),
            "multi_step_reasoner_configured": (
                    self.multi_step_reasoner is not None
            ),
            "multi_step_workflow_configured": (
                    self.multi_step_workflow is not None
            ),
        }


    def generate_context_aware_response(
        self,
        user_request: str,
        provider_name: str,
        model_name: str,
        top_k: int = 5,
        min_similarity: float | None = None,
        conversation_history: ConversationHistory | None = None,
        history_limit: int = 10,
    ) -> dict:
        """Generate an answer using retrieved knowledge and preserve sources."""

        if not user_request or not user_request.strip():
            raise ValueError("User request cannot be empty.")

        if not provider_name or not provider_name.strip():
            raise ValueError("Provider name cannot be empty.")

        if not model_name or not model_name.strip():
            raise ValueError("Model name cannot be empty.")

        if self.reasoner is None:
            raise RuntimeError("No AI reasoning component is configured.")

        # Retrieve relevant knowledge.
        built_context = self.retrieve_knowledge(
            query=user_request,
            top_k=top_k,
            min_similarity=min_similarity,
        )

        # Inject retrieved context into the reasoning request.
        reasoning_request = ReasoningRequest(
            goal=user_request,
            context=built_context.context,
        )

        # Generate the context-aware response.
        decision = self.reasoner.reason(
            request=reasoning_request,
            provider_name=provider_name,
            model_name=model_name,
            conversation_history=conversation_history,
            history_limit=history_limit,
        )

        # Return the answer together with its retrieved sources.
        return {
            "decision": decision,
            "sources": built_context.sources,
            "chunk_count": built_context.chunk_count,
        }

