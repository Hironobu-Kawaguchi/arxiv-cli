"""
ダウンロード履歴管理

フォーマット別のダウンロード履歴を JSON で永続化する。
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, UTC
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config_storage import ConfigManager, get_config_manager
from .json_storage import JsonStorage


@dataclass
class DownloadRecord:
    arxiv_id: str
    format: str
    path: str
    timestamp: str  # ISO


class DownloadHistoryManager:
    def __init__(self, config_manager: Optional[ConfigManager] = None) -> None:
        self._config = config_manager or get_config_manager()
        history_file = Path(self._config.get_config().storage.history_file).expanduser()
        self._storage = JsonStorage(history_file)

    def add(self, arxiv_id: str, format: str, path: Path) -> None:
        data: Dict[str, Any] = self._storage.load(default={"records": []})
        recs: List[Dict[str, Any]] = data.get("records", [])
        record = DownloadRecord(
            arxiv_id=arxiv_id,
            format=format,
            path=str(path),
            timestamp=datetime.now(UTC).isoformat(),
        )
        recs.append(asdict(record))
        self._storage.save({"records": recs})

    def list(self) -> List[DownloadRecord]:
        data: Dict[str, Any] = self._storage.load(default={"records": []})
        recs: List[Dict[str, Any]] = data.get("records", [])
        return [DownloadRecord(**r) for r in recs]
