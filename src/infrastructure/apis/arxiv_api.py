"""
ArXiv API クライアント

ArXiv APIとの通信を管理し、論文検索・取得機能を提供する。
レート制限、リトライ機構、エラーハンドリングを含む。
"""

import time
import asyncio
from typing import List, Optional, Dict, Any, Union, Iterator, Tuple
from datetime import datetime, timedelta
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from enum import Enum
import logging

import requests
import httpx
from pydantic import BaseModel, Field, validator

from ...domain.models.paper import Paper
from ...domain.models.author import Author
from ...infrastructure.logging.logger import get_logger


class SortOrder(Enum):
    """ArXiv API 検索結果のソート順序"""

    RELEVANCE = "relevance"
    LAST_UPDATED_DATE = "lastUpdatedDate"
    SUBMITTED_DATE = "submittedDate"


class SortDirection(Enum):
    """ソート方向"""

    ASCENDING = "ascending"
    DESCENDING = "descending"


@dataclass
class SearchParams:
    """ArXiv API 検索パラメータ"""

    query: str
    start: int = 0
    max_results: int = 10
    sort_by: SortOrder = SortOrder.RELEVANCE
    sort_order: SortDirection = SortDirection.DESCENDING


class APIError(Exception):
    """API関連エラーの基底クラス"""

    pass


class RateLimitError(APIError):
    """レート制限エラー"""

    def __init__(self, retry_after: Optional[float] = None):
        self.retry_after = retry_after
        super().__init__(f"Rate limit exceeded. Retry after {retry_after} seconds")


class NetworkError(APIError):
    """ネットワークエラー"""

    pass


class ParseError(APIError):
    """レスポンス解析エラー"""

    pass


class ArXivAPIClient:
    """ArXiv API クライアント

    ArXiv APIとの通信を管理し、論文検索・取得機能を提供する。
    レート制限を守り、適切なエラーハンドリングとリトライ機能を実装。
    """

    def __init__(
        self,
        base_url: str = "http://export.arxiv.org/api/query",
        timeout: int = 30,
        rate_limit_delay: float = 3.0,
        max_retries: int = 3,
        retry_backoff_factor: float = 1.5,
    ):
        """APIクライアントを初期化

        Args:
            base_url: ArXiv API のベースURL
            timeout: リクエストタイムアウト（秒）
            rate_limit_delay: リクエスト間隔（秒）
            max_retries: 最大リトライ回数
            retry_backoff_factor: リトライ時のバックオフ係数
        """
        self.base_url = base_url
        self.timeout = timeout
        self.rate_limit_delay = rate_limit_delay
        self.max_retries = max_retries
        self.retry_backoff_factor = retry_backoff_factor

        # レート制限管理
        self._last_request_time: Optional[datetime] = None

        # ログ設定
        self.logger = get_logger().get_app_logger()

        # HTTPセッション設定
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": "ArXiv-CLI/1.0 (https://github.com/your-repo/arxiv-cli)"}
        )

        self.logger.info(f"ArXiv API client initialized with base_url={base_url}")

    def _wait_for_rate_limit(self) -> None:
        """レート制限を守るための待機処理"""
        if self._last_request_time is None:
            return

        elapsed = (datetime.now() - self._last_request_time).total_seconds()
        if elapsed < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - elapsed
            self.logger.debug(f"Rate limiting: waiting {wait_time:.2f}s")
            time.sleep(wait_time)

    def _update_request_time(self) -> None:
        """最後のリクエスト時刻を更新"""
        self._last_request_time = datetime.now()

    def _build_query_url(self, params: SearchParams) -> str:
        """検索クエリURLを構築

        Args:
            params: 検索パラメータ

        Returns:
            構築されたURL
        """
        query_params = {
            "search_query": params.query,
            "start": params.start,
            "max_results": params.max_results,
            "sortBy": params.sort_by.value,
            "sortOrder": params.sort_order.value,
        }

        # URLクエリ文字列を構築
        query_string = "&".join([f"{k}={v}" for k, v in query_params.items()])
        url = f"{self.base_url}?{query_string}"

        self.logger.debug(f"Built query URL: {url}")
        return url

    def _make_request(self, url: str) -> requests.Response:
        """HTTPリクエストを実行（リトライ機能付き）

        Args:
            url: リクエストURL

        Returns:
            レスポンス

        Raises:
            NetworkError: ネットワークエラー
            RateLimitError: レート制限エラー
        """
        last_exception = None

        for attempt in range(self.max_retries + 1):
            try:
                # レート制限を守る
                self._wait_for_rate_limit()

                # リクエスト実行
                self.logger.debug(f"Making request to {url} (attempt {attempt + 1})")
                response = self.session.get(url, timeout=self.timeout)

                # 最後のリクエスト時刻を更新
                self._update_request_time()

                # HTTPステータスチェック
                if response.status_code == 429:
                    retry_after = float(
                        response.headers.get("Retry-After", self.rate_limit_delay)
                    )
                    raise RateLimitError(retry_after)

                response.raise_for_status()
                return response

            except requests.exceptions.RequestException as e:
                last_exception = e
                self.logger.warning(f"Request failed (attempt {attempt + 1}): {e}")

                if attempt < self.max_retries:
                    # 指数バックオフで待機
                    wait_time = self.rate_limit_delay * (
                        self.retry_backoff_factor**attempt
                    )
                    self.logger.info(f"Retrying in {wait_time:.2f}s...")
                    time.sleep(wait_time)
                    continue

        # すべてのリトライが失敗
        raise NetworkError(
            f"Request failed after {self.max_retries + 1} attempts: {last_exception}"
        )

    def _parse_xml_response(self, xml_content: str) -> List[Paper]:
        """XML レスポンスを解析してPaperオブジェクトのリストに変換

        Args:
            xml_content: ArXiv API からのXMLレスポンス

        Returns:
            Paperオブジェクトのリスト

        Raises:
            ParseError: XML解析エラー
        """
        try:
            # XML名前空間の定義
            namespaces = {
                "atom": "http://www.w3.org/2005/Atom",
                "arxiv": "http://arxiv.org/schemas/atom",
            }

            root = ET.fromstring(xml_content)
            papers = []

            # エントリを処理
            for entry in root.findall("atom:entry", namespaces):
                try:
                    # 基本情報の抽出
                    paper_id = self._extract_arxiv_id(entry, namespaces)
                    title = self._extract_title(entry, namespaces)
                    summary = self._extract_summary(entry, namespaces)
                    authors = self._extract_authors(entry, namespaces)
                    published_date = self._extract_date(
                        entry, "atom:published", namespaces
                    )
                    updated_date = self._extract_date(entry, "atom:updated", namespaces)
                    categories = self._extract_categories(entry, namespaces)
                    pdf_url = self._extract_pdf_url(entry, namespaces)
                    abs_url = self._extract_abs_url(entry, namespaces)

                    # オプション情報の抽出
                    doi = self._extract_doi(entry, namespaces)
                    journal_ref = self._extract_journal_ref(entry, namespaces)
                    comments = self._extract_comments(entry, namespaces)

                    # Paperオブジェクトの作成
                    paper = Paper(
                        id=paper_id,
                        title=title,
                        authors=authors,
                        summary=summary,
                        published_date=published_date,
                        updated_date=updated_date,
                        categories=categories,
                        pdf_url=pdf_url,
                        abs_url=abs_url,
                        doi=doi,
                        journal_ref=journal_ref,
                        comments=comments,
                    )

                    papers.append(paper)

                except Exception as e:
                    self.logger.warning(f"Failed to parse paper entry: {e}")
                    continue

            self.logger.info(
                f"Successfully parsed {len(papers)} papers from XML response"
            )
            return papers

        except ET.ParseError as e:
            raise ParseError(f"Failed to parse XML response: {e}")

    def _extract_arxiv_id(self, entry: ET.Element, namespaces: Dict[str, str]) -> str:
        """ArXiv IDを抽出"""
        id_elem = entry.find("atom:id", namespaces)
        if id_elem is None or not id_elem.text:
            raise ParseError("Missing ArXiv ID")

        # URLからIDを抽出
        url = id_elem.text

        # http://arxiv.org/abs/ の部分を削除
        if "arxiv.org/abs/" in url:
            arxiv_id = url.split("arxiv.org/abs/")[-1]
        else:
            # フォールバック: 最後の'/'以降を取得
            arxiv_id = url.split("/")[-1]

        # バージョン番号を削除 (例: 2301.12345v1 -> 2301.12345)
        if "v" in arxiv_id:
            arxiv_id = arxiv_id.split("v")[0]

        return arxiv_id

    def _extract_title(self, entry: ET.Element, namespaces: Dict[str, str]) -> str:
        """タイトルを抽出"""
        title_elem = entry.find("atom:title", namespaces)
        if title_elem is None or not title_elem.text:
            raise ParseError("Missing title")

        # 改行と余分な空白を正規化
        return " ".join(title_elem.text.strip().split())

    def _extract_summary(self, entry: ET.Element, namespaces: Dict[str, str]) -> str:
        """概要を抽出"""
        summary_elem = entry.find("atom:summary", namespaces)
        if summary_elem is None or not summary_elem.text:
            raise ParseError("Missing summary")

        # 改行と余分な空白を正規化
        return " ".join(summary_elem.text.strip().split())

    def _extract_authors(
        self, entry: ET.Element, namespaces: Dict[str, str]
    ) -> List[Author]:
        """著者リストを抽出"""
        authors = []
        for author_elem in entry.findall("atom:author", namespaces):
            name_elem = author_elem.find("atom:name", namespaces)
            if name_elem is not None and name_elem.text:
                # アフィリエーション情報の抽出を試行
                affiliation_elem = author_elem.find("arxiv:affiliation", namespaces)
                affiliation = (
                    affiliation_elem.text if affiliation_elem is not None else None
                )

                author = Author(name=name_elem.text.strip(), affiliation=affiliation)
                authors.append(author)

        if not authors:
            raise ParseError("No authors found")

        return authors

    def _extract_date(
        self, entry: ET.Element, tag: str, namespaces: Dict[str, str]
    ) -> datetime:
        """日付を抽出"""
        date_elem = entry.find(tag, namespaces)
        if date_elem is None or not date_elem.text:
            raise ParseError(f"Missing date: {tag}")

        # ISO形式の日付を解析
        try:
            return datetime.fromisoformat(date_elem.text.replace("Z", "+00:00"))
        except ValueError as e:
            raise ParseError(f"Invalid date format: {e}")

    def _extract_categories(
        self, entry: ET.Element, namespaces: Dict[str, str]
    ) -> List[str]:
        """カテゴリリストを抽出"""
        categories = []

        # primary category
        primary_category = entry.find("arxiv:primary_category", namespaces)
        if primary_category is not None:
            term = primary_category.get("term")
            if term:
                categories.append(term)

        # additional categories
        for category_elem in entry.findall("atom:category", namespaces):
            term = category_elem.get("term")
            if term and term not in categories:
                categories.append(term)

        return categories

    def _extract_pdf_url(self, entry: ET.Element, namespaces: Dict[str, str]) -> str:
        """PDF URLを抽出"""
        for link_elem in entry.findall("atom:link", namespaces):
            if link_elem.get("type") == "application/pdf":
                href = link_elem.get("href")
                if href:
                    return href

        # フォールバック: IDからPDF URLを構築
        id_elem = entry.find("atom:id", namespaces)
        if id_elem is not None and id_elem.text:
            arxiv_id = id_elem.text.split("/")[-1]
            if "v" in arxiv_id:
                arxiv_id = arxiv_id.split("v")[0]
            return f"https://arxiv.org/pdf/{arxiv_id}.pdf"

        raise ParseError("PDF URL not found")

    def _extract_abs_url(self, entry: ET.Element, namespaces: Dict[str, str]) -> str:
        """Abstract URLを抽出"""
        for link_elem in entry.findall("atom:link", namespaces):
            if link_elem.get("rel") == "alternate":
                href = link_elem.get("href")
                if href:
                    return href

        # フォールバック: IDからAbstract URLを構築
        id_elem = entry.find("atom:id", namespaces)
        if id_elem is not None and id_elem.text:
            arxiv_id = id_elem.text.split("/")[-1]
            if "v" in arxiv_id:
                arxiv_id = arxiv_id.split("v")[0]
            return f"https://arxiv.org/abs/{arxiv_id}"

        raise ParseError("Abstract URL not found")

    def _extract_doi(
        self, entry: ET.Element, namespaces: Dict[str, str]
    ) -> Optional[str]:
        """DOIを抽出（オプション）"""
        doi_elem = entry.find("arxiv:doi", namespaces)
        return doi_elem.text.strip() if doi_elem is not None and doi_elem.text else None

    def _extract_journal_ref(
        self, entry: ET.Element, namespaces: Dict[str, str]
    ) -> Optional[str]:
        """雑誌参照を抽出（オプション）"""
        journal_elem = entry.find("arxiv:journal_ref", namespaces)
        return (
            journal_elem.text.strip()
            if journal_elem is not None and journal_elem.text
            else None
        )

    def _extract_comments(
        self, entry: ET.Element, namespaces: Dict[str, str]
    ) -> Optional[str]:
        """コメントを抽出（オプション）"""
        comment_elem = entry.find("arxiv:comment", namespaces)
        return (
            comment_elem.text.strip()
            if comment_elem is not None and comment_elem.text
            else None
        )

    def search_papers(
        self,
        query: str,
        start: int = 0,
        max_results: int = 10,
        sort_by: SortOrder = SortOrder.RELEVANCE,
        sort_order: SortDirection = SortDirection.DESCENDING,
    ) -> List[Paper]:
        """論文を検索

        Args:
            query: 検索クエリ
            start: 開始位置
            max_results: 最大結果数
            sort_by: ソート基準
            sort_order: ソート順序

        Returns:
            検索結果のPaperリスト

        Raises:
            APIError: API関連エラー
        """
        params = SearchParams(
            query=query,
            start=start,
            max_results=max_results,
            sort_by=sort_by,
            sort_order=sort_order,
        )

        self.logger.info(
            f"Searching papers: query='{query}', start={start}, max_results={max_results}"
        )
        t0 = time.perf_counter()

        # URLを構築
        url = self._build_query_url(params)

        # リクエスト実行
        response = self._make_request(url)

        # レスポンス解析
        papers = self._parse_xml_response(response.text)

        elapsed = (time.perf_counter() - t0) * 1000
        self.logger.info(
            f"Search completed: found {len(papers)} papers in {elapsed:.1f} ms"
        )
        return papers

    def get_paper_by_id(self, arxiv_id: str) -> Optional[Paper]:
        """ArXiv IDで論文を取得

        Args:
            arxiv_id: ArXiv ID（例: 2301.12345）

        Returns:
            Paper オブジェクト、見つからない場合は None

        Raises:
            APIError: API関連エラー
        """
        self.logger.info(f"Getting paper by ID: {arxiv_id}")

        # ID検索クエリを構築
        query = f"id:{arxiv_id}"
        papers = self.search_papers(query, max_results=1)

        if papers:
            self.logger.info(f"Found paper: {papers[0].title}")
            return papers[0]
        else:
            self.logger.warning(f"Paper not found: {arxiv_id}")
            return None

    def download_pdf(self, paper: Paper) -> bytes:
        """PDF ファイルをダウンロード

        Args:
            paper: ダウンロードする論文

        Returns:
            PDF バイナリデータ

        Raises:
            NetworkError: ダウンロードエラー
        """
        self.logger.info(f"Downloading PDF: {paper.id}")

        # レート制限を守る
        self._wait_for_rate_limit()

        try:
            response = self.session.get(
                paper.pdf_url, timeout=self.timeout * 2
            )  # PDF は大きいのでタイムアウトを長く
            response.raise_for_status()

            # 最後のリクエスト時刻を更新
            self._update_request_time()

            self.logger.info(f"PDF download completed: {len(response.content)} bytes")
            return bytes(response.content)

        except requests.exceptions.RequestException as e:
            raise NetworkError(f"Failed to download PDF: {e}")

    def download_pdf_stream(self, paper: Paper) -> Tuple[Iterator[bytes], int]:
        """PDF をストリーミングでダウンロード（メモリ効率）

        Returns:
            (チャンクイテレータ, 総バイト数)
        """
        url = paper.pdf_url
        last_exception: Optional[Exception] = None

        for attempt in range(self.max_retries + 1):
            try:
                self._wait_for_rate_limit()
                resp = self.session.get(url, timeout=self.timeout * 2, stream=True)
                self._update_request_time()

                if resp.status_code == 429:
                    retry_after = float(
                        resp.headers.get("Retry-After", self.rate_limit_delay)
                    )
                    raise RateLimitError(retry_after)

                resp.raise_for_status()
                total = int(resp.headers.get("Content-Length", 0))
                return resp.iter_content(8192), total

            except RateLimitError as e:
                last_exception = e
                wait_time = e.retry_after or self.rate_limit_delay
                self.logger.info(f"Rate limited. Retrying in {wait_time:.2f}s...")
                time.sleep(wait_time)
            except requests.exceptions.RequestException as e:
                last_exception = e
                if attempt < self.max_retries:
                    wait_time = self.rate_limit_delay * (self.retry_backoff_factor**attempt)
                    self.logger.info(
                        f"PDF stream failed (attempt {attempt + 1}): {e}. Retrying in {wait_time:.2f}s"
                    )
                    time.sleep(wait_time)
                else:
                    break

        raise NetworkError(
            f"Failed to stream PDF after {self.max_retries + 1} attempts: {last_exception}"
        )

    def download_source(
        self, arxiv_id: str, stream: bool = False
    ) -> Union[bytes, Tuple[Iterator[bytes], int]]:
        """
        LaTeX ソースをダウンロード

        Args:
            arxiv_id: ArXiv ID（例: 2301.12345）
            stream: True の場合はストリーム（イテレータ, total_bytes）を返す

        Returns:
            bytes もしくは (Iterator[bytes], total_bytes)
        """
        self.logger.info(f"Downloading source (latex): {arxiv_id}")

        url = f"https://arxiv.org/src/{arxiv_id}"

        last_exception: Optional[Exception] = None
        for attempt in range(self.max_retries + 1):
            try:
                # レート制限を考慮
                self._wait_for_rate_limit()

                if stream:
                    resp = self.session.get(url, timeout=self.timeout * 2, stream=True)
                    # リクエスト時刻更新
                    self._update_request_time()
                    if resp.status_code == 429:
                        retry_after = float(
                            resp.headers.get("Retry-After", self.rate_limit_delay)
                        )
                        raise RateLimitError(retry_after)
                    resp.raise_for_status()
                    total = int(resp.headers.get("Content-Length", 0))
                    return resp.iter_content(8192), total
                else:
                    resp = self.session.get(url, timeout=self.timeout * 2)
                    # リクエスト時刻更新
                    self._update_request_time()
                    if resp.status_code == 429:
                        retry_after = float(
                            resp.headers.get("Retry-After", self.rate_limit_delay)
                        )
                        raise RateLimitError(retry_after)
                    resp.raise_for_status()
                    return bytes(resp.content)

            except RateLimitError as e:
                last_exception = e
                wait_time = e.retry_after or self.rate_limit_delay
                self.logger.info(f"Rate limited. Retrying in {wait_time:.2f}s...")
                time.sleep(wait_time)
                continue
            except requests.exceptions.RequestException as e:
                last_exception = e
                if attempt < self.max_retries:
                    wait_time = self.rate_limit_delay * (self.retry_backoff_factor**attempt)
                    self.logger.info(
                        f"Source download failed (attempt {attempt + 1}): {e}. Retrying in {wait_time:.2f}s"
                    )
                    time.sleep(wait_time)
                    continue

        raise NetworkError(
            f"Failed to download source after {self.max_retries + 1} attempts: {last_exception}"
        )

    def __del__(self) -> None:
        """デストラクタ - HTTPセッションを閉じる"""
        if hasattr(self, "session"):
            self.session.close()
