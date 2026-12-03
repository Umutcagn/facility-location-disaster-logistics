# Convenience targets. On Windows use Git Bash / WSL, or run the commands shown after each target.
PYTHON ?= python

.PHONY: install test lint study dashboard all

install:  ## install the package in editable mode with dev tools
	$(PYTHON) -m pip install -e ".[dev]"

test:  ## run the test suite
	$(PYTHON) -m pytest tests -q

lint:  ## static checks (ruff)
	$(PYTHON) -m ruff check .

study:  ## full study, ~15 min, writes results/
	$(PYTHON) scripts/run_study.py

dashboard:  ## rebuild docs/dashboard.html from results/results.json
	$(PYTHON) scripts/build_dashboard.py

all: lint test
