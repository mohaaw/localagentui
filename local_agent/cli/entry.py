# local_agent/cli/entry.py
from __future__ import annotations
import argparse
import asyncio
import os
from pathlib import Path

from local_agent.core.runner import Runner
from local_agent.ui.chat_ui import ChatUI
from local_agent.core.logger import configure_logging

def parse_args():
    p = argparse.ArgumentParser(prog="local-agent", description="Local autonomous project generator and multi-agent CLI.")
    p.add_argument("prompt", nargs="+", help="Project description, e.g. 'create a Flask TODO app'")
    p.add_argument("--name", "-n", help="Project folder name (defaults: sanitized prompt)", default=None)
    p.add_argument("--out", "-o", help="Output parent directory (default: current dir)", default=".")
    p.add_argument("--no-ui", action="store_true", help="Run without interactive streaming UI (batch mode)")
    p.add_argument("--yes", "-y", action="store_true", help="Automatically confirm safety prompts")
    p.add_argument("--verbose", "-v", action="store_true", help="Verbose logging")
    return p.parse_args()

def sanitize_name(s: str) -> str:
    import re
    name = re.sub(r"[^a-zA-Z0-9_\-]+", "_", s.strip()).strip("_").lower()
    if not name:
        name = "project"
    return name[:80]

def main():
    args = parse_args()
    prompt = " ".join(args.prompt)
    project_name = args.name or sanitize_name(prompt)
    out_parent = Path(args.out).expanduser().absolute()
    project_path = out_parent / project_name

    configure_logging(verbose=args.verbose)

    runner = Runner(project_path=project_path, auto_confirm=args.yes)

    if args.no_ui:
        # batch mode: run without streaming UI, print output
        asyncio.run(runner.run_full(prompt))
    else:
        ui = ChatUI()
        # link runner events -> ui
        runner.set_ui(ui)
        ui.on_user_input = lambda text: asyncio.create_task(runner.run_full(text))
        # seed with initial prompt and run UI (blocks)
        ui.start_with_prompt(prompt)

