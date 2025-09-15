"""
DownloadService のフォールバック経路を検証
"""

from pathlib import Path
from datetime import datetime

from src.application.services.download_service import DownloadService
from src.domain.models.paper import Paper
from src.domain.models.author import Author
from src.infrastructure.storage.config_storage import ConfigManager


class FakeAPIStreamFail:
    def download_pdf_stream(self, paper):  # type: ignore[override]
        raise Exception("stream error")

    def download_pdf(self, paper):  # type: ignore[override]
        return b"%PDF-1.4\n%fallback%"

    def download_source(self, arxiv_id: str, stream: bool = False):  # type: ignore[override]
        if stream:
            raise Exception("stream error")
        return b"fake-tar"


def _paper() -> Paper:
    return Paper(
        id="2301.42424",
        title="X",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.42424.pdf",
        abs_url="https://arxiv.org/abs/2301.42424",
    )


def test_pdf_fallback_to_nonstream(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": False},
    })
    svc = DownloadService(api_client=FakeAPIStreamFail(), config_manager=cm)
    p = _paper()
    path = svc.download_pdf(p)
    assert path.exists()
    assert b"%fallback%" in path.read_bytes()


def test_latex_fallback_to_nonstream(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": False},
    })
    svc = DownloadService(api_client=FakeAPIStreamFail(), config_manager=cm)
    p = _paper()
    tar_path = svc.download_latex(p)
    assert tar_path.exists()

