"""
ユースケース: 論文検索
"""

from __future__ import annotations

from typing import List, Optional

from ..services.search_service import SearchService
from ...infrastructure.apis.arxiv_api import SortDirection, SortOrder
from ...domain.models.paper import Paper


def execute_search(
    query: str,
    start: int = 0,
    max_results: Optional[int] = None,
    sort_by: SortOrder = SortOrder.RELEVANCE,
    sort_order: SortDirection = SortDirection.DESCENDING,
    service: Optional[SearchService] = None,
) -> List[Paper]:
    """検索ユースケースの実行"""
    svc = service or SearchService()
    return svc.search(
        query=query,
        start=start,
        max_results=max_results,
        sort_by=sort_by,
        sort_order=sort_order,
    )

