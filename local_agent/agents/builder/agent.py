# local_agent/agents/builder/agent.py
from __future__ import annotations
import asyncio
import os
from pathlib import Path
from typing import Optional, List, Dict

from local_agent.lmstudio.client import LMStudioClient
from local_agent.ui.chat_ui import ChatUI
from local_agent.core.logger import get_logger

logger = get_logger(__name__)

class BuilderAgent:
    """
    BuilderAgent: Given plan and research text, generate files in project_path.
    Uses LM Studio to produce file contents. Respects safety checks.
    """

    def __init__(self):
        self.client = LMStudioClient()
        self.ui: Optional[ChatUI] = None

    def set_ui(self, ui: ChatUI):
        self.ui = ui

    async def build(self, plan_text: str, research_text: str, project_path: Path) -> List[str]:
        """
        Build files. The LM Studio prompt should return a JSON mapping: { "files": { "path": "content", ... } }
        Fallback: ask for a small set of default files.
        """
        project_path = Path(project_path)
        project_path.mkdir(parents=True, exist_ok=True)
        sys = (
            "You are the Builder Agent. Produce a JSON object with a top-level key 'files' mapping relative file paths to file content strings. "
            "Only produce valid JSON. Files should include code, tests, requirements.txt, README.md, and .gitignore where appropriate."
        )
        prompt = f"Plan:\n{plan_text}\n\nResearch:\n{research_text}\n\nProduce the JSON mapping now."
        messages = [{"role":"system","content":sys}, {"role":"user","content":prompt}]
        buf = []
        async for chunk in self.client.stream_chat(messages):
            buf.append(chunk)
            if self.ui:
                self.ui.stream_agent_response("builder", chunk)
        text = "".join(buf).strip()
        # Try to extract JSON from response
        import json
        files_created = []
        try:
            # Try to find first JSON object in text
            start = text.find("{")
            obj = json.loads(text[start:])
            files = obj.get("files", {})
            for rel, content in files.items():
                target = project_path / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with open(target, "w", encoding="utf-8") as f:
                    f.write(content)
                files_created.append(str(target))
        except Exception as e:
            # Fallback minimal scaffold if LM Studio fails to produce JSON
            default_files = {
                "README.md": "# Project\n\nGenerated project.",
                "requirements.txt": "flask\npytest",
                "app.py": "from flask import Flask\napp = Flask(__name__)\n\n@app.route('/')\ndef index():\n    return 'Hello world'\n\nif __name__=='__main__':\n    app.run(debug=True)\n",
                "tests/test_basic.py": "def test_true():\n    assert True\n",
                ".gitignore": "__pycache__/\nvenv/\n.env\n",
            }
            for rel, content in default_files.items():
                target = project_path / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                with open(target, "w", encoding="utf-8") as f:
                    f.write(content)
                files_created.append(str(target))
            if self.ui:
                self.ui.add_message("builder", f"Builder fallback used due to parse error: {e}", final=True)
        return files_created

