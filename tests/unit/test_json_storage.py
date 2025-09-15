"""
JSON ストレージユーティリティのユニットテスト
"""

import time
import json
from pathlib import Path

import pytest

from src.infrastructure.storage.json_storage import JsonStorage, StorageError, FileCache


def test_json_storage_save_and_load(temp_dir):
    path = temp_dir / "data.json"
    storage = JsonStorage(path)

    data = {"a": 1, "b": [1, 2, 3], "c": {"x": "y"}}
    storage.save(data)

    loaded = storage.load()
    assert loaded == data


def test_json_storage_load_default_when_missing(temp_dir):
    path = temp_dir / "missing.json"
    storage = JsonStorage(path)
    default_value = {"ok": True}
    assert storage.load(default=default_value) == default_value


def test_json_storage_invalid_json_raises(temp_dir):
    path = temp_dir / "broken.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{ invalid json ", encoding="utf-8")

    storage = JsonStorage(path)
    with pytest.raises(StorageError):
        storage.load()


def test_file_cache_set_get_and_expire(temp_dir):
    cache_dir = temp_dir / "cache"
    cache = FileCache(cache_dir=cache_dir)

    key = "sample-key"
    value = {"x": 1}
    cache.set(key, value)

    # 即時取得
    assert cache.get(key, max_age_seconds=60) == value

    # 期限切れをシミュレートするために直接書き換え
    for p in cache_dir.glob("*.json"):
        payload = json.loads(p.read_text(encoding="utf-8"))
        payload["_ts"] = 0  # 過去にする
        p.write_text(json.dumps(payload), encoding="utf-8")

    assert cache.get(key, max_age_seconds=1) is None

    # クリア
    cache.set("k2", 123)
    removed = cache.clear()
    assert removed >= 1

