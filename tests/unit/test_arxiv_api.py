"""
ArXiv API クライアントのテスト

ArXivAPIClientの各機能をテストし、正常動作とエラーハンドリングを確認する。
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import requests
import xml.etree.ElementTree as ET

from src.infrastructure.apis.arxiv_api import (
    ArXivAPIClient,
    SearchParams,
    SortOrder,
    SortDirection,
    APIError,
    RateLimitError,
    NetworkError,
    ParseError,
)
from src.domain.models.paper import Paper
from src.domain.models.author import Author


class TestArXivAPIClient:
    """ArXiv APIクライアントのテスト"""

    @pytest.fixture
    def api_client(self):
        """テスト用APIクライアント"""
        return ArXivAPIClient(
            timeout=10, rate_limit_delay=0.1, max_retries=2  # テスト用に短縮
        )

    @pytest.fixture
    def mock_xml_response(self):
        """モックXMLレスポンス"""
        return """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2301.12345v1</id>
    <updated>2023-01-20T00:00:00Z</updated>
    <published>2023-01-15T00:00:00Z</published>
    <title>Deep Learning Advances in 2023</title>
    <summary>Latest developments in deep learning techniques...</summary>
    <author>
      <name>Geoffrey Hinton</name>
      <arxiv:affiliation>University of Toronto</arxiv:affiliation>
    </author>
    <author>
      <name>Yoshua Bengio</name>
      <arxiv:affiliation>University of Montreal</arxiv:affiliation>
    </author>
    <arxiv:primary_category term="cs.AI"/>
    <category term="cs.LG" scheme="http://arxiv.org/schemas/atom"/>
    <link href="http://arxiv.org/abs/2301.12345v1" rel="alternate" type="text/html"/>
    <link title="pdf" href="http://arxiv.org/pdf/2301.12345v1.pdf" rel="related" type="application/pdf"/>
    <arxiv:doi>10.1000/example.doi</arxiv:doi>
    <arxiv:journal_ref>Nature Machine Intelligence, 2023</arxiv:journal_ref>
    <arxiv:comment>15 pages, 8 figures</arxiv:comment>
  </entry>
</feed>"""

    def test_client_initialization(self):
        """クライアント初期化のテスト"""
        client = ArXivAPIClient(
            base_url="http://test.example.com", timeout=60, rate_limit_delay=5.0
        )

        assert client.base_url == "http://test.example.com"
        assert client.timeout == 60
        assert client.rate_limit_delay == 5.0
        assert client._last_request_time is None

    def test_search_params_creation(self):
        """検索パラメータ作成のテスト"""
        params = SearchParams(
            query="machine learning",
            start=10,
            max_results=20,
            sort_by=SortOrder.LAST_UPDATED_DATE,
            sort_order=SortDirection.ASCENDING,
        )

        assert params.query == "machine learning"
        assert params.start == 10
        assert params.max_results == 20
        assert params.sort_by == SortOrder.LAST_UPDATED_DATE
        assert params.sort_order == SortDirection.ASCENDING

    def test_build_query_url(self, api_client):
        """クエリURL構築のテスト"""
        params = SearchParams(query="deep learning", start=5, max_results=15)

        url = api_client._build_query_url(params)

        assert "search_query=deep learning" in url
        assert "start=5" in url
        assert "max_results=15" in url
        assert "sortBy=relevance" in url
        assert "sortOrder=descending" in url

    @patch("requests.Session.get")
    def test_make_request_success(self, mock_get, api_client):
        """正常なHTTPリクエストのテスト"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "test response"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        response = api_client._make_request("http://test.example.com")

        assert response.text == "test response"
        mock_get.assert_called_once_with(
            "http://test.example.com", timeout=10
        )  # api_client fixture uses timeout=10

    @patch("requests.Session.get")
    def test_make_request_rate_limit(self, mock_get, api_client):
        """レート制限エラーのテスト"""
        mock_response = Mock()
        mock_response.status_code = 429
        mock_response.headers = {"Retry-After": "5.0"}
        mock_get.return_value = mock_response

        with pytest.raises(RateLimitError) as exc_info:
            api_client._make_request("http://test.example.com")

        assert exc_info.value.retry_after == 5.0

    @patch("requests.Session.get")
    @patch("time.sleep")  # sleepをモック化して高速化
    def test_make_request_retry_success(self, mock_sleep, mock_get, api_client):
        """リトライ成功のテスト"""
        # 最初の2回は失敗、3回目で成功
        mock_responses = [
            Mock(side_effect=requests.exceptions.ConnectionError("Connection failed")),
            Mock(side_effect=requests.exceptions.ConnectionError("Connection failed")),
            Mock(),
        ]

        success_response = Mock()
        success_response.status_code = 200
        success_response.text = "success"
        success_response.raise_for_status.return_value = None
        mock_responses[2] = success_response

        mock_get.side_effect = [
            requests.exceptions.ConnectionError("Connection failed"),
            requests.exceptions.ConnectionError("Connection failed"),
            success_response,
        ]

        response = api_client._make_request("http://test.example.com")

        assert response.text == "success"
        assert mock_get.call_count == 3
        assert mock_sleep.call_count == 2  # 2回のリトライでsleepが呼ばれる

    @patch("requests.Session.get")
    @patch("time.sleep")
    def test_make_request_retry_exhausted(self, mock_sleep, mock_get, api_client):
        """リトライ回数上限のテスト"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")

        with pytest.raises(NetworkError) as exc_info:
            api_client._make_request("http://test.example.com")

        assert "Request failed after 3 attempts" in str(exc_info.value)
        assert mock_get.call_count == 3  # max_retries=2なので計3回

    def test_parse_xml_response(self, api_client, mock_xml_response):
        """XML レスポンス解析のテスト"""
        papers = api_client._parse_xml_response(mock_xml_response)

        assert len(papers) == 1
        paper = papers[0]

        assert paper.id == "2301.12345"
        assert paper.title == "Deep Learning Advances in 2023"
        assert paper.summary == "Latest developments in deep learning techniques..."
        assert len(paper.authors) == 2
        assert paper.authors[0].name == "Geoffrey Hinton"
        assert paper.authors[0].affiliation == "University of Toronto"
        assert paper.authors[1].name == "Yoshua Bengio"
        assert paper.authors[1].affiliation == "University of Montreal"
        assert paper.published_date.year == 2023
        assert paper.published_date.month == 1
        assert paper.published_date.day == 15
        assert paper.updated_date.year == 2023
        assert paper.updated_date.month == 1
        assert paper.updated_date.day == 20
        assert "cs.AI" in paper.categories
        assert "cs.LG" in paper.categories
        assert paper.pdf_url == "http://arxiv.org/pdf/2301.12345v1.pdf"
        assert paper.abs_url == "http://arxiv.org/abs/2301.12345v1"
        assert paper.doi == "10.1000/example.doi"
        assert paper.journal_ref == "Nature Machine Intelligence, 2023"
        assert paper.comments == "15 pages, 8 figures"

    def test_parse_xml_response_invalid_xml(self, api_client):
        """無効なXMLのテスト"""
        invalid_xml = "This is not XML"

        with pytest.raises(ParseError) as exc_info:
            api_client._parse_xml_response(invalid_xml)

        assert "Failed to parse XML response" in str(exc_info.value)

    def test_parse_xml_response_missing_required_field(self, api_client):
        """必須フィールド欠如のテスト"""
        xml_missing_title = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom"
      xmlns:arxiv="http://arxiv.org/schemas/atom">
  <entry>
    <id>http://arxiv.org/abs/2301.12345v1</id>
    <updated>2023-01-20T00:00:00Z</updated>
    <published>2023-01-15T00:00:00Z</published>
    <summary>Test summary</summary>
    <author>
      <name>Test Author</name>
    </author>
    <arxiv:primary_category term="cs.AI"/>
    <link href="http://arxiv.org/abs/2301.12345v1" rel="alternate" type="text/html"/>
    <link title="pdf" href="http://arxiv.org/pdf/2301.12345v1.pdf" rel="related" type="application/pdf"/>
  </entry>
</feed>"""

        # タイトルが欠如しているエントリは無視され、結果は空リストになる
        papers = api_client._parse_xml_response(xml_missing_title)
        assert len(papers) == 0

    def test_extract_arxiv_id_variations(self, api_client):
        """ArXiv ID抽出のバリエーションテスト"""
        # バージョン付きID
        entry_xml = """<entry xmlns="http://www.w3.org/2005/Atom">
            <id>http://arxiv.org/abs/2301.12345v2</id>
        </entry>"""
        entry = ET.fromstring(entry_xml)
        namespaces = {"atom": "http://www.w3.org/2005/Atom"}

        arxiv_id = api_client._extract_arxiv_id(entry, namespaces)
        assert arxiv_id == "2301.12345"

        # バージョンなしID
        entry_xml_no_version = """<entry xmlns="http://www.w3.org/2005/Atom">
            <id>http://arxiv.org/abs/cs/0001001</id>
        </entry>"""
        entry_no_version = ET.fromstring(entry_xml_no_version)

        arxiv_id_no_version = api_client._extract_arxiv_id(entry_no_version, namespaces)
        assert arxiv_id_no_version == "cs/0001001"

    @patch("requests.Session.get")
    def test_search_papers_integration(self, mock_get, api_client, mock_xml_response):
        """論文検索の統合テスト"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_xml_response
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        papers = api_client.search_papers(
            query="deep learning", start=0, max_results=10
        )

        assert len(papers) == 1
        assert papers[0].title == "Deep Learning Advances in 2023"
        mock_get.assert_called_once()

    @patch("requests.Session.get")
    def test_get_paper_by_id(self, mock_get, api_client, mock_xml_response):
        """ID指定論文取得のテスト"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_xml_response
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        paper = api_client.get_paper_by_id("2301.12345")

        assert paper is not None
        assert paper.id == "2301.12345"
        assert paper.title == "Deep Learning Advances in 2023"

        # 正しいクエリが構築されたかチェック
        called_url = mock_get.call_args[0][0]
        assert "search_query=id:2301.12345" in called_url

    @patch("requests.Session.get")
    def test_get_paper_by_id_not_found(self, mock_get, api_client):
        """存在しない論文IDのテスト"""
        empty_xml = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
</feed>"""

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = empty_xml
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        paper = api_client.get_paper_by_id("nonexistent.id")

        assert paper is None

    @patch("requests.Session.get")
    def test_download_pdf(self, mock_get, api_client):
        """PDF ダウンロードのテスト"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.content = b"PDF binary data"
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        paper = Paper(
            id="2301.12345",
            title="Test Paper",
            authors=[Author(name="Test Author")],
            summary="Test summary",
            published_date=datetime.now(),
            updated_date=datetime.now(),
            categories=["cs.AI"],
            pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
            abs_url="https://arxiv.org/abs/2301.12345",
        )

        pdf_data = api_client.download_pdf(paper)

        assert pdf_data == b"PDF binary data"
        mock_get.assert_called_with(
            "https://arxiv.org/pdf/2301.12345.pdf", timeout=20
        )  # timeout * 2 = 10 * 2

    @patch("requests.Session.get")
    def test_download_pdf_error(self, mock_get, api_client):
        """PDF ダウンロードエラーのテスト"""
        mock_get.side_effect = requests.exceptions.ConnectionError("Download failed")

        paper = Paper(
            id="2301.12345",
            title="Test Paper",
            authors=[Author(name="Test Author")],
            summary="Test summary",
            published_date=datetime.now(),
            updated_date=datetime.now(),
            categories=["cs.AI"],
            pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
            abs_url="https://arxiv.org/abs/2301.12345",
        )

        with pytest.raises(NetworkError) as exc_info:
            api_client.download_pdf(paper)

        assert "Failed to download PDF" in str(exc_info.value)

    @patch("time.sleep")
    def test_rate_limiting(self, mock_sleep, api_client):
        """レート制限機能のテスト"""
        api_client.rate_limit_delay = 1.0

        # 最初のリクエストは即座に実行
        api_client._wait_for_rate_limit()
        api_client._update_request_time()

        # 2回目のリクエストは待機が必要
        api_client._wait_for_rate_limit()

        mock_sleep.assert_called_once()
        # sleepが約1.0秒で呼ばれることを確認（少し誤差があることを考慮）
        sleep_time = mock_sleep.call_args[0][0]
        assert 0.9 <= sleep_time <= 1.1

    def test_fallback_url_construction(self, api_client):
        """フォールバックURL構築のテスト"""
        # PDF URLが見つからない場合のフォールバック
        entry_xml = """<entry xmlns="http://www.w3.org/2005/Atom">
            <id>http://arxiv.org/abs/2301.12345v1</id>
        </entry>"""
        entry = ET.fromstring(entry_xml)
        namespaces = {"atom": "http://www.w3.org/2005/Atom"}

        pdf_url = api_client._extract_pdf_url(entry, namespaces)
        abs_url = api_client._extract_abs_url(entry, namespaces)

        assert pdf_url == "https://arxiv.org/pdf/2301.12345.pdf"
        assert abs_url == "https://arxiv.org/abs/2301.12345"

    def test_client_destructor(self, api_client):
        """デストラクタのテスト"""
        # セッションが存在することを確認
        assert hasattr(api_client, "session")

        # close メソッドをモック化
        api_client.session.close = Mock()

        # デストラクタを呼び出し
        api_client.__del__()

        # close が呼ばれたことを確認
        api_client.session.close.assert_called_once()


class TestAPIExceptions:
    """API例外クラスのテスト"""

    def test_rate_limit_error(self):
        """レート制限エラーのテスト"""
        error = RateLimitError(retry_after=5.0)

        assert error.retry_after == 5.0
        assert "Rate limit exceeded" in str(error)
        assert "5.0 seconds" in str(error)

    def test_rate_limit_error_without_retry_after(self):
        """リトライ時間なしのレート制限エラー"""
        error = RateLimitError()

        assert error.retry_after is None
        assert "None seconds" in str(error)

    def test_network_error(self):
        """ネットワークエラーのテスト"""
        error = NetworkError("Connection failed")

        assert str(error) == "Connection failed"

    def test_parse_error(self):
        """解析エラーのテスト"""
        error = ParseError("Invalid XML format")

        assert str(error) == "Invalid XML format"


class TestSortEnums:
    """ソート関連Enumのテスト"""

    def test_sort_order_values(self):
        """ソート順序の値テスト"""
        assert SortOrder.RELEVANCE.value == "relevance"
        assert SortOrder.LAST_UPDATED_DATE.value == "lastUpdatedDate"
        assert SortOrder.SUBMITTED_DATE.value == "submittedDate"

    def test_sort_direction_values(self):
        """ソート方向の値テスト"""
        assert SortDirection.ASCENDING.value == "ascending"
        assert SortDirection.DESCENDING.value == "descending"
