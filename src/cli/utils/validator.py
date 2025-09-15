from __future__ import annotations

from datetime import datetime
import re


def validate_date(date_str: str) -> datetime:
    return datetime.fromisoformat(date_str)


def is_valid_arxiv_id(arxiv_id: str) -> bool:
    new_format = re.match(r"^\d{4}\.\d{4,5}$", arxiv_id)
    old_format = re.match(r"^[a-z-]+(\.[A-Z]{2})?/\d{7}$", arxiv_id)
    return bool(new_format or old_format)
