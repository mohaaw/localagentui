from __future__ import annotations

from typing import Dict, Optional
from local_agent.communication.message import Envelope
from local_agent.communication.queue import MessageQueue


class MessageBus:
    """
    Minimal in-process message bus with per-recipient queues.
    """

    def __init__(self) -> None:
        self.queues: Dict[str, MessageQueue] = {}

    def _get_queue(self, recipient: str) -> MessageQueue:
        if recipient not in self.queues:
            self.queues[recipient] = MessageQueue()
        return self.queues[recipient]

    def send(self, env: Envelope) -> None:
        self._get_queue(env.recipient).push(env)

    def receive(self, recipient: str) -> Optional[Envelope]:
        return self._get_queue(recipient).pop()

