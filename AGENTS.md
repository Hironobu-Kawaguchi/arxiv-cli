# Repository Guidelines

## Project Structure & Module Organization
`src/` follows a layered flow `cli → application → domain/infrastructure`; never import upward. `cli/commands/` hosts search, bookmark, download, and config entry points, while `cli/utils/` handles formatting and validation. `application/` splits services and use cases, `domain/` provides models/repos, and `infrastructure/` wraps ArXiv API clients, storage, logging. Tests live in `tests/` (unit/integration/e2e), demos in `examples/`, specs under this root (`requirements.md`, `design.md`, `tasks.md`), configs in `config/`, and the CLI entry in `main.py`.

## Build, Test, and Development Commands
Run `uv sync` before coding to lock deps. Execute `uv run pytest --cov=src` for full coverage or narrow with `uv run pytest --cov=src -k <expr>`. Format via `uv run black .` and lint through `uv run flake8`, `uv run mypy src/`, and `uv run pylint **/*.py`. Use `uv run python examples/domain_model_demo.py` to validate domain flows.

## Development Workflow
Work spec-first: adjust `requirements.md`, `design.md`, and `tasks.md` alongside any behavior change. Follow TDD—write failing tests, implement, then refactor. After every completed feature, rerun tests, ensure quality checks pass, update milestone checklists in `tasks.md`, and document user-visible impacts in `README.md`. Prefer intent-focused comments (EN/JA) when logic is subtle.

## Coding Style & Naming Conventions
Target Python 3.12 with full typing; `mypy` runs in strict mode. Black dictates formatting (88-char lines). Use `snake_case` for functions/vars, `PascalCase` for classes, `UPPER_SNAKE_CASE` for constants. Keep modules small and respect layer boundaries.

## Testing Guidelines
Pytest drives all suites; structure files as `tests/test_*.py` and functions `test_*`. Strive for ≥80% overall coverage and follow design targets (unit ≈90%, integration/E2E covering primary flows). Mock ArXiv API, time, and rate limiting to avoid live calls; leverage `pytest-mock` or `monkeypatch`. Capture CLI output in tests for plain/table/json modes and rerun `uv run pytest --cov=src` before pushing.

## Commit & Pull Request Guidelines
Commits use short imperative summaries (EN/JA), e.g., `Add bookmark export CLI`. Each PR must outline purpose/scope, link tasks or milestones, attach latest `uv run pytest --cov=src` output, and include before/after CLI logs or screenshots when UX shifts. Update README/spec files and tick relevant boxes in `tasks.md`.

## Security & Configuration Tips
Never commit artifacts from `~/.arxiv-cli/`. Route configurable paths through `ConfigManager` and keep HTTP integrations in `src/infrastructure/apis/` with rate-limit delays (3s) and retry/backoff. Ensure downloads land under `~/.arxiv-cli/` (`pdf/`, `latex/`, `meta/`, history JSON) with sane permissions.

## Current Focus Areas
Milestone 12 spotlights CLI presentation polish (detail layout, wrapping, badge styling). Milestone 13 tracks pending integration/E2E tests, performance checks, and doc finalization. Align new work with these priorities before starting unrelated features.
