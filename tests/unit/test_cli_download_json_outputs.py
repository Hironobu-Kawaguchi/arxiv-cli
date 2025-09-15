"""
download run/batch の JSON/NDJSON 出力検証
"""

import json
from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_download_run_json(tmp_path: Path, monkeypatch):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    from src.cli.commands import download as dlmod
    from src.domain.models.paper import Paper
    from src.domain.models.author import Author
    from datetime import datetime

    class FakeClient:
        def get_paper_by_id(self, pid):  # type: ignore[override]
            return Paper(
                id=pid,
                title="T",
                authors=[Author(name="A")],
                summary="s",
                published_date=datetime(2023, 1, 1),
                updated_date=datetime(2023, 1, 2),
                categories=["cs.AI"],
                pdf_url=f"https://arxiv.org/pdf/{pid}.pdf",
                abs_url=f"https://arxiv.org/abs/{pid}",
            )

    class FakeSvc:
        def __init__(self, *a, **k):
            pass

        def download_formats(self, paper, formats):  # type: ignore[override]
            return {"pdf": tmp_path / "a.pdf", "meta": tmp_path / "a.json", "latex": tmp_path / "a.tar.gz"}

    monkeypatch.setattr(dlmod, "ArXivAPIClient", FakeClient)
    monkeypatch.setattr(dlmod, "DownloadService", FakeSvc)

    res = runner.invoke(app, ["download", "run", "2301.20001", "--json"], env=env)
    assert res.exit_code == 0
    data = json.loads(res.stdout)
    assert set(data.keys()).issuperset({"pdf", "meta", "latex"})


def test_download_batch_ndjson(tmp_path: Path, monkeypatch):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    # リポジトリをモック（ファイルI/Oを避ける）

    from src.cli.commands import download as dlmod
    from src.domain.models.paper import Paper
    from src.domain.models.author import Author
    from datetime import datetime

    class FakeClient:
        def get_paper_by_id(self, pid):  # type: ignore[override]
            return Paper(
                id=pid,
                title="T",
                authors=[Author(name="A")],
                summary="s",
                published_date=datetime(2023, 1, 1),
                updated_date=datetime(2023, 1, 2),
                categories=["cs.AI"],
                pdf_url=f"https://arxiv.org/pdf/{pid}.pdf",
                abs_url=f"https://arxiv.org/abs/{pid}",
            )

    class FakeSvc:
        def __init__(self, *a, **k):
            pass

        def download_formats(self, paper, formats):  # type: ignore[override]
            return {"pdf": tmp_path / f"{paper.id}.pdf"}

    from src.domain.models.bookmark import Bookmark

    class FakeRepo:
        def __init__(self, *a, **k):
            pass

        def get_all_bookmarks(self):  # type: ignore[override]
            return [Bookmark(paper_id="2301.20001"), Bookmark(paper_id="2301.20002")]

    monkeypatch.setattr(dlmod, "ArXivAPIClient", FakeClient)
    monkeypatch.setattr(dlmod, "DownloadService", FakeSvc)
    monkeypatch.setattr(dlmod, "JsonBookmarkRepository", FakeRepo)

    res = runner.invoke(app, ["download", "batch", "--json"], env=env)
    assert res.exit_code == 0
    data = json.loads(res.stdout)
    assert isinstance(data, list) and len(data) >= 2
    assert "paper_id" in data[0] and "results" in data[0]
