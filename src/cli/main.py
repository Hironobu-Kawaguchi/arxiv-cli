"""
CLI エントリーポイント

Typer を用いた CLI 基盤。`arxiv-cli` コマンドで起動する。
環境変数 `ARXIV_CLI_CONFIG_DIR` が指定されている場合、そのディレクトリを
設定・データのルートとして利用する（テストや一時利用に便利）。
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import typer

from ..infrastructure.storage.config_storage import init_config_manager, get_config_manager
from ..infrastructure.logging.logger import get_logger
from .commands.search import app as search_app
from .commands.bookmark import app as bookmark_app
from .commands.download import app as download_app
from .commands.config import app as config_app


app = typer.Typer(help="ArXiv 論文検索・管理 CLI")


@app.callback()
def _init(_: Optional[bool] = typer.Option(None, help="内部初期化用")) -> None:
    config_dir = os.environ.get("ARXIV_CLI_CONFIG_DIR")
    if config_dir:
        init_config_manager(Path(config_dir))
    # ログレベルを設定から反映
    try:
        cfg = get_config_manager().get_config()
        get_logger().set_log_level(cfg.log_level)
    except Exception:
        pass


app.add_typer(search_app, name="search", help="論文を検索する")
app.add_typer(bookmark_app, name="bookmark", help="ブックマークを管理する")
app.add_typer(download_app, name="download", help="論文をダウンロードする")
app.add_typer(config_app, name="config", help="設定を表示・変更する")


def main() -> None:
    app()


if __name__ == "__main__":
    main()
