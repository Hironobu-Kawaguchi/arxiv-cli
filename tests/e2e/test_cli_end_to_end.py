from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, Iterator, Tuple

from typer.testing import CliRunner

from src.cli.main import app
from src.domain.models.author import Author
from src.domain.models.paper import Paper
from src.infrastructure.storage.config_storage import init_config_manager, get_config_manager


class FakeAPIClient:
    """Offline arXiv API stub for end-to-end CLI tests."""

    _paper = Paper(
        id="2301.42424",
        title="An Empirical Study of CLI Rendering for ArXiv Tools",
        authors=[Author(name="Alice"), Author(name="Bob"), Author(name="Carol")],
        summary="Demonstrates formatting and download flows in a controlled environment.",
        published_date=datetime(2024, 1, 5),
        updated_date=datetime(2024, 1, 10),
        categories=["cs.AI", "cs.CL", "cs.IR"],
        pdf_url="https://arxiv.org/pdf/2301.42424.pdf",
        abs_url="https://arxiv.org/abs/2301.42424",
    )

    def __init__(self, *args: Any, **kwargs: Any) -> None:  # noqa: D401 - match signature
        self._pdf_bytes = b"%PDF-1.4 fake test pdf for cli\n"

    def search_papers(
        self,
        *,
        query: str,
        start: int,
        max_results: int,
        sort_by: Any,
        sort_order: Any,
    ) -> Iterable[Paper]:
        return [self._paper]

    def get_paper_by_id(self, paper_id: str) -> Paper | None:
        return self._paper if paper_id == self._paper.id else None

    def download_pdf_stream(self, paper: Paper) -> Tuple[Iterator[bytes], int]:
        return iter([self._pdf_bytes]), len(self._pdf_bytes)

    def download_pdf(self, paper: Paper) -> bytes:
        return self._pdf_bytes

    def download_source(
        self,
        paper_id: str,
        *,
        stream: bool = True,
    ) -> Tuple[Iterator[bytes], int] | bytes:
        tar_bytes = b"fake-tar-content"
        if stream:
            return iter([tar_bytes]), len(tar_bytes)
        return tar_bytes


runner = CliRunner()


def _prepare_config(tmp_path: Path) -> Tuple[Dict[str, str], Path, Path, Path]:
    config_dir = tmp_path / "config"
    config_dir.mkdir(parents=True, exist_ok=True)

    init_config_manager(config_dir)
    cm = get_config_manager()

    downloads_dir = tmp_path / "downloads"
    history_file = tmp_path / "history.json"
    bookmark_file = tmp_path / "bookmarks.json"
    cache_dir = tmp_path / "cache"

    cm.update_config(
        {
            "storage": {
                "download_dir": str(downloads_dir),
                "bookmark_file": str(bookmark_file),
                "history_file": str(history_file),
                "cache_dir": str(cache_dir),
            },
            "download": {
                "default_formats": ["pdf", "meta"],
                "create_subdirs": True,
                "overwrite_existing": True,
            },
            "display": {
                "show_progress": False,
            },
        }
    )

    return (
        {"ARXIV_CLI_CONFIG_DIR": str(config_dir)},
        downloads_dir,
        bookmark_file,
        history_file,
    )


def test_cli_end_to_end_download_flow(tmp_path, monkeypatch):
    monkeypatch.setattr("src.infrastructure.storage.config_storage._config_manager", None)
    env, downloads_root, bookmark_path, history_path = _prepare_config(tmp_path)

    monkeypatch.setattr(
        "src.application.services.search_service.ArXivAPIClient",
        FakeAPIClient,
    )
    monkeypatch.setattr("src.cli.commands.download.ArXivAPIClient", FakeAPIClient)
    monkeypatch.setattr(
        "src.application.services.download_service.ArXivAPIClient",
        FakeAPIClient,
    )

    paper_id = FakeAPIClient._paper.id

    result = runner.invoke(app, ["search", "run", "cli rendering", "--plain"], env=env)
    assert result.exit_code == 0
    assert paper_id in result.stdout

    add_res = runner.invoke(
        app,
        ["bookmark", "add", paper_id, "--tag", "e2e"],
        env=env,
    )
    assert add_res.exit_code == 0

    dl_res = runner.invoke(
        app,
        [
            "download",
            "run",
            paper_id,
            "--format",
            "pdf",
            "--format",
            "meta",
            "--plain",
        ],
        env=env,
    )
    assert dl_res.exit_code == 0
    assert "pdf" in dl_res.stdout.lower()

    pdf_files = list((downloads_root / "pdf").glob("*.pdf"))
    meta_files = list((downloads_root / "meta").glob("*.json"))
    assert pdf_files and meta_files

    bookmarks_data = json.loads(bookmark_path.read_text(encoding="utf-8"))
    assert bookmarks_data["bookmarks"][0]["paper_id"] == paper_id
    history_data = json.loads(history_path.read_text(encoding="utf-8"))
    formats = {entry["format"] for entry in history_data["records"]}
    assert {"pdf", "meta"}.issubset(formats)

    history_res = runner.invoke(
        app,
        ["download", "history", "list", "--plain"],
        env=env,
    )
    assert history_res.exit_code == 0
    assert paper_id in history_res.stdout

    list_res = runner.invoke(app, ["bookmark", "list", "--plain"], env=env)
    assert list_res.exit_code == 0
    assert paper_id in list_res.stdout
    assert "e2e" in list_res.stdout
