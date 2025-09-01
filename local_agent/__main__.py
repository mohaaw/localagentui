import sys
import os
import requests
from rich.console import Console

# Ensure package imports work even with "python main.py"
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.logger import configure_logging
from agents.base import AgentManager  # assuming you have a central manager

console = Console()

def detect_lmstudio(port: int = 1234):
    """
    Check if LM Studio API is running on localhost and return its models.
    """
    url = f"http://localhost:{port}/v1/models"
    try:
        r = requests.get(url, timeout=2)
        if r.status_code == 200:
            models = r.json().get("data", [])
            if models:
                console.print(f"[bold green]✅ LM Studio detected[/bold green] on port {port}")
                console.print(f"Available models: {[m['id'] for m in models]}")
                return {"host": f"http://localhost:{port}", "models": models}
    except Exception as e:
        console.print(f"[bold red]⚠️ LM Studio not detected[/bold red]: {e}")
    return None


def main():
    configure_logging()

    # Detect LM Studio
    lmstudio = detect_lmstudio()
    if lmstudio:
        console.print("[cyan]Using LM Studio as main router agent...[/cyan]")
        # Initialize agent manager with LM Studio router
        agent_manager = AgentManager(router="lmstudio", config=lmstudio)
    else:
        console.print("[yellow]Fallback: Using local agents only[/yellow]")
        agent_manager = AgentManager(router="local")

    # Start the system
    agent_manager.run()


if __name__ == "__main__":
    main()

