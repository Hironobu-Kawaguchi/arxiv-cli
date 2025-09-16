from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator, Tuple

from src.application.services.download_service import DownloadService
from src.domain.models.author import Author
from src.domain.models.paper import Paper
from src.infrastructure.storage.config_storage import init_config_manager, get_config_manager


class StubAPIClient:
    paper = Paper(
        id="2401.11111",
        title="Reliable Download Pipelines for CLI Tooling",
        authors=[Author(name="Alice"), Author(name="Bob")],
        summary="Verifies download service integration with storage and history.",
        published_date=datetime(2024, 2, 1),
        updated_date=datetime(2024, 2, 2),
        categories=["cs.AI", "cs.SE"],
        pdf_url="https://arxiv.org/pdf/2401.11111.pdf",
        abs_url="https://arxiv.org/abs/2401.11111",
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:  # noqa: D401
        self._pdf_bytes = b"stub-pdf-content"

    def get_paper_by_id(self, paper_id: str) -> Paper | None:
        return self.paper if paper_id == self.paper.id else None

    def download_pdf_stream(self, paper: Paper) -> Tuple[Iterator[bytes], int]:
        return iter([self._pdf_bytes]), len(self._pdf_bytes)

    def download_pdf(self, paper: Paper) -> bytes:
        return self._pdf_bytes


def _configure(tmp_path: Path) -> tuple[Path, Path, Path]:
    config_dir = tmp_path / "cfg"
    config_dir.mkdir(parents=True, exist_ok=True)
    init_config_manager(config_dir)
    cm = get_config_manager()

    download_dir = tmp_path / "dl"
    history_file = tmp_path / "history.json"
    bookmark_file = tmp_path / "bookmarks.json"

    cm.update_config(
        {
            "storage": {
                "download_dir": str(download_dir),
                "history_file": str(history_file),
                "bookmark_file": str(bookmark_file),
            },
            "download": {
                "default_formats": ["pdf", "meta"],
                "create_subdirs": True,
                "overwrite_existing": True,
            },
            "display": {"show_progress": False},
        }
    )
    return download_dir, history_file, bookmark_file


def test_download_service_writes_files_and_history(tmp_path, monkeypatch):
    monkeypatch.setattr("src.infrastructure.storage.config_storage._config_manager", None)
    download_dir, history_file, _ = _configure(tmp_path)

    service = DownloadService(api_client=StubAPIClient(), config_manager=get_config_manager())
    result = service.download_formats(StubAPIClient.paper, ["pdf", "meta"])

    assert result["pdf"].exists()
    assert result["meta"].exists()

    with history_file.open(encoding="utf-8") as f:
        history_data = json.load(f)
    assert {entry["format"] for entry in history_data["records"]} == {"pdf", "meta"}

    pdf_path = download_dir / "pdf"
    meta_path = download_dir / "meta"
    assert pdf_path.exists() and meta_path.exists()
