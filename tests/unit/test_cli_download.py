"""
CLI ダウンロード拡張のテスト

ArXivAPIClient をモックしネットワーク無しで検証。
"""

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from typer.testing import CliRunner

from src.cli.main import app
from src.domain.models.paper import Paper
from src.domain.models.author import Author


runner = CliRunner()


def _paper() -> Paper:
    return Paper(
        id="2301.55555",
        title="DL",
        authors=[Author(name="A")],
        summary="abstract text",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.55555.pdf",
        abs_url="https://arxiv.org/abs/2301.55555",
    )


def test_download_run_multi_formats(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    class FakeClient:
        def get_paper_by_id(self, _):
            return _paper()

        def download_pdf(self, paper):
            return b"%PDF-1.4\n%fake"

        def download_source(self, arxiv_id, stream=False):
            if stream:
                class _Resp:
                    def __iter__(self):
                        yield b"fake-tar"

                return iter([b"fake-tar"]), 9
            return b"fake-tar"

    with patch("src.cli.commands.download.ArXivAPIClient", FakeClient):
        r = runner.invoke(
            app,
            ["download", "run", "2301.55555", "--format", "pdf", "--format", "meta", "--format", "latex"],
            env=env,
        )
        assert r.exit_code == 0
        # 簡易確認: 出力に各フォーマット名が含まれる
        assert "pdf:" in r.stdout and "meta:" in r.stdout and "latex:" in r.stdout
