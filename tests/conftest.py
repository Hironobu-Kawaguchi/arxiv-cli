"""
テスト用共通設定

pytest用のフィクスチャと共通設定を定義する。
テスト実行時の環境構築とモックオブジェクトを提供する。
"""

import json
import tempfile
from pathlib import Path
from typing import Dict, Any
from unittest.mock import MagicMock, patch

import pytest

from src.infrastructure.logging.logger import ArxivLogger
from src.infrastructure.storage.config_storage import ConfigManager, AppConfig


@pytest.fixture
def temp_dir():
    """テスト用の一時ディレクトリを作成する"""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def test_config_manager(temp_dir):
    """テスト用の設定管理インスタンスを作成する"""
    config_manager = ConfigManager(config_dir=temp_dir)
    return config_manager


@pytest.fixture
def test_logger(temp_dir):
    """テスト用のログインスタンスを作成する"""
    log_dir = temp_dir / "logs"
    logger = ArxivLogger(log_dir=log_dir)
    return logger


@pytest.fixture
def sample_config() -> Dict[str, Any]:
    """サンプル設定データを提供する"""
    return {
        "api": {
            "base_url": "http://export.arxiv.org/api/query",
            "timeout": 30,
            "rate_limit_delay": 3.0,
            "max_retries": 3,
        },
        "storage": {
            "bookmark_file": "~/.arxiv-cli/bookmarks.json",
            "config_file": "~/.arxiv-cli/config.json",
            "download_dir": "~/Downloads/arxiv",
            "cache_dir": "~/.arxiv-cli/cache",
        },
        "display": {
            "max_results": 10,
            "date_format": "%Y-%m-%d",
            "truncate_summary": 200,
            "show_progress": True,
        },
        "download": {
            "default_formats": ["pdf"],
            "create_subdirs": True,
            "overwrite_existing": False,
            "filename_template": "{id}_{title}",
        },
        "log_level": "INFO",
        "debug": False,
    }


@pytest.fixture
def sample_paper_data():
    """サンプル論文データを提供する"""
    return {
        "id": "2301.12345",
        "title": "Sample Paper Title",
        "authors": [{"name": "John Doe"}, {"name": "Jane Smith"}],
        "summary": "This is a sample paper summary for testing purposes.",
        "published_date": "2023-01-15T00:00:00Z",
        "updated_date": "2023-01-20T00:00:00Z",
        "categories": ["cs.AI", "cs.LG"],
        "pdf_url": "http://arxiv.org/pdf/2301.12345.pdf",
        "abs_url": "http://arxiv.org/abs/2301.12345",
    }


@pytest.fixture
def mock_arxiv_api_response():
    """ArXiv API のレスポンスをモックする"""
    return """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
        <title>ArXiv Query: search_query=machine learning</title>
        <entry>
            <id>http://arxiv.org/abs/2301.12345v1</id>
            <title>Sample Paper Title</title>
            <summary>This is a sample paper summary.</summary>
            <published>2023-01-15T00:00:00Z</published>
            <updated>2023-01-20T00:00:00Z</updated>
            <author><name>John Doe</name></author>
            <category term="cs.AI" scheme="http://arxiv.org/schemas/atom"/>
            <link href="http://arxiv.org/abs/2301.12345" rel="alternate" type="text/html"/>
            <link href="http://arxiv.org/pdf/2301.12345" rel="related" type="application/pdf"/>
        </entry>
    </feed>"""


@pytest.fixture
def mock_requests_get(mock_arxiv_api_response):
    """requests.get をモックする"""
    with patch("requests.get") as mock_get:
        mock_response = MagicMock()
        mock_response.text = mock_arxiv_api_response
        mock_response.status_code = 200
        mock_response.headers = {"content-type": "application/atom+xml"}
        mock_get.return_value = mock_response
        yield mock_get


@pytest.fixture(autouse=True)
def reset_global_instances():
    """各テスト実行前後でグローバルインスタンスをリセットする"""
    # テスト開始前のクリーンアップ
    import src.infrastructure.logging.logger as logger_module
    import src.infrastructure.storage.config_storage as config_module

    logger_module._logger_instance = None
    config_module._config_manager = None

    yield

    # テスト終了後のクリーンアップ
    logger_module._logger_instance = None
    config_module._config_manager = None


@pytest.fixture
def captured_logs(caplog):
    """キャプチャされたログを提供する"""
    return caplog
