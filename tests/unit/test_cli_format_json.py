"""
CLI JSON/NDJSON 出力の検証
"""

import json
from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_search_json_output(tmp_path: Path, monkeypatch):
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
                    id="2301.20001",
                    title="JSON Test",
                    authors=[Author(name="A")],
                    summary="s",
                    published_date=datetime(2023, 1, 1),
                    updated_date=datetime(2023, 1, 2),
                    categories=["cs.AI"],
                    pdf_url="https://arxiv.org/pdf/2301.20001.pdf",
                    abs_url="https://arxiv.org/abs/2301.20001",
                )
            ]

    monkeypatch.setattr(scmd, "SearchService", FakeService)

    res = runner.invoke(app, ["search", "run", "term", "--json"], env=env)
    assert res.exit_code == 0
    data = json.loads(res.stdout)
    assert data[0]["id"] == "2301.20001"


def test_bookmark_list_ndjson_output(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    runner.invoke(app, ["bookmark", "add", "2301.z1"], env=env)
    runner.invoke(app, ["bookmark", "add", "2301.z2", "--tag", "ai"], env=env)

    res = runner.invoke(app, ["bookmark", "list", "--ndjson"], env=env)
    assert res.exit_code == 0
    lines = [l for l in res.stdout.splitlines() if l.strip()]
    assert len(lines) >= 2
    objs = [json.loads(l) for l in lines]
    ids = {o["paper_id"] for o in objs}
    assert "2301.z1" in ids and "2301.z2" in ids

