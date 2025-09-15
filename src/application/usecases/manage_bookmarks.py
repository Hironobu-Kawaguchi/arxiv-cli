"""
ユースケース: ブックマーク管理
"""

from __future__ import annotations

from typing import List, Optional, Set

from ..services.bookmark_service import BookmarkService
from ...domain.models.bookmark import Bookmark
from ...domain.repositories.bookmark_repository import BookmarkRepository


def add_bookmark(
    paper_id: str, repo: BookmarkRepository, tags: Optional[Set[str]] = None
) -> Bookmark:
    svc = BookmarkService(repository=repo)
    return svc.add_bookmark(paper_id, tags=tags)


def list_bookmarks(repo: BookmarkRepository) -> List[Bookmark]:
    svc = BookmarkService(repository=repo)
    return svc.list_bookmarks()


def remove_bookmark(paper_id: str, repo: BookmarkRepository) -> bool:
    svc = BookmarkService(repository=repo)
    return svc.delete_bookmark(paper_id)
