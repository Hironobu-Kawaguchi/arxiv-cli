"""
ダウンロードサービス

論文ファイルのダウンロード/保存を行うアプリケーションサービス。
対応フォーマット: pdf, meta(JSON)。
設定（保存先/上書き/サブディレクトリ/テンプレート）に従う。
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Iterable, Tuple, Iterator, cast
import json
import tarfile

from ...domain.models.paper import Paper
from ...infrastructure.apis.arxiv_api import ArXivAPIClient
from ...infrastructure.storage.config_storage import ConfigManager, get_config_manager
from ...infrastructure.storage.download_history import DownloadHistoryManager
from rich.progress import Progress


class DownloadService:
    """ダウンロードサービス（PDF）"""

    def __init__(
        self,
        api_client: Optional[ArXivAPIClient] = None,
        config_manager: Optional[ConfigManager] = None,
    ) -> None:
        self.api = api_client or ArXivAPIClient()
        self.config = config_manager or get_config_manager()
        self.history = DownloadHistoryManager(config_manager=self.config)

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

        # ストリーミングで保存（fallback: バイト一括）
        try:
            iterator, total = cast(
                Tuple[Iterator[bytes], int], self.api.download_pdf_stream(paper)
            )
            show = self.config.get_config().display.show_progress and total > 0
            if show:
                with Progress() as progress:
                    task = progress.add_task("Downloading PDF", total=total)
                    with open(dest, "wb") as f:
                        for chunk in iterator:
                            if not chunk:
                                continue
                            f.write(chunk)
                            progress.update(task, advance=len(chunk))
            else:
                with open(dest, "wb") as f:
                    for chunk in iterator:
                        if not chunk:
                            continue
                        f.write(chunk)
        except Exception:
            content = self.api.download_pdf(paper)
            with open(dest, "wb") as f:
                f.write(content)
        self.history.add(paper.id, "pdf", dest)
        return dest

    def download_formats(self, paper: Paper, formats: List[str]) -> Dict[str, Path]:
        """
        複数フォーマットをまとめてダウンロード/保存する

        Args:
            paper: 論文
            formats: ["pdf", "meta", "latex"] のいずれか/複数
        Returns:
            フォーマット -> 保存先 Path のマップ
        """
        results: Dict[str, Path] = {}
        normalized = [f.strip().lower() for f in formats]
        for f in normalized:
            if f == "pdf":
                results[f] = self.download_pdf(paper)
            elif f == "meta":
                results[f] = self._save_meta(paper)
            elif f == "latex":
                results[f] = self.download_latex(paper)
            else:
                raise ValueError(f"未知のフォーマット: {f}")
        return results

    # ------------------------------------------------------------------
    def _base_dir_for(self, subdir: str) -> Path:
        cfg = self.config.get_config()
        base = self.config.get_download_dir()
        return base / subdir if cfg.download.create_subdirs else base

    def _safe_filename(self, name: str) -> str:
        return (
            "".join(c for c in name if c.isalnum() or c in (" ", "-", "_"))
            .strip()
            .replace(" ", "_")
        )

    # abstract テキスト保存は仕様変更により削除

    def _save_meta(self, paper: Paper) -> Path:
        cfg = self.config.get_config()
        target_dir = self._base_dir_for("meta")
        target_dir.mkdir(parents=True, exist_ok=True)
        title_part = self._safe_filename(paper.title)[:50]
        dest = target_dir / f"{paper.id}_{title_part}.json"
        if dest.exists() and not cfg.download.overwrite_existing:
            return dest
        data = {
            "id": paper.id,
            "title": paper.title,
            "authors": [a.name for a in paper.authors],
            "summary": paper.summary,
            "published_date": paper.published_date.isoformat(),
            "updated_date": paper.updated_date.isoformat(),
            "categories": paper.categories,
            "pdf_url": paper.pdf_url,
            "abs_url": paper.abs_url,
        }
        dest.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        self.history.add(paper.id, "meta", dest)
        return dest

    def download_latex(self, paper: Paper) -> Path:
        """LaTeX ソースをダウンロードして保存する (.tar.gz)"""
        cfg = self.config.get_config()
        target_dir = self._base_dir_for("latex")
        target_dir.mkdir(parents=True, exist_ok=True)
        title_part = self._safe_filename(paper.title)[:50]
        dest = target_dir / f"{paper.id}_{title_part}.tar.gz"
        if dest.exists() and not cfg.download.overwrite_existing:
            return dest

        # ストリーミングで保存し、必要に応じてプログレス表示
        try:
            iterator, total = cast(
                Tuple[Iterator[bytes], int], self.api.download_source(paper.id, stream=True)
            )
            if cfg.display.show_progress and total > 0:
                with Progress() as progress:
                    task = progress.add_task("Downloading source", total=total)
                    with open(dest, "wb") as f:
                        for chunk in iterator:
                            if not chunk:
                                continue
                            f.write(chunk)
                            progress.update(task, advance=len(chunk))
            else:
                with open(dest, "wb") as f:
                    for chunk in iterator:
                        if not chunk:
                            continue
                        f.write(chunk)
        except Exception:
            content = self.api.download_source(paper.id, stream=False)
            with open(dest, "wb") as f:
                f.write(content)  # type: ignore[arg-type]

        self.history.add(paper.id, "latex", dest)

        # 解凍（.tar.gz を同名ディレクトリに展開）
        extract_dir = dest.with_suffix("")  # .tar.gz → .tar を想定してまず .gz を除去
        if extract_dir.suffix == ".tar":
            extract_dir = extract_dir.with_suffix("")  # .tar を除去してディレクトリ名に

        if extract_dir.exists() and not cfg.download.overwrite_existing:
            return dest

        extract_dir.mkdir(parents=True, exist_ok=True)
        try:
            with tarfile.open(dest, "r:gz") as tf:
                # パストラバーサル防止: 抽出先の外に出ないことを保証
                def _is_within_directory(directory: Path, target: Path) -> bool:
                    try:
                        directory = directory.resolve()
                        target = target.resolve()
                    except FileNotFoundError:
                        # 未作成の親は resolve できないことがあるので素直に許容
                        directory = directory
                        target = target
                    return str(target).startswith(str(directory))

                # Python 3.12+: filter='data' で安全抽出
                tf.extractall(path=extract_dir, filter="data")
        except tarfile.TarError:
            # 解凍失敗時もダウンロード自体は成功としてパス
            pass
        return dest
