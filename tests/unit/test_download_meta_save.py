"""
Meta(JSON) 保存のカバレッジ
"""

import json
from pathlib import Path
from datetime import datetime

from src.application.services.download_service import DownloadService
from src.domain.models.paper import Paper
from src.domain.models.author import Author
from src.infrastructure.storage.config_storage import ConfigManager


class DummyAPI:
    pass


def _paper() -> Paper:
    return Paper(
        id="2301.55550",
        title="Meta",
        authors=[Author(name="A")],
        summary="This is summary",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.55550.pdf",
        abs_url="https://arxiv.org/abs/2301.55550",
    )


def test_meta_save_content(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"download_dir": str((tmp_path / "dl").as_posix())},
        "download": {"overwrite_existing": True},
    })
    svc = DownloadService(api_client=DummyAPI(), config_manager=cm)
    p = _paper()
    paths = svc.download_formats(p, ["meta"])  # type: ignore[arg-type]
    meta_path = paths["meta"]
    data = json.loads(meta_path.read_text(encoding="utf-8"))
    assert data["id"] == p.id and data["summary"] == p.summary and "pdf_url" in data

