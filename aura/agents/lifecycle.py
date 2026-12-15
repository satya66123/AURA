
from dataclasses import dataclass
from enum import Enum


class AgentExecutionState(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True)
class AgentLifecycleEvent:
    state: AgentExecutionState
    message: str


class AgentExecutionLifecycle:
    """Tracks the execution state and event history of an AI agent."""

    def __init__(self):
        self._state = AgentExecutionState.IDLE
        self._history = []

    @property
    def state(self) -> AgentExecutionState:
        return self._state

    @property
    def history(self) -> tuple[AgentLifecycleEvent, ...]:
        return tuple(self._history)

    def start(self):
        if self._state == AgentExecutionState.RUNNING:
            raise RuntimeError("Agent is already running.")

        if self._state in (
            AgentExecutionState.COMPLETED,
            AgentExecutionState.FAILED,
        ):
            raise RuntimeError("Agent execution has already finished.")

        self._state = AgentExecutionState.RUNNING
        self._history.append(
            AgentLifecycleEvent(self._state, "Agent execution started.")
        )

    def complete(self):
        self._ensure_running()
        self._state = AgentExecutionState.COMPLETED
        self._history.append(
            AgentLifecycleEvent(self._state, "Agent execution completed.")
        )

    def fail(self, message: str):
        self._ensure_running()

        if not message or not message.strip():
            raise ValueError("Failure message cannot be empty.")

        self._state = AgentExecutionState.FAILED
        self._history.append(AgentLifecycleEvent(self._state, message))

    def _ensure_running(self):
        if self._state != AgentExecutionState.RUNNING:
            raise RuntimeError("Agent is not running.")
