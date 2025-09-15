"""
リポジトリインターフェースパッケージ

ドメイン層のリポジトリインターフェースを提供する。
具体的な実装は infrastructure 層で行われる。
"""

from .bookmark_repository import BookmarkRepository, BookmarkRepositoryError
from .paper_repository import PaperRepository, RepositoryError

__all__ = [
    "PaperRepository",
    "BookmarkRepository",
    "RepositoryError",
    "BookmarkRepositoryError",
]
