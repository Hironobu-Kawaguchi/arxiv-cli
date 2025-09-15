"""
ArXivAPIClient のリトライとレート制限ハンドリングを検証
"""

from typing import Any

from src.infrastructure.apis.arxiv_api import ArXivAPIClient
import requests


def _xml_one() -> str:
    return """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
    <feed xmlns=\"http://www.w3.org/2005/Atom\">
        <entry>
            <id>http://arxiv.org/abs/2301.12345v1</id>
            <title>Sample</title>
            <summary>sum</summary>
            <published>2023-01-15T00:00:00Z</published>
            <updated>2023-01-20T00:00:00Z</updated>
            <author><name>John Doe</name></author>
            <category term=\"cs.AI\" />
            <link href=\"http://arxiv.org/abs/2301.12345\" rel=\"alternate\" type=\"text/html\"/>
            <link href=\"http://arxiv.org/pdf/2301.12345\" rel=\"related\" type=\"application/pdf\"/>
        </entry>
    </feed>"""


class FakeResp:
    def __init__(self, text: str = "", status: int = 200, headers: dict[str, str] | None = None):
        self.text = text
        self.status_code = status
        self.headers = headers or {}

    def raise_for_status(self) -> None:
        if self.status_code >= 400 and self.status_code != 429:
            raise Exception(f"HTTP {self.status_code}")


def test_make_request_retries_on_exception(monkeypatch):
    client = ArXivAPIClient(max_retries=2, rate_limit_delay=0.0)

    calls = {"n": 0}

    def fake_get(*args: Any, **kwargs: Any) -> Any:
        calls["n"] += 1
        if calls["n"] == 1:
            raise requests.exceptions.Timeout()
        return FakeResp(_xml_one())

    client.session.get = fake_get  # type: ignore[assignment]

    papers = client.search_papers("all:electron")
    assert len(papers) == 1
    assert calls["n"] == 2


def test_make_request_raises_rate_limit(monkeypatch):
    client = ArXivAPIClient(max_retries=0, rate_limit_delay=0.0)

    def fake_get(*args: Any, **kwargs: Any) -> Any:
        return FakeResp("", status=429, headers={"Retry-After": "0"})

    client.session.get = fake_get  # type: ignore[assignment]

    import pytest
    from src.infrastructure.apis.arxiv_api import RateLimitError

    with pytest.raises(RateLimitError):
        client.search_papers("all:electron")
