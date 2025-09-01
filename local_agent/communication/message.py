from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal, Dict, Any
from datetime import datetime, timezone

from local_agent.utils.uuid import new_uuid


Priority = Literal["high", "medium", "low"]
Status = Literal["pending", "in_progress", "completed", "failed"]
ContentType = Literal["request", "response", "update", "error"]


@dataclass
class Envelope:
    """Standardized agent message format."""
    message_id: str
    sender: str
    recipient: str  # agent_type | orchestrator | user
    conversation_id: str
    task_id: str
    content: Dict[str, Any]  # {"type": ContentType, "data": dict, "metadata": {...}}

    @staticmethod
    def make(
        sender: str,
        recipient: str,
        conversation_id: str,
        task_id: str,
        type_: ContentType,
        data: Dict[str, Any],
        priority: Priority = "medium",
        status: Status = "pending",
    ) -> "Envelope":
        return Envelope(
            message_id=new_uuid(),
            sender=sender,
            recipient=recipient,
            conversation_id=conversation_id,
            task_id=task_id,
            content={
                "type": type_,
                "data": data,
                "metadata": {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "priority": priority,
                    "status": status,
                },
            },
        )

