"""
設定管理システム

ArXiv CLI アプリケーションの設定データを管理する。
JSONファイルベースでユーザー設定を永続化し、
デフォルト設定の提供と設定の検証を行う。
"""

import json
from pathlib import Path
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field, ValidationError


class ApiConfig(BaseModel):
    """API設定"""

    base_url: str = Field(
        default="http://export.arxiv.org/api/query", description="ArXiv API ベースURL"
    )
    timeout: int = Field(default=30, ge=1, le=300, description="API タイムアウト（秒）")
    rate_limit_delay: float = Field(
        default=3.0, ge=0.1, le=10.0, description="レート制限間隔（秒）"
    )
    max_retries: int = Field(default=3, ge=0, le=10, description="リトライ最大回数")


class StorageConfig(BaseModel):
    """ストレージ設定"""

    bookmark_file: str = Field(
        default="~/.arxiv-cli/bookmarks.json", description="ブックマークファイルパス"
    )
    config_file: str = Field(
        default="~/.arxiv-cli/config.json", description="設定ファイルパス"
    )
    download_dir: str = Field(
        default="~/Downloads/arxiv", description="ダウンロードディレクトリ"
    )
    cache_dir: str = Field(
        default="~/.arxiv-cli/cache", description="キャッシュディレクトリ"
    )
    history_file: str = Field(
        default="~/.arxiv-cli/download_history.json", description="ダウンロード履歴ファイルパス"
    )


class DisplayConfig(BaseModel):
    """表示設定"""

    max_results: int = Field(default=10, ge=1, le=100, description="最大検索結果数")
    date_format: str = Field(default="%Y-%m-%d", description="日付フォーマット")
    truncate_summary: int = Field(
        default=200, ge=50, le=1000, description="概要文字数制限"
    )
    show_progress: bool = Field(default=True, description="プログレス表示")


class DownloadConfig(BaseModel):
    """ダウンロード設定"""

    default_formats: list[str] = Field(
        default=["pdf"], description="デフォルトダウンロードフォーマット"
    )
    create_subdirs: bool = Field(
        default=True, description="フォーマット別サブディレクトリ作成"
    )
    overwrite_existing: bool = Field(default=False, description="既存ファイル上書き")
    filename_template: str = Field(
        default="{id}_{title}", description="ファイル名テンプレート"
    )


class AppConfig(BaseModel):
    """アプリケーション全体設定"""

    api: ApiConfig = Field(default_factory=ApiConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    display: DisplayConfig = Field(default_factory=DisplayConfig)
    download: DownloadConfig = Field(default_factory=DownloadConfig)
    log_level: str = Field(default="INFO", description="ログレベル")
    debug: bool = Field(default=False, description="デバッグモード")


class ConfigManager:
    """設定管理クラス"""

    def __init__(self, config_dir: Optional[Path] = None):
        """
        設定管理を初期化する

        Args:
            config_dir: 設定ディレクトリ。指定しない場合は ~/.arxiv-cli/
        """
        self.config_dir = config_dir or Path.home() / ".arxiv-cli"
        self.config_file = self.config_dir / "config.json"
        self.config_dir.mkdir(parents=True, exist_ok=True)

        self._config: Optional[AppConfig] = None

    def load_config(self) -> AppConfig:
        """
        設定を読み込む

        Returns:
            読み込まれた設定オブジェクト
        """
        if self._config is not None:
            return self._config

        if self.config_file.exists():
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    config_data = json.load(f)
                self._config = AppConfig(**config_data)
            except (json.JSONDecodeError, ValidationError) as e:
                # 設定ファイルが壊れている場合はデフォルト設定を使用
                print(f"警告: 設定ファイルの読み込みに失敗しました: {e}")
                self._config = AppConfig()
                self.save_config()  # デフォルト設定を保存
        else:
            self._config = AppConfig()
            self.save_config()  # 初回起動時にデフォルト設定を保存

        return self._config

    def save_config(self) -> None:
        """現在の設定をファイルに保存する"""
        if self._config is None:
            return

        config_dict = self._config.model_dump()
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

    def get_config(self) -> AppConfig:
        """
        設定を取得する

        Returns:
            現在の設定オブジェクト
        """
        if self._config is None:
            return self.load_config()
        return self._config

    def update_config(self, updates: Dict[str, Any]) -> None:
        """
        設定を更新する

        Args:
            updates: 更新する設定の辞書

        Raises:
            ValidationError: 設定値が無効な場合
        """
        config = self.get_config()
        current_dict = config.model_dump()

        # ネストした辞書の更新
        def deep_update(base_dict: dict, update_dict: dict) -> dict:
            for key, value in update_dict.items():
                if (
                    key in base_dict
                    and isinstance(base_dict[key], dict)
                    and isinstance(value, dict)
                ):
                    deep_update(base_dict[key], value)
                else:
                    base_dict[key] = value
            return base_dict

        updated_dict = deep_update(current_dict, updates)
        self._config = AppConfig(**updated_dict)
        self.save_config()

    def reset_config(self) -> None:
        """設定をデフォルトにリセットする"""
        self._config = AppConfig()
        self.save_config()

    def get_download_dir(self) -> Path:
        """
        ダウンロードディレクトリのPathオブジェクトを取得する

        Returns:
            展開されたダウンロードディレクトリのPath
        """
        config = self.get_config()
        download_dir = Path(config.storage.download_dir).expanduser()
        download_dir.mkdir(parents=True, exist_ok=True)
        return download_dir

    def get_cache_dir(self) -> Path:
        """
        キャッシュディレクトリのPathオブジェクトを取得する

        Returns:
            展開されたキャッシュディレクトリのPath
        """
        config = self.get_config()
        cache_dir = Path(config.storage.cache_dir).expanduser()
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir

    def get_bookmark_file(self) -> Path:
        """
        ブックマークファイルのPathオブジェクトを取得する

        Returns:
            展開されたブックマークファイルのPath
        """
        config = self.get_config()
        bookmark_file = Path(config.storage.bookmark_file).expanduser()
        bookmark_file.parent.mkdir(parents=True, exist_ok=True)
        return bookmark_file


# グローバル設定管理インスタンス
_config_manager: Optional[ConfigManager] = None


def get_config_manager() -> ConfigManager:
    """
    グローバル設定管理インスタンスを取得する

    Returns:
        ConfigManager インスタンス
    """
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


def init_config_manager(config_dir: Optional[Path] = None) -> ConfigManager:
    """
    設定管理システムを初期化する

    Args:
        config_dir: 設定ディレクトリ

    Returns:
        初期化されたConfigManager
    """
    global _config_manager
    _config_manager = ConfigManager(config_dir)
    return _config_manager
