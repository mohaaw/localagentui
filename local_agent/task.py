from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Any, Optional
from local_agent.utils.uuid import new_uuid


@dataclass
class Task:
    """Represents a user task or a sub-task within a conversation."""
    user_text: str
    conversation_id: str = field(default_factory=new_uuid)
    task_id: str = field(default_factory=new_uuid)
    context: Dict[str, Any] = field(default_factory=dict)
    status: str = "pending"  # pending|in_progress|completed|failed|needs_confirmation
    result: Optional[str] = None
    error: Optional[str] = None

