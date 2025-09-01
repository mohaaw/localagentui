.PHONY: venv install run chat orchestrator test clean

venv:
	python3 -m venv venv

install: venv
	. venv/bin/activate && pip install --upgrade pip
	. venv/bin/activate && pip install -r requirements.txt

chat:
	. venv/bin/activate && python -m local_agent.ui.chat

orchestrator:
	. venv/bin/activate && python -m local_agent.core.orchestrator

run:
	$(MAKE) install
	$(MAKE) chat

test:
	. venv/bin/activate && pytest -q

clean:
	rm -rf venv __pycache__ */__pycache__

