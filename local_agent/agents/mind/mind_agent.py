# local_agent/agents/mind/mind_agent.py
from __future__ import annotations
from typing import AsyncGenerator
from local_agent.lmstudio.client import LMStudioClient


class MindAgent:
    """
    Mind Agent: high-level planning and decomposition.
    Uses LMStudioClient.stream_chat(...) to stream tokens.
    """

    def __init__(self) -> None:
        self.client = LMStudioClient()
        self._buffer: list[str] = []

    async def stream(self, user_input: str) -> AsyncGenerator[str, None]:
        """Stream planning tokens from LM Studio."""
        # reset buffer for new run
        self._buffer = []
        messages = [
            {
                "role": "system",
                "content": "You are the Mind Agent. Focus on strategy, decomposition, and producing a numbered plan and risks.",
            },
            {"role": "user", "content": user_input},
        ]
        async for token in self.client.stream_chat(messages):
            # token may be small; buffer and yield
            self._buffer.append(token)
            yield token

    async def finalize(self) -> str:
        """Return the collected final text (non-streaming collapse)."""
        return "".join(self._buffer)

