"""
SearchService のユニットテスト
"""

from typing import List
from datetime import datetime
from unittest.mock import MagicMock

from src.application.services.search_service import SearchService
from src.infrastructure.apis.arxiv_api import ArXivAPIClient
from src.domain.models.paper import Paper
from src.domain.models.author import Author


def make_paper() -> Paper:
    return Paper(
        id="2301.12345",
        title="Sample",
        authors=[Author(name="John Doe")],
        summary="summary",
        published_date=datetime(2023, 1, 1),
        updated_date=datetime(2023, 1, 2),
        categories=["cs.AI"],
        pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
        abs_url="https://arxiv.org/abs/2301.12345",
    )


class FakeClient(ArXivAPIClient):
    def __init__(self) -> None:
        pass  # 実ネットワークを使わない

    def search_papers(self, *args, **kwargs) -> List[Paper]:
        return [make_paper()]


def test_search_service_basic():
    client = FakeClient()
    service = SearchService(api_client=client)
    res = service.search("machine learning", max_results=5)
    assert len(res) == 1
    assert res[0].id == "2301.12345"

