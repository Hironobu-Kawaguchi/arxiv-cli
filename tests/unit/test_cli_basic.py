"""
CLI 基本テスト

Typer の CliRunner を使って --help と bookmark サブコマンドの
基本動作（追加→一覧）を検証する。実ファイル書き込みは一時ディレクトリ配下。
"""

import os
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "ArXiv" in result.stdout


def test_bookmark_add_and_list(tmp_path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    # add
    r1 = runner.invoke(app, ["bookmark", "add", "2301.99999", "--tag", "ai"], env=env)
    assert r1.exit_code == 0
    # list
    r2 = runner.invoke(app, ["bookmark", "list"], env=env)
    assert r2.exit_code == 0
    assert "2301.99999" in r2.stdout
    assert "ai" in r2.stdout
