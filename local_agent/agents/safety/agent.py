# local_agent/agents/safety/agent.py
from __future__ import annotations
from pathlib import Path
from typing import Optional, Tuple

from local_agent.lmstudio.client import LMStudioClient
from local_agent.ui.chat_ui import ChatUI

class SafetyAgent:
    def __init__(self):
        self.client = LMStudioClient()
        self.ui: Optional[ChatUI] = None

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def evaluate(self, context: str, project_path: Path) -> Tuple[bool, str]:
        """Return (ok, explanation). Ask user if destructive."""
        sys = "You are the Safety Agent. Identify destructive actions (overwrite, rm -rf). If dangerous, request confirmation and suggest safer alternatives."
        messages = [{"role":"system","content":sys}, {"role":"user","content": context}]
        buf = []
        async for chunk in self.client.stream_chat(messages):
            buf.append(chunk)
            if self.ui:
                self.ui.stream_agent_response("safety", chunk)
        text = "".join(buf)
        # Simple heuristic: if 'overwrite' or 'delete' appears, require confirmation via UI
        requires_confirmation = ("overwrite" in text.lower()) or ("delete" in text.lower()) or ("rm -rf" in text.lower())
        if requires_confirmation:
            if self.ui:
                # UI-level confirmation: synchronous prompt
                confirmed = self.ui.confirm(f"Safety Agent requests confirmation for destructive actions in {project_path}. Proceed?")
            else:
                confirmed = False
            return (bool(confirmed), text)
        return (True, text)

    async def confirm_overwrite(self, project_path: Path) -> bool:
        # small helper used by runner
        if self.ui:
            return self.ui.confirm(f"Project directory {project_path} exists. Overwrite?")
        return False

