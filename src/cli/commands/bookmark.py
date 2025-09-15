from __future__ import annotations

from typing import List, Optional, Set
from pathlib import Path

import typer

from ...infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from ...infrastructure.storage.config_storage import get_config_manager
from ...application.services.bookmark_service import BookmarkService
from ..utils.formatter import print_bookmarks, bookmark_to_dict
from ..utils.errors import friendly_errors


app = typer.Typer()


def _service() -> BookmarkService:
    repo = JsonBookmarkRepository(config_manager=get_config_manager())
    return BookmarkService(repository=repo)


@app.command()
@friendly_errors
def add(paper_id: str, tag: Optional[str] = typer.Option(None, "--tag")) -> None:
    """ブックマークを追加する"""
    svc = _service()
    tags: Set[str] = set()
    if tag:
        tags.add(tag)
    svc.add_bookmark(paper_id, tags=tags)
    typer.echo(f"Added bookmark: {paper_id}")


@app.command()
@friendly_errors
def list(  # noqa: A003 - command name
    columns: Optional[str] = typer.Option(None, "--columns", help="表示列（カンマ区切り）"),
    plain: bool = typer.Option(False, "--plain", help="プレーン出力（色/罫線なし）"),
    no_truncate: bool = typer.Option(False, "--no-truncate", help="省略しない"),
    json_: bool = typer.Option(False, "--json", help="JSON で出力する"),
    ndjson: bool = typer.Option(False, "--ndjson", help="改行区切りJSONで出力する"),
) -> None:
    """ブックマークを一覧表示する"""
    svc = _service()
    items = svc.list_bookmarks()
    if json_ or ndjson:
        import json as _json

        data = [bookmark_to_dict(b) for b in items]
        if json_:
            typer.echo(_json.dumps(data, ensure_ascii=False))
            return
        for obj in data:
            typer.echo(_json.dumps(obj, ensure_ascii=False))
        return

    cols = [c.strip() for c in columns.split(",")] if columns else None
    print_bookmarks(items, columns=cols, plain=plain, no_truncate=no_truncate)


@app.command()
@friendly_errors
def remove(paper_id: str) -> None:
    """ブックマークを削除する"""
    svc = _service()
    if svc.delete_bookmark(paper_id):
        typer.echo("Removed")
    else:
        typer.echo("Not found")


# Tag subcommands ------------------------------------------------------------
tag_app = typer.Typer(help="タグ操作")


@tag_app.command("add")
@friendly_errors
def tag_add(paper_id: str, tag: str) -> None:
    svc = _service()
    changed = svc.add_tag(paper_id, tag)
    typer.echo("Tag added" if changed else "Tag existed")


@tag_app.command("remove")
@friendly_errors
def tag_remove(paper_id: str, tag: str) -> None:
    svc = _service()
    changed = svc.remove_tag(paper_id, tag)
    typer.echo("Tag removed" if changed else "Tag not found")


app.add_typer(tag_app, name="tag")


# Search subcommand ----------------------------------------------------------
@app.command("search")
@friendly_errors
def search(
    tag: List[str] = typer.Option(
        [], "--tag", "-t", help="タグでフィルタ（複数指定可）"
    ),
    match_all: bool = typer.Option(False, "--all", help="全タグ一致でフィルタ"),
    status: Optional[str] = typer.Option(None, "--status", help="読了状況"),
    min_rating: Optional[int] = typer.Option(None, "--min-rating", help="最小評価"),
    max_rating: int = typer.Option(5, "--max-rating", help="最大評価"),
    downloaded: Optional[bool] = typer.Option(
        None, "--downloaded", help="ダウンロード済みでフィルタ (true/false)"
    ),
) -> None:
    """条件でブックマークを検索する"""
    svc = _service()
    results = svc.list_bookmarks()
    if tag:
        tag_ids = {b.paper_id for b in svc.search_by_tags(tag, match_all=match_all)}
        results = [b for b in results if b.paper_id in tag_ids]
    if status:
        status_ids = {b.paper_id for b in svc.search_by_status(status)}
        results = [b for b in results if b.paper_id in status_ids]
    if min_rating is not None:
        rating_ids = {b.paper_id for b in svc.search_by_rating(min_rating, max_rating)}
        results = [b for b in results if b.paper_id in rating_ids]
    if downloaded is not None:
        dl_ids = {b.paper_id for b in svc.search_by_downloaded(downloaded)}
        results = [b for b in results if b.paper_id in dl_ids]

    print_bookmarks(results)


# Export ---------------------------------------------------------------------
@app.command("export")
@friendly_errors
def export(out: Path = typer.Option(..., "--out", help="出力JSONパス")) -> None:
    """全ブックマークを JSON にエクスポートする"""
    svc = _service()
    count = svc.export_to_json(out)
    typer.echo(f"Exported {count} bookmarks to {out}")
