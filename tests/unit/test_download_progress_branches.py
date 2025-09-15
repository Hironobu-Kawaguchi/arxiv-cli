"""
DownloadService の進捗表示ブランチ（show_progress=True）を通す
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
        # 空チャンクを含む（if not chunk 分岐を通す）
        data = [b"", b"%PDF-1.4\n%progress%"]
        return iter(data), sum(len(x) for x in data)

    def download_source(self, arxiv_id: str, stream: bool = False):  # type: ignore[override]
        parts = [b"", b"FAKE-TAR"]
        if stream:
            return iter(parts), sum(len(x) for x in parts)
        return data


def _paper() -> Paper:
    return Paper(
        id="2301.31337",
        title="Progress",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.31337.pdf",
        abs_url="https://arxiv.org/abs/2301.31337",
    )


def test_pdf_progress_branch(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": True},
    })

    svc = DownloadService(api_client=FakeAPI(), config_manager=cm)
    p = _paper()
    path = svc.download_pdf(p)
    assert path.exists()
    assert b"%progress%" in path.read_bytes()


def test_latex_progress_branch(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": True},
    })

    svc = DownloadService(api_client=FakeAPI(), config_manager=cm)
    p = _paper()
    tar_path = svc.download_latex(p)
    assert tar_path.exists()
