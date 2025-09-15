"""
ブックマーク管理サービス

ブックマークの追加/更新/削除や検索を提供するアプリケーションサービス。
ドメインの `BookmarkRepository` を用いる。
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Set
import json
from pathlib import Path

from ...domain.models.bookmark import Bookmark
from ...domain.repositories.bookmark_repository import BookmarkRepository


class BookmarkService:
    """ブックマーク管理サービス"""

    def __init__(self, repository: BookmarkRepository) -> None:
        self.repo = repository

    # CRUD -----------------------------------------------------------------
    def add_bookmark(self, paper_id: str, tags: Optional[Set[str]] = None) -> Bookmark:
        bookmark = Bookmark(paper_id=paper_id, tags=tags or set())
        self.repo.save_bookmark(bookmark)
        return bookmark

    def get_bookmark(self, paper_id: str) -> Optional[Bookmark]:
        return self.repo.get_bookmark(paper_id)

    def list_bookmarks(self) -> List[Bookmark]:
        return self.repo.get_all_bookmarks()

    def delete_bookmark(self, paper_id: str) -> bool:
        return self.repo.delete_bookmark(paper_id)

    # Update helpers --------------------------------------------------------
    def add_tag(self, paper_id: str, tag: str) -> bool:
        bm = self._require(paper_id)
        changed = bm.add_tag(tag)
        self.repo.update_bookmark(bm)
        return changed

    def remove_tag(self, paper_id: str, tag: str) -> bool:
        bm = self._require(paper_id)
        changed = bm.remove_tag(tag)
        self.repo.update_bookmark(bm)
        return changed

    def set_rating(self, paper_id: str, rating: Optional[int]) -> None:
        bm = self._require(paper_id)
        bm.set_rating(rating)
        self.repo.update_bookmark(bm)

    def set_read_status(self, paper_id: str, status: str) -> None:
        bm = self._require(paper_id)
        bm.set_read_status(status)
        self.repo.update_bookmark(bm)

    # Queries ---------------------------------------------------------------
    def search_by_tags(
        self, tags: List[str], match_all: bool = False
    ) -> List[Bookmark]:
        return self.repo.search_by_tags(tags, match_all=match_all)

    def get_all_tags(self) -> Set[str]:
        return self.repo.get_all_tags()

    def search_by_status(self, status: str) -> List[Bookmark]:
        return self.repo.search_by_read_status(status)

    def search_by_rating(self, min_rating: int, max_rating: int = 5) -> List[Bookmark]:
        return self.repo.search_by_rating(min_rating, max_rating)

    def search_by_downloaded(self, downloaded: bool) -> List[Bookmark]:
        return self.repo.get_bookmarks_by_download_status(downloaded)

    def export_to_json(self, out_path: Path) -> int:
        """すべてのブックマークを JSON に書き出す"""
        data: Dict[str, Any] = {
            "bookmarks": [b.to_dict() for b in self.repo.get_all_bookmarks()]
        }
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        return len(data["bookmarks"])  # type: ignore[return-value]

    # ----------------------------------------------------------------------
    def _require(self, paper_id: str) -> Bookmark:
        bm = self.repo.get_bookmark(paper_id)
        if bm is None:
            raise ValueError(f"ブックマークが見つかりません: {paper_id}")
        return bm
