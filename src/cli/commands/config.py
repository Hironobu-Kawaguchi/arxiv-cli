from __future__ import annotations

from typing import Any, Dict

import json
import typer

from ...infrastructure.storage.config_storage import get_config_manager


app = typer.Typer()


@app.command()
def list() -> None:  # noqa: A003 - command name
    """現在の設定を表示する"""
    cfg = get_config_manager().get_config().model_dump()
    typer.echo(json.dumps(cfg, indent=2, ensure_ascii=False))


@app.command()
def set(path: str, value: str) -> None:  # noqa: A003 - command name
    """
    設定を更新する

    path: ドット区切りで指定 (例: 'api.timeout')
    value: JSON 文字列 (例: '60' or '"DEBUG"' or '{"max_results": 20}')
    """
    parts = path.split(".")
    try:
        parsed: Any = json.loads(value)
    except json.JSONDecodeError:
        parsed = value

    # ネストした辞書を生成
    updates: Dict[str, Any] = parsed  # type: ignore[assignment]
    for key in reversed(parts):
        updates = {key: updates}  # type: ignore[assignment]

    get_config_manager().update_config(updates)
    typer.echo("Updated")
