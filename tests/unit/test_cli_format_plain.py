"""
CLI 出力整形のプレーンモード検証（最小スナップショット）
"""

from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_search_plain_columns(tmp_path: Path, monkeypatch):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    from src.cli.commands import search as scmd
    from src.domain.models.paper import Paper
    from src.domain.models.author import Author
    from datetime import datetime

    class FakeService:
        def __init__(self, *args, **kwargs):
            pass

        def search(self, *args, **kwargs):  # type: ignore[override]
            return [
                Paper(
                    id="2301.10001",
                    title="A long long title for testing",
                    authors=[Author(name="John Doe")],
                    summary="s",
                    published_date=datetime(2023, 1, 1),
                    updated_date=datetime(2023, 1, 2),
                    categories=["cs.AI", "cs.LG"],
                    pdf_url="https://arxiv.org/pdf/2301.10001.pdf",
                    abs_url="https://arxiv.org/abs/2301.10001",
                )
            ]

    monkeypatch.setattr(scmd, "SearchService", FakeService)

    res = runner.invoke(app, ["search", "run", "term", "--columns", "id,title", "--plain"], env=env)
    assert res.exit_code == 0
    assert "2301.10001" in res.stdout
    assert "A long long title" in res.stdout


def test_bookmark_list_plain_columns(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    # データ作成
    runner.invoke(app, ["bookmark", "add", "2301.x", "--tag", "ai"], env=env)
    runner.invoke(app, ["bookmark", "add", "2301.y"], env=env)

    res = runner.invoke(app, ["bookmark", "list", "--columns", "id,tags", "--plain"], env=env)
    assert res.exit_code == 0
    assert "2301.x" in res.stdout and "ai" in res.stdout
