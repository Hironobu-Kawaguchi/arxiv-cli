"""
bookmark export の出力内容検証
"""

import json
from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_bookmark_export_contains_bookmarks(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    # 2件追加
    runner.invoke(app, ["bookmark", "add", "2301.a"], env=env)
    runner.invoke(app, ["bookmark", "add", "2301.b", "--tag", "ai"], env=env)

    out = tmp_path / "exp.json"
    res = runner.invoke(app, ["bookmark", "export", "--out", str(out)], env=env)
    assert res.exit_code == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert "bookmarks" in data and len(data["bookmarks"]) >= 2
    ids = {b["paper_id"] for b in data["bookmarks"]}
    assert {"2301.a", "2301.b"}.issubset(ids)

