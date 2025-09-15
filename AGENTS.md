# Repository Guidelines

This document is the contributor guide for this repository. It summarizes structure, conventions, and day‑to‑day commands so you can ship changes confidently and consistently.

## Project Structure & Module Organization
- `src/` production code layered as: `cli/` (UI), `application/` (use cases), `domain/` (models, repos), `infrastructure/` (APIs, storage, logging). One‑way deps: `cli → application → domain/infrastructure` (no upward deps).
- `tests/` all tests (`test_*.py`).
- `examples/` runnable demos.
- `config/` configuration assets; runtime writes under `~/.arxiv-cli/`.
- Specs: `requirements.md`, `design.md`, `tasks.md` (keep in sync with behavior).

## Build, Test, and Development Commands
- `uv sync` — install/lock dependencies from `pyproject.toml`/`uv.lock`.
- `uv run pytest` — run tests with coverage; focus: `uv run pytest --cov=src -k <expr>`.
- `uv run black .` — auto‑format (Black, line length 88).
- `uv run flake8` / `uv run mypy src/` / `uv run pylint **/*.py` — linting and type checks.
- `uv run python examples/domain_model_demo.py` — run domain demo.

## Coding Style & Naming Conventions
- Python 3.12; type hints required. `mypy` strict (no untyped defs).
- Naming: `snake_case` functions/vars, `PascalCase` classes, `UPPER_SNAKE_CASE` constants.
- Keep modules small; docstrings/comments in clear English or Japanese. Respect layering (no cross‑layer shortcuts or upward deps).

## Testing Guidelines
- Framework: `pytest` with `pytest-cov`; target coverage ≥ 80%.
- Location/naming: under `tests/`, files `test_*.py`, functions `test_*`.
- Avoid real network I/O. Mock `requests`, time, and rate limits (e.g., `pytest-mock`, `monkeypatch`). Include edge cases (invalid IDs, timeouts, empty results).

## Commit & Pull Request Guidelines
- Commits: short imperative summary (EN/JA), e.g., `Implement ArXiv API client (Milestone 3)`; group related changes; reference issues/tasks.
- PRs must include: purpose/scope, linked issue/milestone, test evidence (paste `uv run pytest --cov`), and any CLI before/after logs or screenshots. Update `README.md` and spec files plus `tasks.md` checkboxes when behavior changes.

## Security & Configuration Tips
- Do not commit secrets or files from `~/.arxiv-cli/`. Keep user paths configurable via `ConfigManager`.
- Centralize HTTP calls in `src/infrastructure/apis/`; respect API rate limits and mock them in tests.

