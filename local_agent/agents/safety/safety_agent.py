# local_agent/agents/safety/safety_agent.py
from __future__ import annotations
from typing import AsyncGenerator
from local_agent.lmstudio.client import LMStudioClient


class SafetyAgent:
    """
    Safety Agent: risk assessment and confirmation prompts.
    """

    def __init__(self) -> None:
        self.client = LMStudioClient()
        self._buffer: list[str] = []

    async def stream(self, user_input: str) -> AsyncGenerator[str, None]:
        self._buffer = []
        messages = [
            {
                "role": "system",
                "content": "You are the Safety Agent. Identify risks, flag destructive actions, and produce concise mitigations and required confirmations.",
            },
            {"role": "user", "content": user_input},
        ]
        async for token in self.client.stream_chat(messages):
            self._buffer.append(token)
            yield token

    async def finalize(self) -> str:
        return "".join(self._buffer)

