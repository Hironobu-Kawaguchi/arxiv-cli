"""
設定管理システムのユニットテスト

ConfigManager クラスの各機能が正しく動作することを確認する。
設定の読み込み、保存、更新、リセット機能のテストを行う。
"""

import json
import pytest
from pathlib import Path

from src.infrastructure.storage.config_storage import (
    ConfigManager,
    AppConfig,
    ApiConfig,
    StorageConfig,
    DisplayConfig,
    DownloadConfig,
)


class TestConfigManager:
    """ConfigManager クラスのテスト"""

    def test_init_creates_config_directory(self, temp_dir):
        """設定ディレクトリが正しく作成されることを確認"""
        config_dir = temp_dir / "test_config"
        manager = ConfigManager(config_dir)

        assert config_dir.exists()
        assert config_dir.is_dir()
        assert manager.config_file == config_dir / "config.json"

    def test_load_config_creates_default_when_no_file(self, temp_dir):
        """設定ファイルが存在しない場合、デフォルト設定が作成されることを確認"""
        manager = ConfigManager(temp_dir)
        config = manager.load_config()

        assert isinstance(config, AppConfig)
        assert manager.config_file.exists()

        # デフォルト値の確認
        assert config.api.base_url == "http://export.arxiv.org/api/query"
        assert config.api.timeout == 30
        assert config.display.max_results == 10
        assert config.log_level == "INFO"

    def test_load_config_reads_existing_file(self, temp_dir, sample_config):
        """既存の設定ファイルが正しく読み込まれることを確認"""
        config_file = temp_dir / "config.json"
        with open(config_file, "w") as f:
            json.dump(sample_config, f)

        manager = ConfigManager(temp_dir)
        config = manager.load_config()

        assert config.api.timeout == sample_config["api"]["timeout"]
        assert config.display.max_results == sample_config["display"]["max_results"]

    def test_load_config_handles_corrupted_file(self, temp_dir):
        """壊れた設定ファイルが適切に処理されることを確認"""
        config_file = temp_dir / "config.json"
        with open(config_file, "w") as f:
            f.write("invalid json content")

        manager = ConfigManager(temp_dir)
        config = manager.load_config()

        # デフォルト設定が使用されることを確認
        assert isinstance(config, AppConfig)
        assert config.api.timeout == 30

    def test_save_config(self, temp_dir):
        """設定の保存が正しく行われることを確認"""
        manager = ConfigManager(temp_dir)
        config = manager.load_config()

        # 設定を変更
        config.display.max_results = 20
        manager._config = config
        manager.save_config()

        # ファイルから読み直して確認
        with open(manager.config_file, "r") as f:
            saved_data = json.load(f)

        assert saved_data["display"]["max_results"] == 20

    def test_update_config(self, temp_dir):
        """設定の更新が正しく行われることを確認"""
        manager = ConfigManager(temp_dir)
        manager.load_config()

        updates = {"api": {"timeout": 60}, "display": {"max_results": 25}}

        manager.update_config(updates)
        config = manager.get_config()

        assert config.api.timeout == 60
        assert config.display.max_results == 25
        # 他の設定は変更されないことを確認
        assert config.api.base_url == "http://export.arxiv.org/api/query"

    def test_reset_config(self, temp_dir):
        """設定のリセットが正しく行われることを確認"""
        manager = ConfigManager(temp_dir)
        config = manager.load_config()

        # 設定を変更
        config.api.timeout = 60
        manager._config = config

        # リセット実行
        manager.reset_config()
        reset_config = manager.get_config()

        # デフォルト値に戻ることを確認
        assert reset_config.api.timeout == 30

    def test_get_download_dir_creates_directory(self, temp_dir):
        """ダウンロードディレクトリが正しく取得・作成されることを確認"""
        manager = ConfigManager(temp_dir)

        # パスに ~ が含まれていても正しく展開されることを確認
        download_dir = manager.get_download_dir()

        assert isinstance(download_dir, Path)
        assert download_dir.exists()

    def test_get_cache_dir_creates_directory(self, temp_dir):
        """キャッシュディレクトリが正しく取得・作成されることを確認"""
        manager = ConfigManager(temp_dir)
        cache_dir = manager.get_cache_dir()

        assert isinstance(cache_dir, Path)
        assert cache_dir.exists()

    def test_get_bookmark_file_creates_parent_directory(self, temp_dir):
        """ブックマークファイルの親ディレクトリが正しく作成されることを確認"""
        manager = ConfigManager(temp_dir)
        bookmark_file = manager.get_bookmark_file()

        assert isinstance(bookmark_file, Path)
        assert bookmark_file.parent.exists()


class TestAppConfigValidation:
    """AppConfig の検証テスト"""

    def test_api_config_validation(self):
        """API設定の検証が正しく行われることを確認"""
        # 正常なケース
        config = ApiConfig(timeout=30, rate_limit_delay=3.0)
        assert config.timeout == 30

        # 不正な値の場合
        with pytest.raises(ValueError):
            ApiConfig(timeout=0)  # 1未満

        with pytest.raises(ValueError):
            ApiConfig(timeout=400)  # 300超過

    def test_display_config_validation(self):
        """表示設定の検証が正しく行われることを確認"""
        # 正常なケース
        config = DisplayConfig(max_results=10, truncate_summary=200)
        assert config.max_results == 10

        # 不正な値の場合
        with pytest.raises(ValueError):
            DisplayConfig(max_results=0)  # 1未満

        with pytest.raises(ValueError):
            DisplayConfig(max_results=200)  # 100超過

    def test_app_config_nested_structure(self):
        """ネストした設定構造が正しく動作することを確認"""
        config_data = {"api": {"timeout": 45}, "display": {"max_results": 15}}

        config = AppConfig(**config_data)
        assert config.api.timeout == 45
        assert config.display.max_results == 15
        # デフォルト値も確認
        assert config.api.base_url == "http://export.arxiv.org/api/query"
