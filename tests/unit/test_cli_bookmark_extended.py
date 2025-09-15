"""
ブックマーク CLI 拡張コマンドのテスト
"""

import json
import os
from pathlib import Path

from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_tag_add_and_remove(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    # 追加
    r1 = runner.invoke(app, ["bookmark", "add", "2301.abc01"], env=env)
    assert r1.exit_code == 0
    # タグ追加
    r2 = runner.invoke(app, ["bookmark", "tag", "add", "2301.abc01", "ai"], env=env)
    assert r2.exit_code == 0
    # 一覧にタグが出る
    r3 = runner.invoke(app, ["bookmark", "list"], env=env)
    assert "ai" in r3.stdout
    # タグ削除
    r4 = runner.invoke(app, ["bookmark", "tag", "remove", "2301.abc01", "ai"], env=env)
    assert r4.exit_code == 0


def test_search_and_export(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    # データ作成
    runner.invoke(app, ["bookmark", "add", "2301.aa001", "--tag", "ai"], env=env)
    runner.invoke(app, ["bookmark", "add", "2301.bb002", "--tag", "ml"], env=env)

    # タグ検索
    r = runner.invoke(app, ["bookmark", "search", "--tag", "ai"], env=env)
    assert r.exit_code == 0
    assert "2301.aa001" in r.stdout
    assert "2301.bb002" not in r.stdout

    # エクスポート
    out = tmp_path / "export.json"
    r2 = runner.invoke(app, ["bookmark", "export", "--out", str(out)], env=env)
    assert r2.exit_code == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert "bookmarks" in data and len(data["bookmarks"]) >= 2
