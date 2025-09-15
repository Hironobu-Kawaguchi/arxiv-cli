"""
検索サービス

ArXivAPI クライアントを用いて論文検索を提供するアプリケーションサービス。
アプリ設定の既定値を反映し、単純な検索インターフェースを提供する。
"""

from __future__ import annotations

from typing import List, Optional

from ...infrastructure.apis.arxiv_api import ArXivAPIClient, SortDirection, SortOrder
from ...infrastructure.storage.config_storage import ConfigManager, get_config_manager
from ...domain.models.paper import Paper


class SearchService:
    """論文検索サービス"""

    def __init__(
        self,
        api_client: Optional[ArXivAPIClient] = None,
        config_manager: Optional[ConfigManager] = None,
    ) -> None:
        self.api = api_client or ArXivAPIClient()
        self.config = config_manager or get_config_manager()

    def search(
        self,
        query: str,
        start: int = 0,
        max_results: Optional[int] = None,
        sort_by: SortOrder = SortOrder.RELEVANCE,
        sort_order: SortDirection = SortDirection.DESCENDING,
    ) -> List[Paper]:
        """
        論文を検索する

        Args:
            query: 検索クエリ文字列（例: "machine learning"）
            start: 開始オフセット
            max_results: 最大取得件数（未指定時は設定の既定値）
            sort_by: ソートキー
            sort_order: ソート順
        """
        if max_results is None:
            max_results = self.config.get_config().display.max_results

        return self.api.search_papers(
            query=query,
            start=start,
            max_results=max_results,
            sort_by=sort_by,
            sort_order=sort_order,
        )

