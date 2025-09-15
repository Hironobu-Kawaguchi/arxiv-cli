"""
ブックマークリポジトリ（JSON実装）のユニットテスト
"""

from datetime import datetime, timedelta
from pathlib import Path
from typing import List

import pytest

from src.infrastructure.storage.config_storage import ConfigManager
from src.infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from src.domain.models.bookmark import Bookmark


def make_repo(temp_dir: Path) -> JsonBookmarkRepository:
    cm = ConfigManager(config_dir=temp_dir)
    # ストレージパスをテスト用に上書き
    cm.load_config()
    cm.update_config(
        {"storage": {"bookmark_file": str((temp_dir / "bookmarks.json").as_posix())}}
    )
    return JsonBookmarkRepository(config_manager=cm)


def sample_bookmarks() -> List[Bookmark]:
    now = datetime.now()
    return [
        Bookmark(
            paper_id="2301.00001",
            tags={"ai", "nlp"},
            rating=5,
            read_status="read",
            saved_date=now - timedelta(days=2),
            is_downloaded=True,
            download_formats={"pdf"},
        ),
        Bookmark(
            paper_id="2301.00002",
            tags={"ml"},
            rating=3,
            read_status="reading",
            saved_date=now - timedelta(days=10),
        ),
        Bookmark(
            paper_id="2301.00003",
            tags={"ai"},
            rating=None,
            read_status="unread",
            saved_date=now - timedelta(days=30),
        ),
    ]


class TestJsonBookmarkRepository:
    def test_save_get_and_exists(self, temp_dir):
        repo = make_repo(temp_dir)
        bm = Bookmark(paper_id="2301.12345", tags={"ai"})

        repo.save_bookmark(bm)
        loaded = repo.get_bookmark("2301.12345")
        assert loaded is not None
        assert loaded.paper_id == bm.paper_id
        assert repo.exists("2301.12345") is True

    def test_update_and_delete(self, temp_dir):
        repo = make_repo(temp_dir)
        bm = Bookmark(paper_id="2301.12345")
        repo.save_bookmark(bm)

        bm.set_read_status("reading")
        repo.update_bookmark(bm)
        assert repo.get_bookmark("2301.12345").read_status == "reading"  # type: ignore[union-attr]

        removed = repo.delete_bookmark("2301.12345")
        assert removed is True
        assert repo.get_bookmark("2301.12345") is None

    def test_get_all_and_count_and_tags(self, temp_dir):
        repo = make_repo(temp_dir)
        for bm in sample_bookmarks():
            repo.save_bookmark(bm)

        all_bm = repo.get_all_bookmarks()
        assert len(all_bm) == 3
        assert repo.get_bookmark_count() == 3

        tags = repo.get_all_tags()
        # ai, nlp, ml の 3 種類
        assert tags.issuperset({"ai", "nlp", "ml"})

    def test_searches(self, temp_dir):
        repo = make_repo(temp_dir)
        for bm in sample_bookmarks():
            repo.save_bookmark(bm)

        # タグ検索
        ai_bms = repo.search_by_tags(["ai"])
        assert {b.paper_id for b in ai_bms} == {"2301.00001", "2301.00003"}

        # 読了状態
        read_bms = repo.search_by_read_status("read")
        assert {b.paper_id for b in read_bms} == {"2301.00001"}

        # レーティング範囲
        mid_bms = repo.search_by_rating(3, 4)
        assert {b.paper_id for b in mid_bms} == {"2301.00002"}

        # ダウンロード状況
        dl_bms = repo.get_bookmarks_by_download_status(True)
        assert {b.paper_id for b in dl_bms} == {"2301.00001"}

        # 期間
        now = datetime.now()
        recent = repo.get_bookmarks_by_date_range(
            from_date=(now - timedelta(days=5)).isoformat(), to_date=None
        )
        assert {b.paper_id for b in recent} == {"2301.00001"}

    def test_backup_and_restore_and_clear(self, temp_dir):
        repo = make_repo(temp_dir)
        for bm in sample_bookmarks():
            repo.save_bookmark(bm)

        backup_path = temp_dir / "backup.json"
        repo.backup_bookmarks(str(backup_path))
        assert backup_path.exists()

        # クリア
        removed = repo.clear_all_bookmarks()
        assert removed == 3
        assert repo.get_bookmark_count() == 0

        # 復元
        restored = repo.restore_bookmarks(str(backup_path))
        assert restored == 3
        assert repo.get_bookmark_count() == 3
