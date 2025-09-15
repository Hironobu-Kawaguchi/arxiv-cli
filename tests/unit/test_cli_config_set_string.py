"""
config set の文字列値設定（JSONでない値）
"""

import json
from pathlib import Path

from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_config_set_string_value(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    res = runner.invoke(app, ["config", "set", "display.date_format", "%Y/%m/%d"], env=env)
    assert res.exit_code == 0

    res2 = runner.invoke(app, ["config", "list"], env=env)
    data = json.loads(res2.stdout)
    assert data["display"]["date_format"] == "%Y/%m/%d"

