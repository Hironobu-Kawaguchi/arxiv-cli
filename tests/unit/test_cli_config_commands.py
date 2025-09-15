"""
config CLI の実装テスト（list/set/init/reset/validate/path）
"""

import json
from pathlib import Path

from typer.testing import CliRunner

from src.cli.main import app


runner = CliRunner()


def test_config_list_set_reset_validate_path(tmp_path: Path):
    env = {"ARXIV_CLI_CONFIG_DIR": str(tmp_path)}

    # list（初期化を伴う）
    res = runner.invoke(app, ["config", "list"], env=env)
    assert res.exit_code == 0
    data = json.loads(res.stdout)
    assert "api" in data and "storage" in data

    # set: api.timeout を 45 に
    res2 = runner.invoke(app, ["config", "set", "api.timeout", "45"], env=env)
    assert res2.exit_code == 0
    res3 = runner.invoke(app, ["config", "list"], env=env)
    assert json.loads(res3.stdout)["api"]["timeout"] == 45

    # validate
    res4 = runner.invoke(app, ["config", "validate"], env=env)
    assert res4.exit_code == 0
    assert "Valid" in res4.stdout

    # path
    res5 = runner.invoke(app, ["config", "path"], env=env)
    assert res5.exit_code == 0
    assert res5.stdout.strip().endswith("config.json")

    # reset
    res6 = runner.invoke(app, ["config", "reset"], env=env)
    assert res6.exit_code == 0
    res7 = runner.invoke(app, ["config", "list"], env=env)
    assert json.loads(res7.stdout)["api"]["timeout"] == 30

    # init to another dir
    another = tmp_path / "cfg2"
    res8 = runner.invoke(app, ["config", "init", "--dir", str(another)], env=env)
    assert res8.exit_code == 0
    assert (another / "config.json").exists()

