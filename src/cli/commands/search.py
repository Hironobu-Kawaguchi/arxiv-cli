from __future__ import annotations

from typing import Optional

import typer

from ...application.services.search_service import SearchService
from ...infrastructure.apis.arxiv_api import SortDirection, SortOrder
from ..utils.formatter import print_papers
from ..utils.formatter import print_paper_details, paper_to_dict
from ..utils.validator import validate_date
from ..utils.errors import friendly_errors


app = typer.Typer()


def build_query(
    query: Optional[str],
    author: Optional[str],
    category: Optional[str],
    from_date: Optional[str],
    to_date: Optional[str],
) -> str:
    parts = []
    if query:
        parts.append(query)
    if author:
        parts.append(f"au:{author}")
    if category:
        parts.append(f"cat:{category}")
    # arXiv は日付範囲フィルタに submittedDate を利用できる
    if from_date or to_date:
        # YYYYMMDD の形に変換
        def to_yyyymmdd(s: Optional[str]) -> Optional[str]:
            if not s:
                return None
            d = validate_date(s)
            return d.strftime("%Y%m%d")

        start = to_yyyymmdd(from_date) or "19000101"
        end = to_yyyymmdd(to_date) or "29991231"
        parts.append(f"submittedDate:[{start}000000 TO {end}235959]")

    return " ".join(parts) if parts else "all:electron"


@app.command("run")
@friendly_errors
def search(
    query: Optional[str] = typer.Argument(None, help="テキスト検索クエリ"),
    author: Optional[str] = typer.Option(None, "--author", "-a", help="著者名フィルタ"),
    category: Optional[str] = typer.Option(
        None, "--category", "-c", help="カテゴリ (例: cs.AI)"
    ),
    from_: Optional[str] = typer.Option(None, "--from", help="開始日 (YYYY-MM-DD)"),
    to: Optional[str] = typer.Option(None, "--to", help="終了日 (YYYY-MM-DD)"),
    page: int = typer.Option(1, "--page", min=1, help="ページ番号 (1始まり)"),
    page_size: int = typer.Option(
        10, "--page-size", min=1, max=100, help="ページサイズ"
    ),
    details: bool = typer.Option(False, "--details", help="詳細表示する"),
    columns: Optional[str] = typer.Option(None, "--columns", help="表示列（カンマ区切り）"),
    plain: bool = typer.Option(False, "--plain", help="プレーン出力（色/罫線なし）"),
    no_truncate: bool = typer.Option(False, "--no-truncate", help="省略しない"),
    json_: bool = typer.Option(False, "--json", help="JSON で出力する"),
    ndjson: bool = typer.Option(False, "--ndjson", help="改行区切りJSONで出力する"),
    sort_by: SortOrder = typer.Option(
        SortOrder.RELEVANCE, case_sensitive=False, help="ソートキー"
    ),
    sort_order: SortDirection = typer.Option(
        SortDirection.DESCENDING, case_sensitive=False, help="ソート順"
    ),
) -> None:
    """論文を検索して一覧表示する（著者/カテゴリ/日付範囲/ページ対応）"""
    svc = SearchService()
    q = build_query(query, author, category, from_, to)
    start = (page - 1) * page_size
    papers = svc.search(
        query=q,
        start=start,
        max_results=page_size,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    # JSON系が優先
    if json_ or ndjson:
        import json as _json

        items = [paper_to_dict(p) for p in papers]
        if json_:
            typer.echo(_json.dumps(items, ensure_ascii=False))
            return
        for obj in items:
            typer.echo(_json.dumps(obj, ensure_ascii=False))
        return

    if details:
        for p in papers:
            print_paper_details(p, plain=plain, no_truncate=no_truncate)
        return

    cols = [c.strip() for c in columns.split(",")] if columns else None
    print_papers(papers, columns=cols, plain=plain, no_truncate=no_truncate)
