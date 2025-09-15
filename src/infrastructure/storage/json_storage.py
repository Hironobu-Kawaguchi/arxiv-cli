"""
JSON ストレージユーティリティ

ローカルファイルシステム上での JSON ベースの永続化を提供する。
安全な読み書き（アトミック書き込み）、ディレクトリ作成、
キャッシュ用のシンプルなファイルベースキー・バリューストアを含む。
"""

from __future__ import annotations

import json
import hashlib
import os
import time
from pathlib import Path
from typing import Any, Callable, Optional, TypeVar, Union, cast

from .config_storage import ConfigManager, get_config_manager

T = TypeVar("T")


class StorageError(Exception):
    """ストレージ操作で発生するエラー"""

    pass


class JsonStorage:
    """
    一般的な JSON ファイル読み書きユーティリティ

    - アトミック書き込み（テンポラリ→リネーム）
    - 親ディレクトリ自動作成
    - UTF-8 / ensure_ascii=False で保存
    """

    def __init__(self, file_path: Union[str, Path]):
        self.file_path = Path(file_path).expanduser()
        # 親ディレクトリを作成
        self.file_path.parent.mkdir(parents=True, exist_ok=True)

    def load(self, default: Optional[T] = None) -> Union[T, Any]:
        """
        JSON ファイルを読み込む

        Args:
            default: ファイルが存在しない場合のデフォルト値

        Returns:
            読み込んだオブジェクト（存在しない場合は default、未指定は None）

        Raises:
            StorageError: JSON デコード失敗や入出力エラー
        """
        if not self.file_path.exists():
            return default  # 型上 Union[T, Any] を返す

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise StorageError(f"JSON デコードに失敗しました: {self.file_path}") from e
        except OSError as e:
            raise StorageError(
                f"ファイル読み込みに失敗しました: {self.file_path}"
            ) from e

    def save(self, data: Any) -> None:
        """
        JSON データをアトミックに保存する

        Args:
            data: 保存する任意の JSON 互換データ

        Raises:
            StorageError: 保存時の入出力エラー
        """
        tmp_path = self.file_path.with_suffix(self.file_path.suffix + ".tmp")
        try:
            with open(tmp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            # os.replace はアトミックな置換を意図
            os.replace(tmp_path, self.file_path)
        except OSError as e:
            # テンポラリファイルが残っていればクリーンアップを試行
            try:
                if tmp_path.exists():
                    tmp_path.unlink()
            except OSError:
                pass
            raise StorageError(f"ファイル保存に失敗しました: {self.file_path}") from e


class FileCache:
    """
    シンプルなファイルベースキャッシュ

    - キーからハッシュ名を作り JSON で保存
    - TTL 秒で期限管理（保存時刻をメタに同梱）
    - ConfigManager の cache_dir を既定として利用
    """

    def __init__(
        self,
        cache_dir: Optional[Path] = None,
        config_manager: Optional[ConfigManager] = None,
    ) -> None:
        self._config = config_manager or get_config_manager()
        self.cache_dir: Path = cache_dir or self._config.get_cache_dir()
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_to_path(self, key: str) -> Path:
        h = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.cache_dir / f"{h}.json"

    def get(self, key: str, max_age_seconds: Optional[int] = None) -> Optional[Any]:
        """
        キャッシュを取得する

        Args:
            key: キャッシュキー
            max_age_seconds: 許容最大秒数（None の場合は期限無期限）

        Returns:
            値、期限切れまたは未存在の場合は None
        """
        path = self._key_to_path(key)
        if not path.exists():
            return None

        try:
            with open(path, "r", encoding="utf-8") as f:
                payload = json.load(f)
        except Exception:
            return None

        ts = cast(float, payload.get("_ts", 0.0))
        if max_age_seconds is not None and time.time() - ts > max_age_seconds:
            # 有効期限切れ → 削除して None
            try:
                path.unlink()
            except OSError:
                pass
            return None

        return payload.get("value")

    def set(self, key: str, value: Any) -> None:
        """キャッシュを保存する"""
        path = self._key_to_path(key)
        payload = {"_ts": time.time(), "value": value}
        JsonStorage(path).save(payload)

    def clear(self) -> int:
        """キャッシュディレクトリ内を削除し、削除数を返す"""
        count = 0
        for p in self.cache_dir.glob("*.json"):
            try:
                p.unlink()
                count += 1
            except OSError:
                continue
        return count

    def cleanup_expired(self, max_age_seconds: int) -> int:
        """期限切れエントリを削除し、削除数を返す"""
        now = time.time()
        removed = 0
        for p in self.cache_dir.glob("*.json"):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    payload = json.load(f)
                ts = float(payload.get("_ts", 0.0))
                if now - ts > max_age_seconds:
                    p.unlink()
                    removed += 1
            except Exception:
                # 壊れたファイルは削除
                try:
                    p.unlink()
                    removed += 1
                except OSError:
                    continue
        return removed
