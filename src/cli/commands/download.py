from __future__ import annotations

from typing import List

import typer

from ...application.services.download_service import DownloadService
from ...infrastructure.apis.arxiv_api import ArXivAPIClient
from ...infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from ...infrastructure.storage.config_storage import get_config_manager
from ...domain.models.paper import Paper
from ..utils.formatter import print_info
from ..utils.errors import friendly_errors
from ...infrastructure.storage.download_history import DownloadHistoryManager


app = typer.Typer()


@app.command("pdf")
@friendly_errors
def pdf(paper_id: str) -> None:
    """指定 ID の論文 PDF をダウンロードする"""
    api = ArXivAPIClient()
    paper: Paper | None = api.get_paper_by_id(paper_id)
    if paper is None:
        typer.echo(f"Paper not found: {paper_id}")
        raise typer.Exit(code=2)
    svc = DownloadService(api_client=api)
    path = svc.download_pdf(paper)
    print_info(f"Saved: {path}")


@app.command("run")
@friendly_errors
def run(
    paper_id: str,
    format: List[str] = typer.Option(  # noqa: A002 - format is CLI option name
        ["pdf", "meta", "latex"], "--format", "-f", help="ダウンロードフォーマット（pdf/meta/latex、複数指定可）"
    ),
) -> None:
    """指定 ID の論文を複数フォーマットでダウンロードする"""
    api = ArXivAPIClient()
    paper: Paper | None = api.get_paper_by_id(paper_id)
    if paper is None:
        typer.echo(f"Paper not found: {paper_id}")
        raise typer.Exit(code=2)
    svc = DownloadService(api_client=api)
    results = svc.download_formats(paper, formats=format)
    for k, p in results.items():
        print_info(f"{k}: {p}")


@app.command("batch")
@friendly_errors
def batch(
    format: List[str] = typer.Option(
        ["pdf", "meta", "latex"], "--format", "-f", help="フォーマット (pdf/meta/latex)"
    ),
) -> None:
    """ブックマーク全件を一括ダウンロードする"""
    api = ArXivAPIClient()
    repo = JsonBookmarkRepository(config_manager=get_config_manager())
    svc = DownloadService(api_client=api)
    bookmarks = repo.get_all_bookmarks()
    for bm in bookmarks:
        paper = api.get_paper_by_id(bm.paper_id)
        if paper is None:
            continue
        svc.download_formats(paper, formats=format)
    print_info(f"Downloaded {len(bookmarks)} items")


# History sub-commands --------------------------------------------------------
history_app = typer.Typer(help="ダウンロード履歴を表示する")


@history_app.command("list")
@friendly_errors
def history_list(limit: int = typer.Option(0, "--limit", help="表示件数（0で全件）")) -> None:
    mgr = DownloadHistoryManager(config_manager=get_config_manager())
    items = mgr.list()
    items = items if limit <= 0 else items[-limit:]
    for r in items:
        print(f"- {r.timestamp} | {r.arxiv_id} | {r.format} | {r.path}")


app.add_typer(history_app, name="history")
