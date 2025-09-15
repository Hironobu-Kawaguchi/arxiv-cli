"""
download history list の JSON/NDJSON 出力検証
"""

import json
from pathlib import Path

from typer.testing import CliRunner

from src.cli.main import app
from src.infrastructure.storage.download_history import DownloadHistoryManager
from src.infrastructure.storage.config_storage import ConfigManager


runner = CliRunner()


def prep_history(tmp_path: Path) -> None:
    cm = ConfigManager(config_dir=tmp_path)
    cm.load_config()
    cm.update_config({
        "storage": {"history_file": str((tmp_path / "history.json").as_posix())}
    })
    mgr = DownloadHistoryManager(config_manager=cm)
    mgr.add("2301.a", "pdf", tmp_path / "a.pdf")
    mgr.add("2301.b", "meta", tmp_path / "b.json")


def test_history_json(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    prep_history(tmp_path)
    res = runner.invoke(app, ["download", "history", "list", "--json"], env=env)
    assert res.exit_code == 0
    data = json.loads(res.stdout)
    assert isinstance(data, list) and len(data) >= 2
    assert set(data[0].keys()).issuperset({"timestamp", "arxiv_id", "format", "path"})


def test_history_ndjson(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}
    prep_history(tmp_path)
    res = runner.invoke(app, ["download", "history", "list", "--ndjson"], env=env)
    assert res.exit_code == 0
    lines = [l for l in res.stdout.splitlines() if l.strip()]
    assert len(lines) >= 2
    obj = json.loads(lines[0])
    assert set(obj.keys()).issuperset({"timestamp", "arxiv_id", "format", "path"})

