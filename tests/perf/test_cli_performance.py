from __future__ import annotations

from datetime import datetime
from time import perf_counter
from typing import List

from typer.testing import CliRunner

from src.cli.main import app
from src.domain.models.author import Author
from src.domain.models.paper import Paper


runner = CliRunner()


def _make_paper(index: int) -> Paper:
    return Paper(
        id=f"2402.{index:05d}",
        title=f"Sample Paper {index}: CLI Performance Study",
        authors=[Author(name="Alice"), Author(name="Bob"), Author(name="Carol")],
        summary=(
            "Investigates formatting and rendering throughput for CLI output. "
            "Ensures performance guardrails stay intact during refactors."
        ),
        published_date=datetime(2024, 3, 1),
        updated_date=datetime(2024, 3, 2),
        categories=["cs.AI", "cs.SE", "cs.IR"],
        pdf_url=f"https://arxiv.org/pdf/2402.{index:05d}.pdf",
        abs_url=f"https://arxiv.org/abs/2402.{index:05d}",
    )


def test_search_plain_output_under_half_second(monkeypatch, tmp_path):
    monkeypatch.setattr("src.infrastructure.storage.config_storage._config_manager", None)
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    papers: List[Paper] = [_make_paper(i) for i in range(40)]

    def fake_search(self, query: str, start: int = 0, max_results=None, **_: object):  # type: ignore[override]
        return papers[start : start + (max_results or len(papers))]

    monkeypatch.setattr(
        "src.application.services.search_service.SearchService.search",
        fake_search,
    )

    start = perf_counter()
    result = runner.invoke(
        app,
        ["search", "run", "performance", "--page-size", "30", "--plain", "--no-truncate"],
        env=env,
    )
    duration = perf_counter() - start

    assert result.exit_code == 0
    assert duration < 0.5, f"Plain search output exceeded budget: {duration:.3f}s"


def test_search_rich_output_under_one_second(monkeypatch, tmp_path):
    monkeypatch.setattr("src.infrastructure.storage.config_storage._config_manager", None)
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    papers: List[Paper] = [_make_paper(i) for i in range(25)]

    def fake_search(self, query: str, start: int = 0, max_results=None, **_: object):  # type: ignore[override]
        return papers[start : start + (max_results or len(papers))]

    monkeypatch.setattr(
        "src.application.services.search_service.SearchService.search",
        fake_search,
    )

    start = perf_counter()
    result = runner.invoke(
        app,
        ["search", "run", "performance", "--page-size", "25"],
        env=env,
    )
    duration = perf_counter() - start

    assert result.exit_code == 0
    assert duration < 1.0, f"Rich search output exceeded budget: {duration:.3f}s"
