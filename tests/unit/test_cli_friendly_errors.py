"""
friendly_errors デコレータの動作確認
"""

from pathlib import Path
from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_bookmark_tag_error_message(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    # 存在しないIDに対してタグ付け → ValueError をラップしてフレンドリー表示
    res = runner.invoke(app, ["bookmark", "tag", "add", "2301.noexist", "ai"], env=env)
    assert res.exit_code == 1
    assert "Error:" in res.stdout
    assert "ブックマークが見つかりません" in res.stdout


def test_download_pdf_not_found_message(tmp_path: Path, monkeypatch):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    # ArXivAPIClient.get_paper_by_id を None 返しに
    from src.cli.commands import download as dlmod

    class FakeClient:
        def get_paper_by_id(self, _):
            return None

    monkeypatch.setattr(dlmod, "ArXivAPIClient", FakeClient)

    res = runner.invoke(app, ["download", "pdf", "2301.none"], env=env)
    assert res.exit_code == 2
    assert "Paper not found: 2301.none" in res.stdout

