# Local Multi-Agent CLI Framework (LM Studio)

A production-quality, **fully local** multi-agent CLI system in Python that orchestrates specialized agents (Orchestrator, Mind, Smart, Research, Safety) and integrates with **LM Studio** as the local inference engine.

## Highlights

- **True multi-agent architecture** with clear roles and prompt templates
- **Message-passing** envelopes and queues
- **Dynamic agent selection** and confidence heuristics
- **Local knowledge** retrieval (markdown & text)
- **SQLite memory** for long-term context
- **Strict safety** subsystem with required confirmations
- **Runs offline** (stubbed responses) if LM Studio is down
- **No external Python deps** required (pytest optional for tests)

---

## Requirements

- Python **3.10+**
- [LM Studio](https://lmstudio.ai/) running a local OpenAI-compatible server (e.g., `http://localhost:1234/v1`)
  - In LM Studio, start the server via “Server” → “Start Server”
  - Load any chat-capable model

> If LM Studio isn’t running, the app falls back to a deterministic offline stub so you can still test the flow.

---

## Installation

```bash
git clone <this-project>
cd <this-project>
# Optional: create venv
python3 -m venv .venv && source .venv/bin/activate

