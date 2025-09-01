# local_agent/tests/test_runner.py
from pathlib import Path
from local_agent.core.runner import Runner

def test_runner_scaffold(tmp_path):
    project = tmp_path / "demo_project"
    runner = Runner(project_path=project, auto_confirm=True)
    # Run the pipeline synchronously by launching event loop
    import asyncio
    res = asyncio.get_event_loop().run_until_complete(runner.run_full("Create a tiny python project with a hello world"))
    assert project.exists()
    assert "files_created" in res or "project" in res

