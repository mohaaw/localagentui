from __future__ import annotations

from local_agent.communication.message import Envelope


def test_envelope_make():
    env = Envelope.make(
        sender="mind",
        recipient="smart",
        conversation_id="c1",
        task_id="t1",
        type_="request",
        data={"x": 1},
        priority="high",
        status="pending",
    )
    assert env.sender == "mind"
    assert env.recipient == "smart"
    assert env.content["metadata"]["priority"] == "high"
    assert env.content["data"]["x"] == 1

