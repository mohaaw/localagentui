# local_agent/agents/reviewer/agent.py
from __future__ import annotations
from pathlib import Path
from typing import Optional, Dict, Any
import subprocess

from local_agent.ui.chat_ui import ChatUI

class ReviewerAgent:
    def __init__(self):
        self.ui: Optional[ChatUI] = None

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def review(self, project_path: Path) -> Dict[str, Any]:
        report = {}
        # run flake8 if installed
        try:
            p = subprocess.run(["flake8","--version"], capture_output=True, text=True)
            has_flake = (p.returncode == 0)
        except Exception:
            has_flake = False
        if has_flake:
            p2 = subprocess.run(["flake8", str(project_path)], capture_output=True, text=True)
            report["lint_rc"] = p2.returncode
            report["lint_out"] = p2.stdout
            if self.ui:
                self.ui.add_message("reviewer", f"Lint rc={p2.returncode}\n{p2.stdout}", final=True)
        else:
            report["lint"] = "flake8 not installed"

        # basic test run
        try:
            p3 = subprocess.run(["pytest","-q"], cwd=str(project_path), capture_output=True, text=True, timeout=120)
            report["tests"] = {"rc": p3.returncode, "out": p3.stdout}
            if self.ui:
                self.ui.add_message("reviewer", f"Tests rc={p3.returncode}", final=True)
        except Exception as e:
            report["tests_error"] = str(e)

        return report

