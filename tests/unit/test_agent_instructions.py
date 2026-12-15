
import pytest

from aura.agents.instructions import (
    AgentInstructions,
    SystemPromptBuilder,
)


def test_create_agent_instructions():
    instructions = AgentInstructions(
        role="AURA Assistant",
        objective="Help users complete tasks.",
    )

    assert instructions.role == "AURA Assistant"
    assert instructions.objective == "Help users complete tasks."


def test_build_system_prompt():
    instructions = AgentInstructions(
        role="AURA Assistant",
        objective="Help users complete tasks.",
    )

    prompt = SystemPromptBuilder.build(instructions)

    assert "Role: AURA Assistant" in prompt
    assert "Objective: Help users complete tasks." in prompt


def test_build_prompt_with_rules():
    instructions = AgentInstructions(
        role="AURA Assistant",
        objective="Help users.",
        rules=("Be accurate.", "Be concise."),
    )

    prompt = SystemPromptBuilder.build(instructions)

    assert "Rules:" in prompt
    assert "- Be accurate." in prompt
    assert "- Be concise." in prompt


def test_build_prompt_without_rules():
    instructions = AgentInstructions(
        role="AURA Assistant",
        objective="Help users.",
    )

    prompt = SystemPromptBuilder.build(instructions)

    assert "Rules:" not in prompt


def test_empty_role_is_rejected():
    with pytest.raises(ValueError, match="Agent role cannot be empty"):
        AgentInstructions(role="", objective="Help users.")


def test_empty_objective_is_rejected():
    with pytest.raises(ValueError, match="Agent objective cannot be empty"):
        AgentInstructions(role="AURA", objective="")


def test_instructions_are_immutable():
    instructions = AgentInstructions(
        role="AURA",
        objective="Help users.",
    )

    with pytest.raises(AttributeError):
        instructions.role = "Changed"


def test_prompt_preserves_rule_order():
    instructions = AgentInstructions(
        role="AURA",
        objective="Help users.",
        rules=("First rule", "Second rule", "Third rule"),
    )

    prompt = SystemPromptBuilder.build(instructions)

    assert prompt.index("First rule") < prompt.index("Second rule")
    assert prompt.index("Second rule") < prompt.index("Third rule")
