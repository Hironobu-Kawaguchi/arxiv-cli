"""
CLI 検索コマンドのテスト

SearchService.search をモンキーパッチしてネットワークを使わずに検証。
"""

from datetime import datetime
from typing import List
from unittest.mock import patch, MagicMock

from typer.testing import CliRunner

from src.cli.main import app
from src.domain.models.paper import Paper
from src.domain.models.author import Author


runner = CliRunner()


def _paper() -> Paper:
    return Paper(
        id="2301.11111",
        title="T",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.11111.pdf",
        abs_url="https://arxiv.org/abs/2301.11111",
    )


def test_search_basic_calls_service():
    with patch("src.cli.commands.search.SearchService") as MockSvc:
        inst = MockSvc.return_value
        inst.search.return_value = [_paper()]

        r = runner.invoke(
            app,
            ["search", "run", "machine learning", "--page", "2", "--page-size", "5"],
        )
        assert r.exit_code == 0
        inst.search.assert_called_once()
        kwargs = inst.search.call_args.kwargs
        assert kwargs["start"] == 5  # (page-1)*size
        assert kwargs["max_results"] == 5


def test_search_with_filters_builds_query():
    with patch("src.cli.commands.search.SearchService") as MockSvc:
        inst = MockSvc.return_value
        inst.search.return_value = [_paper()]

        r = runner.invoke(
            app,
            [
                "search",
                "run",
                "term",
                "--author",
                "Hinton",
                "--category",
                "cs.AI",
                "--from",
                "2024-01-01",
                "--to",
                "2024-12-31",
            ],
        )
        assert r.exit_code == 0
        q = inst.search.call_args.kwargs["query"]
        assert "term" in q
        assert "au:Hinton" in q
        assert "cat:cs.AI" in q
        assert "submittedDate:[20240101000000 TO 20241231235959]" in q
