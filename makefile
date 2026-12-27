.PHONY: setup install venv lock clean format lint types scan test tests check run help

setup:
	uv sync --locked

format:
	uv run --locked ruff check --fix .
	uv run --locked ruff format .

lint:
	uv run --locked ruff check .
	uv run --locked ruff format --check .

types:
	uv run --locked pyrefly check

scan:
	SKYLOS_NO_TELEMETRY=1 uv run --locked skylos . -a --gate --no-upload --no-clipboard --format concise

install venv: setup

lock:
	uv lock
	uv export --locked --no-dev --no-emit-project --no-hashes --no-annotate --no-header --quiet -o requirements.lock

clean:
	uv run --locked ruff clean

test tests:
	uv run --locked python -m pytest -q

check: lint types scan test

run:
	PYTHONPATH="$(CURDIR)" uv run --locked jupyter lab notebooks

help:
	@echo "make setup, make test, make check, make run, make format, make lock, make clean"
