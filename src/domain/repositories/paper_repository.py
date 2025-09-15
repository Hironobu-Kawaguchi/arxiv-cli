"""
論文リポジトリインターフェース

論文データのアクセスと検索を抽象化するリポジトリパターンの実装。
具体的なデータソース（ArXiv API、キャッシュ等）に依存しないインターフェースを提供する。
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from ..models.paper import Paper


class PaperRepository(ABC):
    """
    論文データアクセスの抽象インターフェース

    具体的な実装クラスは infrastructure 層で提供される。
    検索、取得、キャッシュ等の論文データ操作を抽象化する。
    """

    @abstractmethod
    async def search_papers(
        self,
        query: str,
        max_results: int = 10,
        start: int = 0,
        sort_by: str = "relevance",
        sort_order: str = "descending",
    ) -> List[Paper]:
        """
        論文を検索する

        Args:
            query: 検索クエリ文字列
            max_results: 最大取得件数
            start: 検索開始位置（ページネーション用）
            sort_by: ソート基準（relevance, lastUpdatedDate, submittedDate）
            sort_order: ソート順（ascending, descending）

        Returns:
            検索結果の論文リスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def search_by_author(
        self, author_name: str, max_results: int = 10
    ) -> List[Paper]:
        """
        著者名で論文を検索する

        Args:
            author_name: 著者名
            max_results: 最大取得件数

        Returns:
            検索結果の論文リスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def search_by_category(
        self, category: str, max_results: int = 10
    ) -> List[Paper]:
        """
        カテゴリで論文を検索する

        Args:
            category: カテゴリ（例: "cs.AI", "cs.LG"）
            max_results: 最大取得件数

        Returns:
            検索結果の論文リスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def search_by_date_range(
        self,
        from_date: datetime,
        to_date: datetime,
        category: Optional[str] = None,
        max_results: int = 10,
    ) -> List[Paper]:
        """
        日付範囲で論文を検索する

        Args:
            from_date: 開始日時
            to_date: 終了日時
            category: 絞り込み用カテゴリ（オプション）
            max_results: 最大取得件数

        Returns:
            検索結果の論文リスト

        Raises:
            RepositoryError: 検索処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def get_paper_by_id(self, paper_id: str) -> Optional[Paper]:
        """
        論文IDで論文を取得する

        Args:
            paper_id: ArXiv ID

        Returns:
            論文オブジェクト、見つからない場合はNone

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def get_papers_by_ids(self, paper_ids: List[str]) -> List[Paper]:
        """
        複数の論文IDで論文を一括取得する

        Args:
            paper_ids: ArXiv IDのリスト

        Returns:
            論文オブジェクトのリスト（見つからないものは含まれない）

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def download_pdf(self, paper_id: str) -> bytes:
        """
        論文のPDFをダウンロードする

        Args:
            paper_id: ArXiv ID

        Returns:
            PDFデータ（バイナリ）

        Raises:
            RepositoryError: ダウンロード処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def download_source(self, paper_id: str) -> Optional[bytes]:
        """
        論文のソースファイル（LaTeX等）をダウンロードする

        Args:
            paper_id: ArXiv ID

        Returns:
            ソースファイルデータ（バイナリ）、利用不可の場合はNone

        Raises:
            RepositoryError: ダウンロード処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def get_abstract_text(self, paper_id: str) -> Optional[str]:
        """
        論文のAbstractテキストを取得する

        Args:
            paper_id: ArXiv ID

        Returns:
            Abstractテキスト、取得できない場合はNone

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    async def get_metadata(self, paper_id: str) -> Optional[dict]:
        """
        論文の詳細メタデータを取得する

        Args:
            paper_id: ArXiv ID

        Returns:
            メタデータ辞書、取得できない場合はNone

        Raises:
            RepositoryError: 取得処理でエラーが発生した場合
        """
        pass

    @abstractmethod
    def is_cached(self, paper_id: str) -> bool:
        """
        論文データがキャッシュされているかチェックする

        Args:
            paper_id: ArXiv ID

        Returns:
            True: キャッシュあり、False: キャッシュなし
        """
        pass

    @abstractmethod
    def clear_cache(self, paper_id: Optional[str] = None) -> None:
        """
        キャッシュをクリアする

        Args:
            paper_id: 特定の論文IDのキャッシュをクリア。Noneの場合は全キャッシュをクリア
        """
        pass


class RepositoryError(Exception):
    """
    リポジトリ操作でのエラー

    データアクセス、ネットワーク通信、解析エラー等の
    リポジトリ層で発生する例外の基底クラス。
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
