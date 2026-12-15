
import pytest

from aura.mcp.participants import (
    MCPParticipant,
    create_default_participants,
)


def test_create_default_participants_returns_three_participants():
    participants = create_default_participants()

    assert len(participants) == 3


def test_default_participants_have_correct_roles():
    participants = create_default_participants()

    assert tuple(p.role for p in participants) == (
        "host",
        "client",
        "server",
    )


def test_default_participants_have_names():
    participants = create_default_participants()

    assert participants[0].name == "AURA Application"
    assert participants[1].name == "AURA MCP Client"
    assert participants[2].name == "AURA MCP Server"


def test_invalid_role_is_rejected():
    with pytest.raises(ValueError, match="Unsupported MCP role"):
        MCPParticipant(
            role="invalid",
            name="Invalid Participant",
            responsibility="Testing invalid role",
        )


def test_empty_name_is_rejected():
    with pytest.raises(ValueError, match="Participant name cannot be empty"):
        MCPParticipant(
            role="host",
            name=" ",
            responsibility="Manages the application",
        )


def test_empty_responsibility_is_rejected():
    with pytest.raises(
        ValueError,
        match="Participant responsibility cannot be empty",
    ):
        MCPParticipant(
            role="client",
            name="AURA MCP Client",
            responsibility=" ",
        )


def test_participant_is_immutable():
    participant = create_default_participants()[0]

    with pytest.raises(AttributeError):
        participant.name = "Changed Name"
