from __future__ import annotations

from local_agent.communication.bus import MessageBus
from local_agent.core.memory import Memory
from local_agent.lmstudio.client import ModelManager
from local_agent.ui.cli import StatusPrinter


class OrchestratorAgent:
    """
    Placeholder class to align with registry and potential future intra-orchestrator prompts.
    """

    def __init__(self, bus: MessageBus, memory: Memory, model_manager: ModelManager, config, ui: StatusPrinter):
        self.bus = bus
        self.memory = memory
        self.model_manager = model_manager
        self.config = config
        self.ui = ui

