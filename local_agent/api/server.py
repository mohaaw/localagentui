# local_agent/api/server.py
import asyncio
import json
from pathlib import Path
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from local_agent.core.runner import Runner

app = FastAPI()
runner = Runner(base_dir=Path("./projects"), auto_confirm=True)

# Allow cross-origin for WebSocket clients
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    await ws.accept()

    async def send_func(event: dict):
        """Send event to WebSocket as JSON."""
        await ws.send_text(json.dumps(event))

    try:
        while True:
            data = await ws.receive_text()
            payload = json.loads(data)
            prompt = payload.get("prompt", "")

            # Run orchestrator pipeline
            await runner.run_full_stream(prompt, send_func)
    except Exception as e:
        await ws.send_text(json.dumps({"stage": "Error", "output": str(e)}))
    finally:
        await ws.close()


def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8765)


if __name__ == "__main__":
    run_server()

