# local_agent/agents/smart/smart_agent.py
from __future__ import annotations
from typing import AsyncGenerator
from local_agent.lmstudio.client import LMStudioClient


class SmartAgent:
    """
    Smart Agent: code generation, technical implementation and validation steps.
    """

    def __init__(self) -> None:
        self.client = LMStudioClient()
        self._buffer: list[str] = []

    async def stream(self, user_input: str) -> AsyncGenerator[str, None]:
        self._buffer = []
        messages = [
            {
                "role": "system",
                "content": "You are the Smart Agent. Produce high-quality, well-documented code and explain validation steps briefly before code blocks.",
            },
            {"role": "user", "content": user_input},
        ]
        async for token in self.client.stream_chat(messages):
            self._buffer.append(token)
            yield token

    async def finalize(self) -> str:
        return "".join(self._buffer)

