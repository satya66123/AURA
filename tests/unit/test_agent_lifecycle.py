
import pytest

from aura.agents.lifecycle import (
    AgentExecutionLifecycle,
    AgentExecutionState,
)


def test_initial_state_is_idle():
    lifecycle = AgentExecutionLifecycle()

    assert lifecycle.state == AgentExecutionState.IDLE
    assert lifecycle.history == ()


def test_start_execution():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()

    assert lifecycle.state == AgentExecutionState.RUNNING


def test_complete_execution():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()
    lifecycle.complete()

    assert lifecycle.state == AgentExecutionState.COMPLETED


def test_fail_execution():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()
    lifecycle.fail("LLM request failed.")

    assert lifecycle.state == AgentExecutionState.FAILED
    assert lifecycle.history[-1].message == "LLM request failed."


def test_cannot_start_twice():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()

    with pytest.raises(RuntimeError, match="already running"):
        lifecycle.start()


def test_cannot_complete_before_start():
    lifecycle = AgentExecutionLifecycle()

    with pytest.raises(RuntimeError, match="not running"):
        lifecycle.complete()


def test_cannot_fail_before_start():
    lifecycle = AgentExecutionLifecycle()

    with pytest.raises(RuntimeError, match="not running"):
        lifecycle.fail("Failure")


def test_empty_failure_message_is_rejected():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()

    with pytest.raises(ValueError, match="Failure message cannot be empty"):
        lifecycle.fail("")


def test_cannot_restart_completed_execution():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()
    lifecycle.complete()

    with pytest.raises(RuntimeError, match="already finished"):
        lifecycle.start()


def test_cannot_restart_failed_execution():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()
    lifecycle.fail("Failure")

    with pytest.raises(RuntimeError, match="already finished"):
        lifecycle.start()


def test_lifecycle_records_event_history():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()
    lifecycle.complete()

    assert len(lifecycle.history) == 2
    assert lifecycle.history[0].state == AgentExecutionState.RUNNING
    assert lifecycle.history[1].state == AgentExecutionState.COMPLETED


def test_history_is_immutable():
    lifecycle = AgentExecutionLifecycle()
    lifecycle.start()

    assert isinstance(lifecycle.history, tuple)
