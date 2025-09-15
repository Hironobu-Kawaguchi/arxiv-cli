# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python template project using uv for dependency management. The project follows a Japanese specification-driven development (SDD) approach with test-driven development (TDD) practices.

## Commands

### Development Environment
- `uv sync` - Install dependencies
- `python main.py` - Run the main application

### Code Quality & Testing
- `uv run black .` - Format code with Black
- `uv run flake8` - Run linting with flake8
- `uv run mypy .` - Run type checking with mypy
- `uv run pylint **/*.py` - Run static analysis with pylint
- `uv run pytest` - Run tests with pytest

## Architecture & Development Process

### Specification Files Structure
The project follows a structured specification approach with three core files:
- `requirements.md` (要件定義) - Requirements definition
- `design.md` (システム設計) - System design
- `tasks.md` (実装タスク) - Implementation tasks

### Development Workflow
1. **Specification-Driven Development (SDD)**: All implementation begins with specification files. When specifications change, all related files must be updated accordingly.
2. **Test-Driven Development (TDD)**: Write tests before implementation.
3. **Japanese Documentation**: Code should include Japanese documentation comments for readability.
4. **Quality Gates**: After completing each feature, ensure all tests pass, code quality checks pass, update tasks.md, and commit changes.
5. **Milestone Management**: Development milestones include user feedback loops for specification improvements.

### Key Development Practices
- Each completed feature must pass all tests and quality checks
- **CRITICAL: Update `tasks.md` with progress after each feature completion** - Mark completed tasks as [x]
- Commit only after all quality gates pass
- README.md updates are mandatory for milestone completion
- Tasks in `tasks.md` represent the minimum implementation units

### Tasks Progress Management
- **Always check and update `tasks.md` before moving to next milestone**
- Mark completed tasks with [x] and update status
- Each milestone completion requires tasks.md progress update
- Follow the 12-milestone roadmap defined in tasks.md

## Dependencies
- **Runtime**: arxiv>=2.2.0
- **Development**: black, flake8, mypy, pylint, pytest

## File Structure
- `main.py` - Main application entry point (currently a simple hello world)
- `pyproject.toml` - Project configuration and dependencies
- `requirements.md` - Requirements specification (Japanese)
- `design.md` - System design specification (Japanese)
- `tasks.md` - Implementation task management (Japanese)