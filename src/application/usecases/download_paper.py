"""
ユースケース: 論文ダウンロード
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from ..services.download_service import DownloadService
from ...domain.models.paper import Paper


def download_pdf(paper: Paper, service: Optional[DownloadService] = None) -> Path:
    svc = service or DownloadService()
    return svc.download_pdf(paper)

