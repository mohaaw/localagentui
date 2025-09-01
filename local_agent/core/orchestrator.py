# local_agent/core/orchestrator.py
from __future__ import annotations

import asyncio
from typing import AsyncGenerator, Dict, Any

from local_agent.agents.mind.mind_agent import MindAgent
from local_agent.agents.research.research_agent import ResearchAgent
from local_agent.agents.safety.safety_agent import SafetyAgent
from local_agent.agents.smart.smart_agent import SmartAgent


class Orchestrator:
    """
    Multi-agent orchestrator with streaming pipeline:
    Mind -> Research -> Safety -> Smart
    """

    def __init__(self) -> None:
        self.mind = MindAgent()
        self.research = ResearchAgent()
        self.safety = SafetyAgent()
        self.smart = SmartAgent()

    async def run_pipeline(self, user_input: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Streams intermediate outputs step by step.
        Each yielded event: {"stage": "<Agent>", "output": "<chunk>"}
        """

        async def stream_agent(agent, stage_name: str, input_text: str) -> str:
            """Stream tokens from agent and return full text after finalize."""
            collected: list[str] = []
            try:
                async for token in agent.stream(input_text):
                    collected.append(token)
                    yield {"stage": stage_name, "output": token}
            except Exception as e:
                err_text = f"[{stage_name} ERROR] {e}"
                yield {"stage": stage_name, "output": err_text}
                raise
            # no return here – async generators can’t return values

        # Stage 1: Mind
        collected = []
        async for ev in stream_agent(self.mind, "Mind", user_input):
            collected.append(ev["output"])
            yield ev
        mind_text = "".join(collected)
        if hasattr(self.mind, "finalize"):
            try:
                mind_text = await self.mind.finalize()
            except Exception:
                pass

        # Stage 2: Research
        collected = []
        async for ev in stream_agent(self.research, "Research", mind_text):
            collected.append(ev["output"])
            yield ev
        research_text = "".join(collected)
        if hasattr(self.research, "finalize"):
            try:
                research_text = await self.research.finalize()
            except Exception:
                pass

        # Stage 3: Safety
        collected = []
        async for ev in stream_agent(self.safety, "Safety", research_text):
            collected.append(ev["output"])
            yield ev
        safety_text = "".join(collected)
        if hasattr(self.safety, "finalize"):
            try:
                safety_text = await self.safety.finalize()
            except Exception:
                pass

        # Stage 4: Smart
        collected = []
        async for ev in stream_agent(self.smart, "Smart", safety_text):
            collected.append(ev["output"])
            yield ev
        smart_text = "".join(collected)
        if hasattr(self.smart, "finalize"):
            try:
                smart_text = await self.smart.finalize()
            except Exception:
                pass

        # Final consolidated result
        final_result = {
            "plan": mind_text,
            "research": research_text,
            "safety": safety_text,
            "implementation": smart_text,
        }
        yield {"stage": "Final", "output": final_result}


# Simple CLI runner for quick tests
async def main():
    orch = Orchestrator()
    async for event in orch.run_pipeline("What are the benefits of LM Studio as a router?"):
        stage, output = event["stage"], event["output"]
        if stage == "Final":
            print("\n=== FINAL AGGREGATED RESULT ===\n")
            for k, v in output.items():
                print(f"--- {k.upper()} ---\n{v}\n")
        else:
            print(f"[{stage}] {output}", end="", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

