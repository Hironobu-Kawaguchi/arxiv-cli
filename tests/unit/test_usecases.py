"""
アプリケーションユースケースの薄い委譲テスト
"""

from pathlib import Path
from datetime import datetime

from src.application.usecases.search_papers import execute_search
from src.application.usecases.manage_bookmarks import add_bookmark, list_bookmarks
from src.application.usecases.download_paper import download_pdf
from src.application.services.search_service import SearchService
from src.application.services.download_service import DownloadService
from src.infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from src.infrastructure.storage.config_storage import ConfigManager
from src.domain.models.paper import Paper
from src.domain.models.author import Author


class DummySearch(SearchService):
    def __init__(self):
        pass

    def search(self, *args, **kwargs):  # type: ignore[override]
        return []


class DummyDownload(DownloadService):
    def __init__(self):
        pass

    def download_pdf(self, paper):  # type: ignore[override]
        return Path("/tmp/test.pdf")


def make_paper() -> Paper:
    return Paper(
        id="2301.77777",
        title="X",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.77777.pdf",
        abs_url="https://arxiv.org/abs/2301.77777",
    )


def test_execute_search_delegates():
    results = execute_search("q", service=DummySearch())
    assert results == []


def test_manage_bookmarks_usecases(temp_dir: Path):
    cm = ConfigManager(config_dir=temp_dir)
    cm.load_config()
    cm.update_config({
        "storage": {"bookmark_file": str((temp_dir / "bm.json").as_posix())}
    })
    repo = JsonBookmarkRepository(config_manager=cm)

    add_bookmark("2301.22222", repo)
    items = list_bookmarks(repo)
    assert len(items) == 1


def test_download_pdf_usecase():
    p = make_paper()
    path = download_pdf(p, service=DummyDownload())
    assert str(path).endswith("test.pdf")

