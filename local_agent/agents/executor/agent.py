# local_agent/agents/executor/agent.py
from __future__ import annotations
import asyncio
import subprocess
from pathlib import Path
from typing import Optional, Dict, Any

from local_agent.ui.chat_ui import ChatUI
from local_agent.core.logger import get_logger

logger = get_logger(__name__)

class ExecutorAgent:
    def __init__(self):
        self.ui: Optional[ChatUI] = None

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def execute(self, project_path: Path) -> Dict[str,Any]:
        """
        Run safe setup commands:
        - git init
        - create virtualenv instructions (not auto executed unless allowed)
        - run pytest (if small)
        Returns an execution report.
        """
        report = {}
        # git init
        try:
            p = subprocess.run(["git","init"], cwd=str(project_path), capture_output=True, text=True, check=False)
            report["git_init"] = p.stdout + p.stderr
            if self.ui:
                self.ui.add_message("executor", f"git init: {p.returncode}", final=True)
        except Exception as e:
            report["git_init_error"] = str(e)

        # Run tests (optional)
        try:
            p2 = subprocess.run(["pytest","-q"], cwd=str(project_path), capture_output=True, text=True, timeout=120)
            report["pytest"] = {"rc": p2.returncode, "out": p2.stdout}
            if self.ui:
                self.ui.add_message("executor", f"pytest rc={p2.returncode}", final=True)
        except Exception as e:
            report["pytest_error"] = str(e)

        return report

