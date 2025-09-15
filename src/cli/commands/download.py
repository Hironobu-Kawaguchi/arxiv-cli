from __future__ import annotations

import typer

from ...application.services.download_service import DownloadService
from ...infrastructure.apis.arxiv_api import ArXivAPIClient
from ...domain.models.paper import Paper
from ..utils.formatter import print_info


app = typer.Typer()


@app.command()
def pdf(paper_id: str) -> None:
    """指定 ID の論文 PDF をダウンロードする"""
    api = ArXivAPIClient()
    paper: Paper | None = api.get_paper_by_id(paper_id)
    if paper is None:
        raise typer.Exit(code=2)

    svc = DownloadService(api_client=api)
    path = svc.download_pdf(paper)
    print_info(f"Saved: {path}")
