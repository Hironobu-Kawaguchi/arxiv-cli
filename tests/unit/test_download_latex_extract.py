"""
LaTeX ダウンロードの解凍テスト
"""

from io import BytesIO
import tarfile
from datetime import datetime
from pathlib import Path

from src.application.services.download_service import DownloadService
from src.domain.models.paper import Paper
from src.domain.models.author import Author
from src.infrastructure.storage.config_storage import ConfigManager


def make_tar_gz() -> bytes:
    buf = BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tf:
        data = b"\\documentclass{article}\\begin{document}Hi\\end{document}"
        info = tarfile.TarInfo(name="main.tex")
        info.size = len(data)
        tf.addfile(info, BytesIO(data))
    return buf.getvalue()


class FakeAPI:
    def download_source(self, arxiv_id: str, stream: bool = False):  # type: ignore[override]
        content = make_tar_gz()
        if stream:
            return iter([content]), len(content)
        return content


def make_paper() -> Paper:
    return Paper(
        id="2301.42424",
        title="LaTeX Example",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.42424.pdf",
        abs_url="https://arxiv.org/abs/2301.42424",
    )


def test_download_and_extract_latex(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
        "display": {"show_progress": False},
    })

    svc = DownloadService(api_client=FakeAPI(), config_manager=cm)
    paper = make_paper()
    tar_path = svc.download_latex(paper)

    assert tar_path.exists()
    # 解凍ディレクトリ確認
    extract_dir = tar_path.with_suffix("")
    if extract_dir.suffix == ".tar":
        extract_dir = extract_dir.with_suffix("")
    assert extract_dir.exists()
    assert (extract_dir / "main.tex").exists()

