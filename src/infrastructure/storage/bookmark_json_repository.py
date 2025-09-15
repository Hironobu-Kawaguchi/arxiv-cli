"""
JSON 実装のブックマークリポジトリ

設定で指定された `~/.arxiv-cli/bookmarks.json` を用いて、
Bookmark ドメインモデルの永続化・検索・バックアップを提供する。
"""

from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, TypedDict, cast

from .json_storage import JsonStorage, StorageError
from .config_storage import ConfigManager, get_config_manager
from ..logging.logger import get_logger
from ...domain.models.bookmark import Bookmark
from ...domain.repositories.bookmark_repository import (
    BookmarkRepository,
    BookmarkRepositoryError,
)


class _BookmarksPayload(TypedDict):
    bookmarks: List[Dict[str, Any]]


class JsonBookmarkRepository(BookmarkRepository):
    """
    JSON ファイルベースのブックマークリポジトリ実装
    """

    def __init__(
        self,
        config_manager: Optional[ConfigManager] = None,
        storage_path: Optional[Path] = None,
    ) -> None:
        self._config = config_manager or get_config_manager()
        self._file: Path = storage_path or self._config.get_bookmark_file()
        self._storage = JsonStorage(self._file)
        self._logger = get_logger().get_app_logger()

    # 内部ユーティリティ -------------------------------------------------
    def _load_all(self) -> Dict[str, Bookmark]:
        raw = cast(_BookmarksPayload, self._storage.load(default={"bookmarks": []}))
        try:
            items = raw.get("bookmarks", [])  # type: ignore[assignment]
        except AttributeError as e:
            raise BookmarkRepositoryError("bookmarks.json の構造が不正です", e)

        result: Dict[str, Bookmark] = {}
        for item in items:
            try:
                bm = Bookmark.from_dict(item)
                result[bm.paper_id] = bm
            except Exception as e:  # 壊れた 1 件はスキップ
                self._logger.warning(f"ブックマークエントリの読み込み失敗: {e}")
                continue
        return result

    def _save_all(self, data: Dict[str, Bookmark]) -> None:
        payload = {"bookmarks": [b.to_dict() for b in data.values()]}
        self._storage.save(payload)

    # インターフェース実装 -----------------------------------------------
    def save_bookmark(self, bookmark: Bookmark) -> None:
        try:
            data = self._load_all()
            data[bookmark.paper_id] = bookmark
            self._save_all(data)
        except StorageError as e:
            raise BookmarkRepositoryError("ブックマークの保存に失敗しました", e)

    def get_bookmark(self, paper_id: str) -> Optional[Bookmark]:
        try:
            data = self._load_all()
            return data.get(paper_id)
        except StorageError as e:
            raise BookmarkRepositoryError("ブックマークの取得に失敗しました", e)

    def get_all_bookmarks(self) -> List[Bookmark]:
        try:
            return list(self._load_all().values())
        except StorageError as e:
            raise BookmarkRepositoryError("ブックマーク一覧の取得に失敗しました", e)

    def delete_bookmark(self, paper_id: str) -> bool:
        try:
            data = self._load_all()
            existed = paper_id in data
            if existed:
                del data[paper_id]
                self._save_all(data)
            return existed
        except StorageError as e:
            raise BookmarkRepositoryError("ブックマークの削除に失敗しました", e)

    def exists(self, paper_id: str) -> bool:
        try:
            return self.get_bookmark(paper_id) is not None
        except BookmarkRepositoryError:
            raise

    def search_by_tags(
        self, tags: List[str], match_all: bool = False
    ) -> List[Bookmark]:
        tag_set = {t.strip().lower() for t in tags if t and t.strip()}
        if not tag_set:
            return self.get_all_bookmarks()

        results: List[Bookmark] = []
        for bm in self.get_all_bookmarks():
            if match_all:
                if tag_set.issubset(bm.tags):
                    results.append(bm)
            else:
                if bm.tags.intersection(tag_set):
                    results.append(bm)
        return results

    def search_by_read_status(self, status: str) -> List[Bookmark]:
        return [bm for bm in self.get_all_bookmarks() if bm.read_status == status]

    def search_by_rating(self, min_rating: int, max_rating: int = 5) -> List[Bookmark]:
        results: List[Bookmark] = []
        for bm in self.get_all_bookmarks():
            if bm.rating is None:
                continue
            if min_rating <= bm.rating <= max_rating:
                results.append(bm)
        return results

    def get_bookmarks_by_download_status(self, is_downloaded: bool) -> List[Bookmark]:
        return [
            bm for bm in self.get_all_bookmarks() if bm.is_downloaded == is_downloaded
        ]

    def get_all_tags(self) -> Set[str]:
        tags: Set[str] = set()
        for bm in self.get_all_bookmarks():
            tags.update(bm.tags)
        return tags

    def get_bookmark_count(self) -> int:
        return len(self.get_all_bookmarks())

    def get_bookmarks_by_date_range(
        self, from_date: Optional[str] = None, to_date: Optional[str] = None
    ) -> List[Bookmark]:
        def to_dt(v: Optional[str]) -> Optional[datetime]:
            return datetime.fromisoformat(v) if v else None

        from_dt = to_dt(from_date)
        to_dt_val = to_dt(to_date)

        results: List[Bookmark] = []
        for bm in self.get_all_bookmarks():
            d = bm.saved_date
            if from_dt and d < from_dt:
                continue
            if to_dt_val and d > to_dt_val:
                continue
            results.append(bm)
        return results

    def update_bookmark(self, bookmark: Bookmark) -> None:
        try:
            data = self._load_all()
            if bookmark.paper_id not in data:
                raise BookmarkRepositoryError(
                    "存在しないブックマークの更新はできません"
                )
            data[bookmark.paper_id] = bookmark
            self._save_all(data)
        except StorageError as e:
            raise BookmarkRepositoryError("ブックマークの更新に失敗しました", e)

    def backup_bookmarks(self, backup_path: str) -> None:
        try:
            data = self._load_all()
            payload = {"bookmarks": [b.to_dict() for b in data.values()]}
            JsonStorage(Path(backup_path)).save(payload)
        except StorageError as e:
            raise BookmarkRepositoryError("バックアップに失敗しました", e)

    def restore_bookmarks(self, backup_path: str) -> int:
        try:
            backup = cast(
                _BookmarksPayload,
                JsonStorage(Path(backup_path)).load(default={"bookmarks": []}),
            )
            items = backup.get("bookmarks", [])
            data: Dict[str, Bookmark] = {}
            for item in items:
                bm = Bookmark.from_dict(item)
                data[bm.paper_id] = bm
            self._save_all(data)
            return len(data)
        except StorageError as e:
            raise BookmarkRepositoryError("復元に失敗しました", e)
        except Exception as e:
            raise BookmarkRepositoryError("バックアップファイルの内容が不正です", e)

    def clear_all_bookmarks(self) -> int:
        try:
            count = self.get_bookmark_count()
            self._save_all({})
            return count
        except StorageError as e:
            raise BookmarkRepositoryError("全削除に失敗しました", e)
