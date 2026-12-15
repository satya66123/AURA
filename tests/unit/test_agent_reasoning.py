
import pytest

from aura.agents.reasoning import (
    AgentDecision,
    AgentReasoner,
    ReasoningRequest,
)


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
