from __future__ import annotations

import functools
from typing import Any, Callable, TypeVar, cast

import typer

F = TypeVar("F", bound=Callable[..., Any])


def friendly_errors(func: F) -> F:
    """CLIコマンド向けの簡易エラーハンドラ

    例外をキャッチして分かりやすいメッセージを表示し、終了コード1で終了する。
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return func(*args, **kwargs)
        except typer.Exit:
            # 明示的なExitはそのまま
            raise
        except Exception as e:
            typer.echo(f"Error: {e}")
            raise typer.Exit(code=1)

    return cast(F, wrapper)

