from __future__ import annotations
from collections import deque
from typing import Deque, Optional
from local_agent.communication.message import Envelope


class MessageQueue:
    """Simple FIFO queue per recipient."""

    def __init__(self) -> None:
        self._q: Deque[Envelope] = deque()

    def push(self, env: Envelope) -> None:
        self._q.append(env)

    def pop(self) -> Optional[Envelope]:
        return self._q.popleft() if self._q else None

    def __len__(self) -> int:
        return len(self._q)

