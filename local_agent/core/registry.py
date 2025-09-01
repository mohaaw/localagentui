from __future__ import annotations

from typing import Dict, Any

from local_agent.communication.bus import MessageBus
from local_agent.core.memory import Memory
from local_agent.lmstudio.client import ModelManager
from local_agent.ui.cli import StatusPrinter

from local_agent.agents.orchestrator.agent import OrchestratorAgent
from local_agent.agents.mind.agent import MindAgent
from local_agent.agents.smart.agent import SmartAgent
from local_agent.agents.research.agent import ResearchAgent
from local_agent.agents.safety.agent import SafetyAgent


class AgentRegistry:
    """
    Creates and holds all agent instances, the message bus, and configuration.
    """

    def __init__(self, memory: Memory, model_manager: ModelManager, config: Dict[str, Any], ui: StatusPrinter):
        self.memory = memory
        self.model_manager = model_manager
        self.config = config
        self.ui = ui
        self.bus = MessageBus()

        # Instantiate agents
        self.orchestrator_agent = OrchestratorAgent(self.bus, self.memory, self.model_manager, self.config, self.ui)
        self.mind_agent = MindAgent(self.bus, self.memory, self.model_manager, self.config, self.ui)
        self.smart_agent = SmartAgent(self.bus, self.memory, self.model_manager, self.config, self.ui)
        self.research_agent = ResearchAgent(self.bus, self.memory, self.model_manager, self.config, self.ui)
        self.safety_agent = SafetyAgent(self.bus, self.memory, self.model_manager, self.config, self.ui)

    def get_agents(self) -> Dict[str, Any]:
        return {
            "orchestrator": self.orchestrator_agent,
            "mind": self.mind_agent,
            "smart": self.smart_agent,
            "research": self.research_agent,
            "safety": self.safety_agent,
        }

