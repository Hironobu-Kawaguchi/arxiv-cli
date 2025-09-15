# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ArXiv CLI - A command-line application for searching and managing academic papers from ArXiv. This Python project uses uv for dependency management and follows a Japanese specification-driven development (SDD) approach with test-driven development (TDD) practices. The project implements a clean layered architecture (CLI/Application/Domain/Infrastructure).

## Commands

### Development Environment
- `uv sync` - Install dependencies
- `python main.py` - Run the main application (currently hello world)
- `uv run python examples/domain_model_demo.py` - Run domain model demonstration

### Code Quality & Testing
- `uv run black .` - Format code with Black
- `uv run flake8` - Run linting with flake8
- `uv run mypy .` - Run type checking with mypy (strict typing enabled)
- `uv run pylint **/*.py` - Run static analysis with pylint
- `uv run pytest` - Run all tests with coverage report
- `uv run pytest tests/unit/` - Run only unit tests
- `uv run pytest --cov=src` - Run tests with coverage analysis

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
- **Runtime**: arxiv>=2.2.0, click>=8.1.0, requests>=2.31.0, rich>=13.0.0, pydantic>=2.5.0, typer>=0.9.0
- **Development**: black, flake8, mypy, pylint, pytest, pytest-cov, pytest-mock, httpx

## Architecture Overview
The project follows a layered architecture pattern:
- **CLI Layer** (`src/cli/`) - Command-line interface and user interaction
- **Application Layer** (`src/application/`) - Business logic and use cases
- **Domain Layer** (`src/domain/`) - Core business models and repository interfaces
- **Infrastructure Layer** (`src/infrastructure/`) - External APIs, storage, and logging

### Key Components
- **Domain Models**: Paper, Author, Bookmark models with full Pydantic validation
- **Repository Pattern**: Abstract interfaces for data access in domain layer
- **Configuration Management**: JSON-based config with storage abstraction
- **Logging System**: Structured logging with configurable levels

## Current Implementation Status (Milestones 1-2 Complete)
- ✅ Project foundation with proper dependency management
- ✅ Domain models (Paper, Author, Bookmark) with comprehensive tests
- ✅ Repository interfaces and configuration storage
- ✅ Logging infrastructure
- 🚧 ArXiv API integration (Milestone 3 - in progress)