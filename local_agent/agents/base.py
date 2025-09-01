import requests
from rich.console import Console

console = Console()

class AgentManager:
    def __init__(self, router="local", config=None):
        self.router = router
        self.config = config

    def run(self):
        if self.router == "lmstudio":
            console.print("[green]Routing all agents via LM Studio[/green]")
            self.query_lmstudio("Hello LM Studio, you are now the main agent router.")
        else:
            console.print("[yellow]Running with local agents only[/yellow]")
            # Here you’d spawn your local agents normally

    def query_lmstudio(self, prompt, model=None):
        if not self.config:
            console.print("[red]No LM Studio config available![/red]")
            return None

        url = f"{self.config['host']}/v1/chat/completions"
        payload = {
            "model": model or self.config["models"][0]["id"],
            "messages": [{"role": "user", "content": prompt}]
        }

        try:
            r = requests.post(url, json=payload, timeout=10)
            r.raise_for_status()
            content = r.json()["choices"][0]["message"]["content"]
            console.print(f"[blue]LM Studio reply:[/blue] {content}")
            return content
        except Exception as e:
            console.print(f"[red]LM Studio query failed:[/red] {e}")
            return None

