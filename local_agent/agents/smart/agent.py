from __future__ import annotations

from local_agent.communication.bus import MessageBus
from local_agent.core.memory import Memory
from local_agent.lmstudio.client import ModelManager
from local_agent.ui.cli import StatusPrinter


SMART_SYSTEM_PROMPT = """You are the Smart Agent.
Role: technical implementation, code generation, precise execution planning.
- Generate high-quality, well-documented code snippets and clear instructions.
- Verify correctness conceptually; do not execute any commands yourself.
- If commands could be destructive, mark them clearly for Safety review.
- Return:
  1) IMPLEMENTATION: code blocks and instructions
  2) VALIDATION: how to test it
Be succinct but exact. Use Python where applicable.
"""


class SmartAgent:
    def __init__(self, bus: MessageBus, memory: Memory, model_manager: ModelManager, config, ui: StatusPrinter):
        self.bus = bus
        self.memory = memory
        self.model_manager = model_manager
        self.config = config
        self.ui = ui

    def implement(self, task, plan: str, research_notes: str, safety_report: str) -> str:
        self.ui.step("SmartAgent: Drafting implementation...")
        content = self.model_manager.chat_completion(
            role="smart",
            system_prompt=SMART_SYSTEM_PROMPT,
            messages=[
                {"role": "user", "content": f"Task: {task.user_text}"},
                {"role": "user", "content": f"PLAN:\n{plan}"},
                {"role": "user", "content": f"RESEARCH:\n{research_notes or '(none)'}"},
                {"role": "user", "content": f"SAFETY:\n{safety_report}"},
            ],
        )
        return content

