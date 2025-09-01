# local_agent/ui/chat.py
from __future__ import annotations

import asyncio
from rich.console import Console
from rich.prompt import Prompt
from local_agent.core.orchestrator import Orchestrator

console = Console()

async def chat():
    orch = Orchestrator()
    console.print("[bold blue]Welcome to Local Agent (Gemini-style chat) 🚀[/bold blue]")

    while True:
        user_input = Prompt.ask("[bold green]You[/bold green]")
        if user_input.lower() in {"exit", "quit"}:
            console.print("[red]Goodbye![/red]")
            break

        current_stage = None
        # For readability, accumulate small segments and flush appropriately
        async for event in orch.run_pipeline(user_input):
            stage, output = event["stage"], event["output"]

            # If final aggregated result, print nicely
            if stage == "Final" and isinstance(output, dict):
                console.rule("[bold green]Final result")
                console.print("[bold]Plan:[/bold]\n" + output.get("plan", ""))
                console.print("\n[bold]Research:[/bold]\n" + output.get("research", ""))
                console.print("\n[bold]Safety:[/bold]\n" + output.get("safety", ""))
                console.print("\n[bold]Implementation:[/bold]\n" + output.get("implementation", ""))
                console.rule()
                break

            # Streaming: print stage header only when stage changes
            if stage != current_stage:
                current_stage = stage
                # print header and first chunk
                console.print(f"[cyan]{stage}[/cyan]: {output}", end="", highlight=False)
            else:
                # same stage — stream token without repeating header
                console.print(output, end="", highlight=False)

        console.print()  # newline between turns


if __name__ == "__main__":
    asyncio.run(chat())

