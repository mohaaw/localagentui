# local_agent/agents/research/research_agent.py
from __future__ import annotations
from typing import AsyncGenerator
from local_agent.lmstudio.client import LMStudioClient


class ResearchAgent:
    """
    Research Agent: searches local knowledge and synthesizes findings.
    """

    def __init__(self) -> None:
        self.client = LMStudioClient()
        self._buffer: list[str] = []

    async def stream(self, user_input: str) -> AsyncGenerator[str, None]:
        self._buffer = []
        messages = [
            {
                "role": "system",
                "content": "You are the Research Agent. Use local knowledge, cite uncertainties, and synthesize succinctly.",
            },
            {"role": "user", "content": user_input},
        ]
        async for token in self.client.stream_chat(messages):
            self._buffer.append(token)
            yield token

    async def finalize(self) -> str:
        return "".join(self._buffer)

