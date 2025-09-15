"""
PDF ストリーミングダウンロードのテスト（メモリ効率化経路）
"""

from pathlib import Path
from datetime import datetime
from typing import Iterator, Tuple

from src.application.services.download_service import DownloadService
from src.domain.models.paper import Paper
from src.domain.models.author import Author
from src.infrastructure.storage.config_storage import ConfigManager


class FakeAPI:
    def download_pdf_stream(self, paper: Paper) -> Tuple[Iterator[bytes], int]:  # type: ignore[override]
        data = b"%PDF-1.4\n%stream%"
        return iter([data]), len(data)

    def download_pdf(self, paper: Paper) -> bytes:  # fallback 未使用
        return b"%PDF-1.4\n%fallback%"


def make_paper() -> Paper:
    return Paper(
        id="2301.88888",
        title="Stream PDF",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.88888.pdf",
        abs_url="https://arxiv.org/abs/2301.88888",
    )


def test_download_pdf_stream_to_file(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": False},
    })

    svc = DownloadService(api_client=FakeAPI(), config_manager=cm)
    paper = make_paper()
    path = svc.download_pdf(paper)
    assert path.exists()
    assert b"%stream%" in path.read_bytes()

