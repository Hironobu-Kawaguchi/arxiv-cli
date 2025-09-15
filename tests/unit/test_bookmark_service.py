"""
BookmarkService のユニットテスト
"""

from pathlib import Path

from src.application.services.bookmark_service import BookmarkService
from src.infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from src.infrastructure.storage.config_storage import ConfigManager


def make_service(temp_dir: Path) -> BookmarkService:
    cm = ConfigManager(config_dir=temp_dir)
    cm.load_config()
    cm.update_config({
        "storage": {
            "bookmark_file": str((temp_dir / "bookmarks.json").as_posix())
        }
    })
    repo = JsonBookmarkRepository(config_manager=cm)
    return BookmarkService(repository=repo)


def test_bookmark_service_crud_and_tags(temp_dir):
    svc = make_service(temp_dir)

    bm = svc.add_bookmark("2301.99999", tags={"ai"})
    assert svc.get_bookmark("2301.99999") is not None

    svc.add_tag("2301.99999", "ml")
    tags = svc.get_all_tags()
    assert tags.issuperset({"ai", "ml"})

    svc.set_rating("2301.99999", 5)
    svc.set_read_status("2301.99999", "reading")

    listed = svc.list_bookmarks()
    assert any(b.paper_id == "2301.99999" for b in listed)

    removed = svc.delete_bookmark("2301.99999")
    assert removed is True
    assert svc.get_bookmark("2301.99999") is None

