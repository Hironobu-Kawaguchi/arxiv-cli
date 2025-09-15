"""
DownloadService のユニットテスト
"""

from pathlib import Path
from datetime import datetime

from src.application.services.download_service import DownloadService
from src.infrastructure.apis.arxiv_api import ArXivAPIClient
from src.infrastructure.storage.config_storage import ConfigManager
from src.domain.models.paper import Paper
from src.domain.models.author import Author


class FakeClient(ArXivAPIClient):
    def __init__(self) -> None:
        pass

    def download_pdf(self, paper: Paper) -> bytes:  # type: ignore[override]
        return b"%PDF-1.4\n%fake"


def make_paper() -> Paper:
    return Paper(
        id="2301.12345",
        title="My Test Paper",
        authors=[Author(name="John Doe")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
        abs_url="https://arxiv.org/abs/2301.12345",
    )


def test_download_pdf_saves_file(temp_dir: Path):
    cm = ConfigManager(config_dir=temp_dir)
    cm.load_config()
    # 設定上書き: ダウンロードディレクトリを temp に
    cm.update_config(
        {
            "storage": {"download_dir": str((temp_dir / "dl").as_posix())},
            "download": {"create_subdirs": True, "overwrite_existing": True},
        }
    )

    svc = DownloadService(api_client=FakeClient(), config_manager=cm)
    paper = make_paper()
    path = svc.download_pdf(paper)

    assert path.exists()
    assert path.read_bytes().startswith(b"%PDF")
