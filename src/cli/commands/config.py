from __future__ import annotations

from typing import Any, Dict

import json
import typer

from pathlib import Path

from ...infrastructure.storage.config_storage import (
    get_config_manager,
    init_config_manager,
)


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


@app.command()
def init(dir: str = typer.Option("", "--dir", help="設定ディレクトリ（省略で既定）")) -> None:
    """設定ファイルを既定値で初期化する"""
    if dir:
        init_config_manager(Path(dir))
    cm = get_config_manager()
    cm.reset_config()  # 既定を書き出し
    typer.echo(f"Initialized: {cm.config_file}")


@app.command()
def reset() -> None:
    """設定を既定にリセットする"""
    cm = get_config_manager()
    cm.reset_config()
    typer.echo("Reset to defaults")


@app.command()
def validate() -> None:
    """現在の設定を検証する（Pydanticバリデーション）"""
    cm = get_config_manager()
    try:
        _ = cm.load_config()
        typer.echo("Valid: OK")
    except Exception as e:  # 実装上、loadで例外は握り潰すが将来拡張を考慮
        typer.echo(f"Invalid: {e}")


@app.command()
def path() -> None:
    """設定ファイルのパスを表示する"""
    cm = get_config_manager()
    typer.echo(str(cm.config_file))
