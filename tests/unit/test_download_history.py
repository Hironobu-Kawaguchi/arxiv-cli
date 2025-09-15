"""
ダウンロード履歴のテスト
"""

from pathlib import Path

from src.infrastructure.storage.download_history import DownloadHistoryManager
from src.infrastructure.storage.config_storage import ConfigManager


def test_download_history_add_and_list(tmp_path: Path):
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    # 履歴ファイルのパスをテスト用に上書き
    cm.update_config({"storage": {"history_file": str((tmp_path / "history.json").as_posix())}})

    mgr = DownloadHistoryManager(config_manager=cm)
    mgr.add("2301.1", "pdf", tmp_path / "a.pdf")
    mgr.add("2301.2", "meta", tmp_path / "b.json")

    items = mgr.list()
    assert len(items) == 2
    assert items[0].arxiv_id == "2301.1"
    assert items[1].format == "meta"

