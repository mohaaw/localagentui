# local_agent/agents/builder/builder_agent.py
from __future__ import annotations
from pathlib import Path
from typing import List, Dict


class BuilderAgent:
    def __init__(self, project_path: Path, auto_confirm: bool = True):
        self.project_path = project_path
        self.auto_confirm = auto_confirm

    async def draft(
        self, plan: str, research: str, project_path: Path
    ) -> List[Dict[str, str]]:
        """
        Instead of writing immediately, return a list of dicts with drafts:
        [{"path": "file.py", "content": "..."}]
        """
        # 🚀 For now, just generate a placeholder draft file
        drafts = [
            {
                "path": "main.py",
                "content": "# Auto-generated project\n\nprint('Hello from Local Agent!')\n",
            }
        ]
        return drafts

    async def write_file(self, draft: Dict[str, str]) -> str:
        """
        Actually write file to disk.
        """
        path = self.project_path / draft["path"]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(draft["content"])
        return str(path)

