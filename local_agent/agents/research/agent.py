# local_agent/agents/research/agent.py
from __future__ import annotations
import asyncio
from pathlib import Path
from typing import Optional

from local_agent.lmstudio.client import LMStudioClient
from local_agent.ui.chat_ui import ChatUI

class ResearchAgent:
    def __init__(self):
        self.client = LMStudioClient()
        self.ui: Optional[ChatUI] = None
        self._buffer = []

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def gather(self, plan_text: str, project_path: Path) -> str:
        sys = "You are the Research Agent. Provide concrete snippets, dependency suggestions, and links to canonical templates where appropriate (local offline knowledge only)."
        messages = [{"role":"system","content":sys}, {"role":"user","content": plan_text}]
        self._buffer = []
        async for chunk in self.client.stream_chat(messages):
            self._buffer.append(chunk)
            if self.ui:
                self.ui.stream_agent_response("research", chunk)
        return "".join(self._buffer)

