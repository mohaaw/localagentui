# local_agent/core/server.py
from __future__ import annotations
import asyncio
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
import uvicorn
from typing import Callable, Any, Dict
from pathlib import Path

from local_agent.core.runner import Runner

app = FastAPI()

RUNNER = Runner(project_path=Path.cwd() / "generated_project", auto_confirm=True)


async def _send_json_safe(ws: WebSocket, obj: dict):
    try:
        await ws.send_text(json.dumps(obj))
    except Exception:
        pass


# --- WebSocket ---
@app.websocket("/ws/run")
async def ws_run(websocket: WebSocket):
    await websocket.accept()
    try:
        data_text = await websocket.receive_text()
        data = json.loads(data_text)
        prompt = data.get("prompt", "")
        project_name = data.get("project_name")
        auto_confirm = bool(data.get("auto_confirm", True))

        if project_name:
            RUNNER.project_path = Path.cwd() / project_name
            RUNNER.auto_confirm = auto_confirm

        async def send_func(event: Dict[str, Any]):
            # inject stage progress
            progress_map = {
                "Mind": 0.1,
                "Research": 0.3,
                "Safety": 0.5,
                "BuilderDraft": 0.65,
                "Builder": 0.75,
                "Executor": 0.85,
                "Reviewer": 0.95,
                "Final": 1.0,
            }
            if "progress" not in event:
                event["progress"] = progress_map.get(event["stage"], 0.0)
            await _send_json_safe(websocket, event)

        await RUNNER.run_full_stream(prompt, send_func)

    except WebSocketDisconnect:
        return
    except Exception as e:
        try:
            await websocket.send_text(json.dumps({"stage": "Error", "output": str(e)}))
            await websocket.close()
        except Exception:
            pass


# --- SSE fallback ---
@app.get("/sse/run")
async def sse_run(prompt: str, project_name: str = "", auto_confirm: bool = True):
    async def event_generator():
        async def send_func(event: Dict[str, Any]):
            yield f"data: {json.dumps(event)}\n\n"

        await RUNNER.run_full_stream(
            prompt,
            lambda ev: event_generator.send(ev)  # hack to push events
        )

    async def wrapper():
        q = asyncio.Queue()

        async def send(ev):
            await q.put(ev)

        async def inner():
            try:
                await RUNNER.run_full_stream(prompt, send)
            finally:
                await q.put(None)

        asyncio.create_task(inner())

        while True:
            ev = await q.get()
            if ev is None:
                break
            yield f"data: {json.dumps(ev)}\n\n"

    return StreamingResponse(wrapper(), media_type="text/event-stream")


def start_server():
    uvicorn.run("local_agent.core.server:app", host="127.0.0.1", port=8000, log_level="info")

