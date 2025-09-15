from __future__ import annotations

from typing import Optional

import typer

from ...application.services.search_service import SearchService
from ...infrastructure.apis.arxiv_api import SortDirection, SortOrder
from ..utils.formatter import print_papers


app = typer.Typer()


@app.command("run")
def search(
    query: str = typer.Argument(..., help="検索クエリ (例: 'machine learning')"),
    max_results: Optional[int] = typer.Option(None, "--max-results", help="最大件数"),
    sort_by: SortOrder = typer.Option(
        SortOrder.RELEVANCE, case_sensitive=False, help="ソートキー"
    ),
    sort_order: SortDirection = typer.Option(
        SortDirection.DESCENDING, case_sensitive=False, help="ソート順"
    ),
) -> None:
    """論文を検索して一覧表示する"""
    svc = SearchService()
    papers = svc.search(
        query=query, max_results=max_results, sort_by=sort_by, sort_order=sort_order
    )
    print_papers(papers)
