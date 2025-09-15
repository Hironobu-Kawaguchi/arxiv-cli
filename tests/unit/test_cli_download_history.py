"""
download history list のCLIテスト
"""

import json
from pathlib import Path

from typer.testing import CliRunner

from src.cli.main import app
from src.infrastructure.storage.download_history import DownloadHistoryManager
from src.infrastructure.storage.config_storage import ConfigManager


runner = CliRunner()


def test_download_history_list(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"history_file": str((tmp_path / "history.json").as_posix())}
    })

    mgr = DownloadHistoryManager(config_manager=cm)
    mgr.add("2301.1", "pdf", tmp_path / "a.pdf")
    mgr.add("2301.2", "meta", tmp_path / "b.json")

    res = runner.invoke(app, ["download", "history", "list"], env=env)
    assert res.exit_code == 0
    assert "2301.1" in res.stdout and "2301.2" in res.stdout

    res2 = runner.invoke(app, ["download", "history", "list", "--limit", "1"], env=env)
    assert res2.exit_code == 0
    assert "2301.2" in res2.stdout and "2301.1" not in res2.stdout

