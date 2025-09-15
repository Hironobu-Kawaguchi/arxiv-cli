from __future__ import annotations

from typing import Optional, Set

import typer

from ...infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from ...infrastructure.storage.config_storage import get_config_manager
from ...application.services.bookmark_service import BookmarkService
from ..utils.formatter import print_bookmarks


app = typer.Typer()


def _service() -> BookmarkService:
    repo = JsonBookmarkRepository(config_manager=get_config_manager())
    return BookmarkService(repository=repo)


@app.command()
def add(paper_id: str, tag: Optional[str] = typer.Option(None, "--tag")) -> None:
    """ブックマークを追加する"""
    svc = _service()
    tags: Set[str] = set()
    if tag:
        tags.add(tag)
    svc.add_bookmark(paper_id, tags=tags)
    typer.echo(f"Added bookmark: {paper_id}")


@app.command()
def list() -> None:  # noqa: A003 - command name
    """ブックマークを一覧表示する"""
    svc = _service()
    print_bookmarks(svc.list_bookmarks())


@app.command()
def remove(paper_id: str) -> None:
    """ブックマークを削除する"""
    svc = _service()
    if svc.delete_bookmark(paper_id):
        typer.echo("Removed")
    else:
        typer.echo("Not found")
