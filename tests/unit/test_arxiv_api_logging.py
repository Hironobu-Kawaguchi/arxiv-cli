"""
ArXivAPIClient の検索時間ログを検証
"""

from typing import Any
import types

from src.infrastructure.apis.arxiv_api import ArXivAPIClient


def _fake_xml() -> str:
    return """<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
        <entry>
            <id>http://arxiv.org/abs/2301.12345v1</id>
            <title>Sample</title>
            <summary>sum</summary>
            <published>2023-01-15T00:00:00Z</published>
            <updated>2023-01-20T00:00:00Z</updated>
            <author><name>John Doe</name></author>
            <category term="cs.AI" />
            <link href="http://arxiv.org/abs/2301.12345" rel="alternate" type="text/html"/>
            <link href="http://arxiv.org/pdf/2301.12345" rel="related" type="application/pdf"/>
        </entry>
    </feed>"""


class FakeResp:
    status_code = 200
    headers = {"content-type": "application/atom+xml"}

    def __init__(self, text: str):
        self.text = text

    def raise_for_status(self) -> None:
        return None


def test_search_logs_elapsed_time(caplog):
    client = ArXivAPIClient()

    # session.get の差し替え
    def fake_get(*args: Any, **kwargs: Any) -> Any:  # type: ignore[override]
        return FakeResp(_fake_xml())

    client.session.get = fake_get  # type: ignore[assignment]

    with caplog.at_level("INFO"):
        client.search_papers("all:electron")

    assert any("Search completed: found" in rec.message and " ms" in rec.message for rec in caplog.records)
