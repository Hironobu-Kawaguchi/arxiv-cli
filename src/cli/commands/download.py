from __future__ import annotations

from typing import List

import typer

from ...application.services.download_service import DownloadService
from ...infrastructure.apis.arxiv_api import ArXivAPIClient
from ...infrastructure.storage.bookmark_json_repository import JsonBookmarkRepository
from ...infrastructure.storage.config_storage import get_config_manager
from ...domain.models.paper import Paper
from ..utils.formatter import print_info, print_download_results, print_history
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
    plain: bool = typer.Option(False, "--plain", help="プレーン出力（色なし）"),
    json_: bool = typer.Option(False, "--json", help="JSON 出力"),
    ndjson: bool = typer.Option(False, "--ndjson", help="改行区切りJSON 出力"),
) -> None:
    """指定 ID の論文を複数フォーマットでダウンロードする"""
    api = ArXivAPIClient()
    paper: Paper | None = api.get_paper_by_id(paper_id)
    if paper is None:
        typer.echo(f"Paper not found: {paper_id}")
        raise typer.Exit(code=2)
    svc = DownloadService(api_client=api)
    results = svc.download_formats(paper, formats=format)
    if json_ or ndjson:
        import json as _json

        out = {k: str(v) for k, v in results.items()}
        if json_:
            typer.echo(_json.dumps(out, ensure_ascii=False))
        else:
            typer.echo(_json.dumps({paper_id: out}, ensure_ascii=False))
        return
    print_download_results({k: str(v) for k, v in results.items()}, plain=plain)


@app.command("batch")
@friendly_errors
def batch(
    format: List[str] = typer.Option(
        ["pdf", "meta", "latex"], "--format", "-f", help="フォーマット (pdf/meta/latex)"
    ),
    plain: bool = typer.Option(False, "--plain", help="プレーン出力"),
    json_: bool = typer.Option(False, "--json", help="JSON 出力(配列)"),
    ndjson: bool = typer.Option(False, "--ndjson", help="改行区切りJSON 出力"),
) -> None:
    """ブックマーク全件を一括ダウンロードする"""
    api = ArXivAPIClient()
    repo = JsonBookmarkRepository(config_manager=get_config_manager())
    svc = DownloadService(api_client=api)
    bookmarks = repo.get_all_bookmarks()
    results_all = []
    for bm in bookmarks:
        paper = api.get_paper_by_id(bm.paper_id)
        if paper is None:
            continue
        res = svc.download_formats(paper, formats=format)
        results_all.append({"paper_id": bm.paper_id, "results": {k: str(v) for k, v in res.items()}})

    if json_ or ndjson:
        import json as _json

        if json_:
            typer.echo(_json.dumps(results_all, ensure_ascii=False))
        else:
            for obj in results_all:
                typer.echo(_json.dumps(obj, ensure_ascii=False))
        return

    # プレーンか表で件数表示
    if plain:
        for obj in results_all:
            print(f"{obj['paper_id']} | " + ", ".join(f"{k}:{v}" for k, v in obj["results"].items()))
        print_info(f"Downloaded {len(results_all)} items")
    else:
        print_info(f"Downloaded {len(results_all)} items")


# History sub-commands --------------------------------------------------------
history_app = typer.Typer(help="ダウンロード履歴を表示する")


@history_app.command("list")
@friendly_errors
def history_list(
    limit: int = typer.Option(0, "--limit", help="表示件数（0で全件）"),
    columns: str = typer.Option("timestamp,id,format,path", "--columns", help="表示列（カンマ区切り）"),
    plain: bool = typer.Option(False, "--plain", help="プレーン出力"),
    json_: bool = typer.Option(False, "--json", help="JSON 出力"),
    ndjson: bool = typer.Option(False, "--ndjson", help="改行区切りJSON"),
) -> None:
    mgr = DownloadHistoryManager(config_manager=get_config_manager())
    items = mgr.list()
    items = items if limit <= 0 else items[-limit:]
    if json_ or ndjson:
        import json as _json
        from ..utils.formatter import record_to_dict

        data = [record_to_dict(r) for r in items]
        if json_:
            typer.echo(_json.dumps(data, ensure_ascii=False))
            return
        for obj in data:
            typer.echo(_json.dumps(obj, ensure_ascii=False))
        return
    cols = [c.strip() for c in columns.split(",")]
    print_history(items, columns=cols, plain=plain)


app.add_typer(history_app, name="history")
