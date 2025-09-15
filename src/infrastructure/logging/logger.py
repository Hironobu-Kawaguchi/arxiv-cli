"""
ログ管理システム

ArXiv CLI アプリケーションのログ機能を提供する。
アプリケーションログ、APIアクセスログ、エラーログを管理し、
ローテーション機能とログレベル制御を行う。
"""

import logging
import logging.handlers
import os
import sys
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.logging import RichHandler


class ArxivLogger:
    """ArXiv CLI用ログシステム"""

    def __init__(self, log_dir: Optional[Path] = None):
        """
        ログシステムを初期化する

        Args:
            log_dir: ログファイル保存ディレクトリ。指定しない場合は ~/.arxiv-cli/logs/
        """
        self.log_dir = log_dir or Path.home() / ".arxiv-cli" / "logs"
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.console = Console()
        self._setup_loggers()

    def _setup_loggers(self) -> None:
        """各種ログの設定を行う"""
        # アプリケーションログ
        self.app_logger = self._create_logger(
            name="arxiv_cli.app", log_file=self.log_dir / "app.log", level=logging.INFO
        )

        # APIアクセスログ
        self.api_logger = self._create_logger(
            name="arxiv_cli.api",
            log_file=self.log_dir / "api.log",
            level=logging.DEBUG,
            console_output=False,
        )

        # エラーログ
        self.error_logger = self._create_logger(
            name="arxiv_cli.error",
            log_file=self.log_dir / "error.log",
            level=logging.ERROR,
        )

    def _create_logger(
        self,
        name: str,
        log_file: Path,
        level: int = logging.INFO,
        console_output: bool = True,
    ) -> logging.Logger:
        """
        ログを作成する

        Args:
            name: ログ名
            log_file: ログファイルパス
            level: ログレベル
            console_output: コンソール出力を行うか

        Returns:
            設定済みのLogger
        """
        logger = logging.getLogger(name)
        logger.setLevel(level)

        # 既存のハンドラーをクリア
        logger.handlers.clear()

        # ファイルハンドラー（ローテーション付き）
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=10,
            encoding="utf-8",
        )
        file_formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)

        # コンソールハンドラー（RichHandler使用）
        if console_output:
            console_handler = RichHandler(
                console=self.console, show_path=False, rich_tracebacks=True
            )
            console_formatter = logging.Formatter("%(message)s")
            console_handler.setFormatter(console_formatter)
            logger.addHandler(console_handler)

        return logger

    def get_app_logger(self) -> logging.Logger:
        """アプリケーションログを取得"""
        return self.app_logger

    def get_api_logger(self) -> logging.Logger:
        """APIアクセスログを取得"""
        return self.api_logger

    def get_error_logger(self) -> logging.Logger:
        """エラーログを取得"""
        return self.error_logger

    def set_log_level(self, level: str) -> None:
        """
        ログレベルを設定する

        Args:
            level: ログレベル ('DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL')
        """
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        self.app_logger.setLevel(numeric_level)

        for handler in self.app_logger.handlers:
            if isinstance(handler, RichHandler):
                handler.setLevel(numeric_level)


# グローバルログインスタンス
_logger_instance: Optional[ArxivLogger] = None


def get_logger() -> ArxivLogger:
    """
    グローバルログインスタンスを取得する

    Returns:
        ArxivLogger インスタンス
    """
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = ArxivLogger()
    return _logger_instance


def init_logger(log_dir: Optional[Path] = None) -> ArxivLogger:
    """
    ログシステムを初期化する

    Args:
        log_dir: ログファイル保存ディレクトリ

    Returns:
        初期化されたArxivLogger
    """
    global _logger_instance
    _logger_instance = ArxivLogger(log_dir)
    return _logger_instance
