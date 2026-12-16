
import json
import pytest
from aura.agents.conversation_history import ConversationHistory

from aura.agents.agent import AIAgent, AgentConfig
from aura.agents.multi_step_reasoning import MultiStepReasoner
from aura.agents.multi_step_workflow import MultiStepToolWorkflow
from aura.mcp.execution import MCPToolExecutionResult
from aura.tools.tool_schema import ToolSchema


class MockLLMService:
    def generate_response(self, provider_name, model_name, prompt):
        return json.dumps({
            "explanation": "Get weather and create a report.",
            "steps": [
                {
                    "tool_name": "get_weather",
                    "arguments": {"city": "Hyderabad"},
                },
                {
                    "tool_name": "create_report",
                    "arguments": {"city": "Hyderabad"},
                },
            ],
        })


class MockMCPExecutor:
    def __init__(self):
        self.calls = []

    async def execute_tool(self, tool_name, arguments):
        self.calls.append((tool_name, arguments))

        return MCPToolExecutionResult(
            tool_name=tool_name,
            arguments=arguments,
            content=("Executed successfully",),
            is_error=False,
        )


@pytest.fixture
def tools():
    return [
        ToolSchema(
            name="get_weather",
            description="Get weather information",
            parameters={
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                },
                "required": ["city"],
            },
        ),
        ToolSchema(
            name="create_report",
            description="Create a weather report",
            parameters={
                "type": "object",
                "properties": {
                    "city": {"type": "string"},
                },
                "required": ["city"],
            },
        ),
    ]


@pytest.fixture
def executor():
    return MockMCPExecutor()


@pytest.fixture
def agent(executor):
    return AIAgent(
        config=AgentConfig(
            name="AURA",
            description="AI Unified Reasoning Assistant",
        ),
        tool_executor=executor,
        multi_step_reasoner=MultiStepReasoner(
            MockLLMService()
        ),
        multi_step_workflow=MultiStepToolWorkflow(),
    )


@pytest.mark.asyncio
async def test_agent_generates_and_executes_multi_step_plan(
    agent, executor, tools
):
    result = await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
    )

    assert len(result["plan"].steps) == 2
    assert result["workflow_result"].completed_steps == 2
    assert result["workflow_result"].is_successful is True
    assert len(executor.calls) == 2


@pytest.mark.asyncio
async def test_agent_preserves_execution_order(
    agent, executor, tools
):
    await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
    )

    assert [call[0] for call in executor.calls] == [
        "get_weather",
        "create_report",
    ]


@pytest.mark.asyncio
async def test_agent_requires_multi_step_reasoner(executor, tools):
    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        tool_executor=executor,
        multi_step_workflow=MultiStepToolWorkflow(),
    )

    with pytest.raises(RuntimeError):
        await agent.execute_multi_step_request(
            "ollama", "qwen2.5:1.5b", "Test", tools
        )


@pytest.mark.asyncio
async def test_agent_requires_multi_step_workflow(executor, tools):
    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        tool_executor=executor,
        multi_step_reasoner=MultiStepReasoner(MockLLMService()),
    )

    with pytest.raises(RuntimeError):
        await agent.execute_multi_step_request(
            "ollama", "qwen2.5:1.5b", "Test", tools
        )


@pytest.mark.asyncio
async def test_agent_requires_mcp_executor(tools):
    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        multi_step_reasoner=MultiStepReasoner(MockLLMService()),
        multi_step_workflow=MultiStepToolWorkflow(),
    )

    with pytest.raises(RuntimeError):
        await agent.execute_multi_step_request(
            "ollama", "qwen2.5:1.5b", "Test", tools
        )


@pytest.mark.asyncio
async def test_agent_rejects_invalid_tools(agent):
    with pytest.raises(TypeError):
        await agent.execute_multi_step_request(
            "ollama", "qwen2.5:1.5b", "Test", ["invalid"]
        )


def test_agent_status_reports_multi_step_configuration(agent):
    status = agent.get_status()

    assert status["multi_step_reasoner_configured"] is True
    assert status["multi_step_workflow_configured"] is True



@pytest.mark.asyncio
async def test_agent_returns_failure_summary_when_tool_execution_fails(
    agent, tools
):
    class FailingExecutor:
        async def execute_tool(self, tool_name, arguments):
            raise RuntimeError("MCP execution failed")

    agent.tool_executor = FailingExecutor()

    result = await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
    )

    summary = result["workflow_result"]

    assert summary.completed_steps == 1
    assert summary.failed_steps == 1
    assert summary.skipped_steps == 1
    assert summary.is_successful is False



class RecordingLLMService:
    def __init__(self):
        self.prompts = []

    def generate_response(self, provider_name, model_name, prompt):
        self.prompts.append(prompt)

        return json.dumps({
            "explanation": "Use previous context and execute the workflow.",
            "steps": [
                {
                    "tool_name": "get_weather",
                    "arguments": {"city": "Hyderabad"},
                },
                {
                    "tool_name": "create_report",
                    "arguments": {"city": "Hyderabad"},
                },
            ],
        })


@pytest.mark.asyncio
async def test_agent_uses_previous_conversation_history(
    executor, tools
):
    llm_service = RecordingLLMService()
    history = ConversationHistory()

    history.add_user_message("I need information about Hyderabad.")
    history.add_assistant_message("I can help with Hyderabad weather.")

    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        tool_executor=executor,
        multi_step_reasoner=MultiStepReasoner(llm_service),
        multi_step_workflow=MultiStepToolWorkflow(),
    )

    await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
        conversation_history=history,
    )

    prompt = llm_service.prompts[0]

    assert "I need information about Hyderabad." in prompt
    assert "I can help with Hyderabad weather." in prompt


@pytest.mark.asyncio
async def test_agent_records_user_tool_and_assistant_messages(
    agent, tools
):
    history = ConversationHistory()

    result = await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
        conversation_history=history,
    )

    messages = history.get_messages()

    assert messages[0].role == "user"
    assert messages[0].content == "Get weather and create a report"

    tool_messages = [
        message for message in messages
        if message.role == "tool"
    ]

    assert len(tool_messages) == 2

    for message in tool_messages:
        tool_data = json.loads(message.content)
        assert tool_data["is_error"] is False

    assistant_messages = [
        message for message in messages
        if message.role == "assistant"
    ]

    assert len(assistant_messages) == 1

    summary = json.loads(assistant_messages[0].content)

    assert summary["completed_steps"] == 2
    assert result["workflow_result"].is_successful is True


@pytest.mark.asyncio
async def test_agent_respects_conversation_history_limit(
    executor, tools
):
    llm_service = RecordingLLMService()
    history = ConversationHistory()

    history.add_user_message("Old message")
    history.add_assistant_message("Middle message")

    agent = AIAgent(
        config=AgentConfig("AURA", "AI assistant"),
        tool_executor=executor,
        multi_step_reasoner=MultiStepReasoner(llm_service),
        multi_step_workflow=MultiStepToolWorkflow(),
    )

    await agent.execute_multi_step_request(
        "ollama",
        "qwen2.5:1.5b",
        "Get weather and create a report",
        tools,
        conversation_history=history,
        history_limit=1,
    )

    prompt = llm_service.prompts[0]

    assert "Middle message" in prompt
    assert "Old message" not in prompt


@pytest.mark.asyncio
async def test_agent_rejects_invalid_conversation_history(
    agent, tools
):
    with pytest.raises(TypeError):
        await agent.execute_multi_step_request(
            "ollama",
            "qwen2.5:1.5b",
            "Get weather",
            tools,
            conversation_history="invalid",
        )


@pytest.mark.asyncio
async def test_agent_rejects_invalid_history_limit(
    agent, tools
):
    history = ConversationHistory()

    with pytest.raises(ValueError):
        await agent.execute_multi_step_request(
            "ollama",
            "qwen2.5:1.5b",
            "Get weather",
            tools,
            conversation_history=history,
            history_limit=-1,
        )


@pytest.mark.asyncio
async def test_agent_rejects_boolean_history_limit(
    agent, tools
):
    history = ConversationHistory()

    with pytest.raises(ValueError):
        await agent.execute_multi_step_request(
            "ollama",
            "qwen2.5:1.5b",
            "Get weather",
            tools,
            conversation_history=history,
            history_limit=True,
        )
