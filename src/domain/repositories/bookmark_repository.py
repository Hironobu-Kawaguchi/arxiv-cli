"""
ブックマークリポジトリインターフェース

ユーザーのブックマークデータの永続化と操作を抽象化するリポジトリパターンの実装。
具体的なストレージ（JSON、DB等）に依存しないインターフェースを提供する。
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Set

from ..models.bookmark import Bookmark


class BookmarkRepository(ABC):
    """
    ブックマークデータアクセスの抽象インターフェース

    具体的な実装クラスは infrastructure 層で提供される。
    ブックマークの作成、取得、更新、削除等の操作を抽象化する。
    """

    @abstractmethod
    def save_bookmark(self, bookmark: Bookmark) -> None:
        """
        ブックマークを保存する

        既存のブックマークが存在する場合は上書きされる。

        Args:
            bookmark: 保存するブックマークオブジェクト

        Raises:
            RepositoryError: 保存処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_bookmark(self, paper_id: str) -> Optional[Bookmark]:
        """
        論文IDでブックマークを取得する

        Args:
            paper_id: ArXiv ID

        Returns:
            ブックマークオブジェクト、存在しない場合はNone

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_all_bookmarks(self) -> List[Bookmark]:
        """
        すべてのブックマークを取得する

        Returns:
            ブックマークリスト（空の場合は空リスト）

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def delete_bookmark(self, paper_id: str) -> bool:
        """
        ブックマークを削除する

        Args:
            paper_id: ArXiv ID

        Returns:
            True: 削除成功、False: ブックマークが存在しなかった

        Raises:
            RepositoryError: 削除処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def exists(self, paper_id: str) -> bool:
        """
        ブックマークが存在するかチェックする

        Args:
            paper_id: ArXiv ID

        Returns:
            True: 存在する、False: 存在しない

        Raises:
            RepositoryError: チェック処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def search_by_tags(
        self, tags: List[str], match_all: bool = False
    ) -> List[Bookmark]:
        """
        タグでブックマークを検索する

        Args:
            tags: 検索対象のタグリスト
            match_all: True=すべてのタグにマッチ、False=いずれかのタグにマッチ

        Returns:
            検索結果のブックマークリスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def search_by_read_status(self, status: str) -> List[Bookmark]:
        """
        読了状況でブックマークを検索する

        Args:
            status: 読了状況（"unread", "reading", "read"）

        Returns:
            検索結果のブックマークリスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def search_by_rating(self, min_rating: int, max_rating: int = 5) -> List[Bookmark]:
        """
        評価範囲でブックマークを検索する

        Args:
            min_rating: 最小評価値
            max_rating: 最大評価値

        Returns:
            検索結果のブックマークリスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_bookmarks_by_download_status(self, is_downloaded: bool) -> List[Bookmark]:
        """
        ダウンロード状況でブックマークを取得する

        Args:
            is_downloaded: True=ダウンロード済み、False=未ダウンロード

        Returns:
            該当するブックマークリスト

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_all_tags(self) -> Set[str]:
        """
        すべてのブックマークで使用されているタグを取得する

        Returns:
            使用中のタグセット

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_bookmark_count(self) -> int:
        """
        ブックマークの総数を取得する

        Returns:
            ブックマーク数

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def get_bookmarks_by_date_range(
        self, from_date: Optional[str] = None, to_date: Optional[str] = None
    ) -> List[Bookmark]:
        """
        日付範囲でブックマークを取得する

        Args:
            from_date: 開始日（ISO形式文字列、オプション）
            to_date: 終了日（ISO形式文字列、オプション）

        Returns:
            該当するブックマークリスト

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def update_bookmark(self, bookmark: Bookmark) -> None:
        """
        既存のブックマークを更新する

        Args:
            bookmark: 更新するブックマークオブジェクト

        Raises:
            RepositoryError: 更新処理でエラーが発生した場合
            ValueError: 存在しないブックマークを更新しようとした場合
        """
        pass

    @abstractmethod
    def backup_bookmarks(self, backup_path: str) -> None:
        """
        ブックマークデータをバックアップする

        Args:
            backup_path: バックアップファイルのパス

        Raises:
            RepositoryError: バックアップ処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def restore_bookmarks(self, backup_path: str) -> int:
        """
        バックアップからブックマークデータを復元する

        Args:
            backup_path: バックアップファイルのパス

        Returns:
            復元されたブックマーク数

        Raises:
            RepositoryError: 復元処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def clear_all_bookmarks(self) -> int:
        """
        すべてのブックマークを削除する

        Returns:
            削除されたブックマーク数

        Raises:
            RepositoryError: 削除処理でエラーが発生した場合
        """
        pass


class BookmarkRepositoryError(Exception):
    """
    ブックマークリポジトリ操作でのエラー

    データ保存、読み込み、検索エラー等の
    ブックマークリポジトリ層で発生する例外のクラス。
    """

    def __init__(self, message: str, original_error: Optional[Exception] = None):
        """
        エラーを初期化する

        Args:
            message: エラーメッセージ
            original_error: 元の例外（オプション）
        """
        super().__init__(message)
        self.original_error = original_error

    def __str__(self) -> str:
        """エラー内容の文字列表現を返す"""
        if self.original_error:
            return f"{super().__str__()} (原因: {self.original_error})"
        return super().__str__()
