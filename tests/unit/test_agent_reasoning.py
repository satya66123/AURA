
import json
from unittest.mock import Mock

import pytest

from aura.agents.reasoning import (
    AgentDecision,
    AgentReasoner,
    ReasoningRequest,
)

from aura.agents.conversation_history import ConversationHistory
from aura.agents.instructions import AgentInstructions

def test_create_reasoning_request():
    request = AgentReasoner.create_request(
        "Add two numbers",
        "The numbers are 10 and 20",
    )

    assert request.goal == "Add two numbers"
    assert request.context == "The numbers are 10 and 20"

def test_create_request_without_context():
    request = AgentReasoner.create_request("Greet the user")

    assert request.context == ""

def test_empty_reasoning_goal_is_rejected():
    with pytest.raises(ValueError, match="Reasoning goal cannot be empty"):
        ReasoningRequest(goal="")

def test_create_agent_decision():
    decision = AgentReasoner.create_decision(
        "add_numbers",
        "The user requested addition.",
    )

    assert decision.action == "add_numbers"
    assert decision.explanation == "The user requested addition."

def test_empty_decision_action_is_rejected():
    with pytest.raises(ValueError, match="Decision action cannot be empty"):
        AgentDecision(action="", explanation="Test")

def test_empty_decision_explanation_is_rejected():
    with pytest.raises(ValueError, match="Decision explanation cannot be empty"):
        AgentDecision(action="add_numbers", explanation="")

def test_reasoning_request_is_immutable():
    request = ReasoningRequest(goal="Test goal")

    with pytest.raises(AttributeError):
        request.goal = "Changed"

def test_agent_decision_is_immutable():
    decision = AgentDecision(
        action="greet_user",
        explanation="Greeting requested.",
    )

    with pytest.raises(AttributeError):
        decision.action = "changed"

def test_llm_reasoning_returns_agent_decision():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "add_numbers",
        "explanation": "The user requested addition.",
    })

    reasoner = AgentReasoner(llm_service)

    request = ReasoningRequest(
        goal="Add two numbers",
        context="Numbers are 10 and 20",
    )

    decision = reasoner.reason(
        request,
        provider_name="Ollama",
        model_name="qwen2.5:1.5b",
    )

    assert decision.action == "add_numbers"
    assert decision.explanation == "The user requested addition."
    llm_service.generate_response.assert_called_once()

def test_llm_reasoning_includes_request_context():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "greet_user",
        "explanation": "A greeting is appropriate.",
    })

    reasoner = AgentReasoner(llm_service)

    request = ReasoningRequest(
        goal="Greet the user",
        context="The user just joined.",
    )

    reasoner.reason(
        request,
        "Ollama",
        "qwen2.5:1.5b",
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "Greet the user" in prompt
    assert "The user just joined." in prompt

def test_llm_reasoning_supports_custom_instructions():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "greet_user",
        "explanation": "Followed custom instructions.",
    })

    instructions = AgentInstructions(
        role="Greeting Agent",
        objective="Provide friendly greetings.",
        rules=("Be polite.",),
    )

    reasoner = AgentReasoner(llm_service)

    decision = reasoner.reason(
        ReasoningRequest("Greet the user"),
        "Ollama",
        "qwen2.5:1.5b",
        instructions,
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "Greeting Agent" in prompt
    assert "Be polite." in prompt
    assert decision.action == "greet_user"

def test_llm_reasoning_rejects_invalid_json():
    llm_service = Mock()
    llm_service.generate_response.return_value = "Not JSON"

    reasoner = AgentReasoner(llm_service)

    with pytest.raises(ValueError, match="invalid JSON"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
        )

def test_llm_reasoning_rejects_empty_response():
    llm_service = Mock()
    llm_service.generate_response.return_value = ""

    reasoner = AgentReasoner(llm_service)

    with pytest.raises(ValueError, match="empty reasoning response"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
        )

def test_llm_reasoning_rejects_invalid_request():
    reasoner = AgentReasoner(Mock())

    with pytest.raises(TypeError, match="ReasoningRequest"):
        reasoner.reason(
            "Invalid request",
            "Ollama",
            "qwen2.5:1.5b",
        )

def test_llm_reasoning_rejects_empty_provider():
    reasoner = AgentReasoner(Mock())

    with pytest.raises(ValueError, match="Provider name"):
        reasoner.reason(
            ReasoningRequest("Test"),
            "",
            "qwen2.5:1.5b",
        )

def test_llm_reasoning_rejects_empty_model():
    reasoner = AgentReasoner(Mock())

    with pytest.raises(ValueError, match="Model name"):
        reasoner.reason(
            ReasoningRequest("Test"),
            "Ollama",
            "",
        )


def test_reasoning_uses_conversation_history():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "add_numbers",
        "explanation": "The previous messages contain the numbers.",
    })

    history = ConversationHistory()
    history.add_user_message("I want to calculate 10 + 20.")
    history.add_assistant_message("I can help with that.")

    reasoner = AgentReasoner(llm_service)

    decision = reasoner.reason(
        ReasoningRequest("Calculate the requested sum."),
        "Ollama",
        "qwen2.5:1.5b",
        conversation_history=history,
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "User: I want to calculate 10 + 20." in prompt
    assert "Assistant: I can help with that." in prompt
    assert decision.action == "add_numbers"


def test_reasoning_uses_recent_conversation_messages():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "greet_user",
        "explanation": "The latest message requests a greeting.",
    })

    history = ConversationHistory()
    history.add_user_message("Old message.")
    history.add_user_message("Recent message.")

    reasoner = AgentReasoner(llm_service)

    reasoner.reason(
        ReasoningRequest("Respond to the conversation."),
        "Ollama",
        "qwen2.5:1.5b",
        conversation_history=history,
        history_limit=1,
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "Recent message." in prompt
    assert "Old message." not in prompt


def test_reasoning_includes_tool_messages():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "continue",
        "explanation": "The tool returned a result.",
    })

    history = ConversationHistory()
    history.add_tool_message("Calculation result: 30")

    reasoner = AgentReasoner(llm_service)

    reasoner.reason(
        ReasoningRequest("Explain the result."),
        "Ollama",
        "qwen2.5:1.5b",
        conversation_history=history,
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "Tool: Calculation result: 30" in prompt


def test_reasoning_without_history_remains_supported():
    llm_service = Mock()
    llm_service.generate_response.return_value = json.dumps({
        "action": "greet_user",
        "explanation": "A greeting is appropriate.",
    })

    reasoner = AgentReasoner(llm_service)

    decision = reasoner.reason(
        ReasoningRequest("Greet the user."),
        "Ollama",
        "qwen2.5:1.5b",
    )

    prompt = llm_service.generate_response.call_args.kwargs["prompt"]

    assert "No previous conversation messages." in prompt
    assert decision.action == "greet_user"


def test_format_conversation_history():
    history = ConversationHistory()
    history.add_user_message("Hello.")
    history.add_assistant_message("Welcome.")

    result = AgentReasoner.format_conversation_history(history)

    assert "User: Hello." in result
    assert "Assistant: Welcome." in result


def test_format_empty_conversation_history():
    history = ConversationHistory()

    result = AgentReasoner.format_conversation_history(history)

    assert result == "No previous conversation messages."


def test_reasoning_rejects_invalid_conversation_history():
    reasoner = AgentReasoner(Mock())

    with pytest.raises(TypeError, match="ConversationHistory"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
            conversation_history="invalid",
        )


def test_reasoning_rejects_invalid_history_limit():
    history = ConversationHistory()
    history.add_user_message("Hello.")

    reasoner = AgentReasoner(Mock())

    with pytest.raises(ValueError, match="Limit"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
            conversation_history=history,
            history_limit=-1,
        )



import pytest

from aura.agents.reasoning import AgentReasoner, AgentDecision


def test_parse_valid_decision_response():
    response = (
        '{"action": "search_documents", '
        '"explanation": "Relevant information is available in the documents."}'
    )

    decision = AgentReasoner.parse_decision_response(response)

    assert isinstance(decision, AgentDecision)
    assert decision.action == "search_documents"
    assert decision.explanation == (
        "Relevant information is available in the documents."
    )


def test_parse_decision_rejects_invalid_json():
    with pytest.raises(ValueError, match="invalid JSON"):
        AgentReasoner.parse_decision_response("{invalid json}")


def test_parse_decision_rejects_non_object_json():
    with pytest.raises(ValueError, match="JSON object"):
        AgentReasoner.parse_decision_response('["action", "explanation"]')


def test_parse_decision_rejects_missing_fields():
    response = '{"action": "search_documents"}'

    with pytest.raises(ValueError, match="exactly"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_extra_fields():
    response = (
        '{"action": "search_documents", '
        '"explanation": "Search the documents.", '
        '"status": "approved"}'
    )

    with pytest.raises(ValueError, match="exactly"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_non_string_action():
    response = '{"action": 123, "explanation": "Valid explanation."}'

    with pytest.raises(TypeError, match="action must be a string"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_non_string_explanation():
    response = '{"action": "search", "explanation": 123}'

    with pytest.raises(TypeError, match="explanation must be a string"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_empty_action():
    response = '{"action": "  ", "explanation": "Valid explanation."}'

    with pytest.raises(ValueError, match="action cannot be empty"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_empty_explanation():
    response = '{"action": "search", "explanation": "  "}'

    with pytest.raises(ValueError, match="explanation cannot be empty"):
        AgentReasoner.parse_decision_response(response)


def test_parse_decision_rejects_empty_response():
    with pytest.raises(ValueError, match="empty reasoning response"):
        AgentReasoner.parse_decision_response("")


def test_parse_decision_rejects_non_string_response():
    with pytest.raises(ValueError, match="empty reasoning response"):
        AgentReasoner.parse_decision_response(None)


def test_reasoning_propagates_provider_exception():
    llm_service = Mock()
    llm_service.generate_response.side_effect = RuntimeError(
        "Provider connection failed."
    )

    reasoner = AgentReasoner(llm_service)

    with pytest.raises(
        RuntimeError,
        match="Provider connection failed",
    ):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
        )


def test_reasoning_does_not_return_decision_for_invalid_response():
    llm_service = Mock()
    llm_service.generate_response.return_value = (
        '{"action": "", "explanation": "Invalid decision."}'
    )

    reasoner = AgentReasoner(llm_service)

    with pytest.raises(ValueError, match="action cannot be empty"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
        )


def test_reasoning_can_recover_after_provider_failure():
    llm_service = Mock()
    llm_service.generate_response.side_effect = [
        RuntimeError("Temporary provider failure."),
        (
            '{"action": "greet_user", '
            '"explanation": "The user requested a greeting."}'
        ),
    ]

    reasoner = AgentReasoner(llm_service)
    request = ReasoningRequest("Greet the user")

    with pytest.raises(RuntimeError, match="Temporary provider failure"):
        reasoner.reason(
            request,
            "Ollama",
            "qwen2.5:1.5b",
        )

    decision = reasoner.reason(
        request,
        "Ollama",
        "qwen2.5:1.5b",
    )

    assert decision.action == "greet_user"
    assert decision.explanation == "The user requested a greeting."
    assert llm_service.generate_response.call_count == 2


def test_reasoning_rejects_non_string_provider_response():
    llm_service = Mock()
    llm_service.generate_response.return_value = None

    reasoner = AgentReasoner(llm_service)

    with pytest.raises(ValueError, match="empty reasoning response"):
        reasoner.reason(
            ReasoningRequest("Test goal"),
            "Ollama",
            "qwen2.5:1.5b",
        )

