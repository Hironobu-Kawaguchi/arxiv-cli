"""
download_pdf_stream の 429 リトライ検証
"""

from typing import Any

from src.infrastructure.apis.arxiv_api import ArXivAPIClient
from src.domain.models.paper import Paper
from src.domain.models.author import Author
from datetime import datetime


def _paper() -> Paper:
    return Paper(
        id="2301.99990",
        title="PDF",
        authors=[Author(name="A")],
        summary="s",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.99990.pdf",
        abs_url="https://arxiv.org/abs/2301.99990",
    )


class FakeResp:
    def __init__(self, content: bytes, status: int, headers: dict[str, str]):
        self.content = content
        self.status_code = status
        self.headers = headers

    def raise_for_status(self) -> None:
        if self.status_code >= 400 and self.status_code != 429:
            raise Exception("HTTP")

    def iter_content(self, n: int):  # pragma: no cover - trivial
        yield self.content


def test_pdf_stream_retries_on_429(monkeypatch):
    client = ArXivAPIClient(max_retries=1, rate_limit_delay=0.0)

    seq = [
        FakeResp(b"", 429, {"Retry-After": "0"}),
        FakeResp(b"%PDF-1.4\n%content", 200, {"Content-Length": "16"}),
    ]

    def fake_get(*args: Any, **kwargs: Any):
        return seq.pop(0)

    client.session.get = fake_get  # type: ignore[assignment]

    iterator, total = client.download_pdf_stream(_paper())
    assert total == 16
    assert next(iterator).startswith(b"%PDF")

