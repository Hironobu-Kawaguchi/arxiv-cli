"""
ダウンロードサービス

論文 PDF のダウンロードと保存を行うアプリケーションサービス。
設定のダウンロードディレクトリ、上書き可否、サブディレクトリ作成に従う。
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from ...domain.models.paper import Paper
from ...infrastructure.apis.arxiv_api import ArXivAPIClient
from ...infrastructure.storage.config_storage import ConfigManager, get_config_manager


class DownloadService:
    """ダウンロードサービス（PDF）"""

    def __init__(
        self,
        api_client: Optional[ArXivAPIClient] = None,
        config_manager: Optional[ConfigManager] = None,
    ) -> None:
        self.api = api_client or ArXivAPIClient()
        self.config = config_manager or get_config_manager()

    def download_pdf(self, paper: Paper) -> Path:
        """
        論文 PDF をダウンロードし、設定に従って保存する

        Returns:
            保存先ファイルパス
        """
        app_config = self.config.get_config()
        base_dir = self.config.get_download_dir()

        # サブディレクトリ
        target_dir = (
            base_dir / "pdf" if app_config.download.create_subdirs else base_dir
        )
        target_dir.mkdir(parents=True, exist_ok=True)

        # ファイル名
        filename = paper.get_pdf_filename(include_title=True)
        dest = target_dir / filename

        if dest.exists() and not app_config.download.overwrite_existing:
            return dest

        content = self.api.download_pdf(paper)
        with open(dest, "wb") as f:
            f.write(content)
        return dest
