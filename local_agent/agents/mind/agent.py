# local_agent/agents/mind/agent.py
from __future__ import annotations
import asyncio
from pathlib import Path
from typing import Optional

from local_agent.lmstudio.client import LMStudioClient
from local_agent.ui.chat_ui import ChatUI
from local_agent.core.logger import get_logger

logger = get_logger(__name__)

class MindAgent:
    def __init__(self, model: str | None = None):
        self.client = LMStudioClient()
        self.ui: Optional[ChatUI] = None
        self._buffer = []

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def plan(self, prompt: str, project_path: Path) -> str:
        """Ask LM Studio to create a detailed plan of steps and file layout."""
        sys = (
            "You are the Mind Agent. Decompose the user's request into a numbered plan of tasks, "
            "and propose a file tree and filenames. Be explicit about file contents needed and tests."
        )
        messages = [{"role":"system","content":sys}, {"role":"user","content": prompt}]
        self._buffer = []
        async for chunk in self.client.stream_chat(messages):
            self._buffer.append(chunk)
            if self.ui:
                self.ui.stream_agent_response("mind", chunk)
        return "".join(self._buffer)

