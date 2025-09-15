"""
download run のフレンドリーエラーハンドリング
"""

from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_download_run_friendly_error(tmp_path: Path, monkeypatch):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    from src.cli.commands import download as dlmod

    from src.domain.models.paper import Paper
    from src.domain.models.author import Author
    from datetime import datetime

    class FakeClient:
        def get_paper_by_id(self, _):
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

    class FakeService:
        def __init__(self, *args, **kwargs):
            pass

        def download_formats(self, paper, formats):  # type: ignore[override]
            raise RuntimeError("boom")

    monkeypatch.setattr(dlmod, "ArXivAPIClient", FakeClient)
    monkeypatch.setattr(dlmod, "DownloadService", FakeService)

    res = runner.invoke(app, ["download", "run", "2301.99999"], env=env)
    assert res.exit_code == 1
    assert "Error:" in res.stdout
