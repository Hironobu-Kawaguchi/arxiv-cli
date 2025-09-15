"""
論文モデル

ArXiv論文の情報を表現するメインドメインモデル。
論文のメタデータ、著者情報、URL等を包括的に管理する。
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlparse

from .author import Author


@dataclass(frozen=True)
class Paper:
    """
    ArXiv論文を表すドメインモデル

    ArXiv APIから取得される論文情報を構造化して保持する。
    不変オブジェクトとして設計されており、一度作成後は変更できない。

    Attributes:
        id: ArXiv ID（例: "2301.12345"）
        title: 論文タイトル
        authors: 著者リスト
        summary: 論文概要
        published_date: 公開日時
        updated_date: 更新日時
        categories: カテゴリリスト（例: ["cs.AI", "cs.LG"]）
        pdf_url: PDF URL
        abs_url: Abstract URL
        source_url: LaTeXソースURL（オプション）
        doi: DOI（オプション）
        journal_ref: 雑誌参照（オプション）
        msc_class: MSCクラス（オプション）
        acm_class: ACMクラス（オプション）
        report_no: レポート番号（オプション）
        comments: コメント（オプション）
    """

    id: str
    title: str
    authors: List[Author]
    summary: str
    published_date: datetime
    updated_date: datetime
    categories: List[str] = field(default_factory=list)
    pdf_url: str = ""
    abs_url: str = ""
    source_url: Optional[str] = None
    doi: Optional[str] = None
    journal_ref: Optional[str] = None
    msc_class: Optional[str] = None
    acm_class: Optional[str] = None
    report_no: Optional[str] = None
    comments: Optional[str] = None

    def __post_init__(self) -> None:
        """
        オブジェクト初期化後の検証処理

        Raises:
            ValueError: 必須フィールドが無効な場合
        """
        # 必須フィールドの検証
        if not self.id or not self.id.strip():
            raise ValueError("論文IDは必須です")

        if not self.title or not self.title.strip():
            raise ValueError("論文タイトルは必須です")

        if not self.authors:
            raise ValueError("著者リストは空にできません")

        if not self.summary or not self.summary.strip():
            raise ValueError("論文概要は必須です")

        # ArXiv ID形式の検証（例: 2301.12345, math.NT/0309285）
        if not self._is_valid_arxiv_id(self.id):
            raise ValueError(f"無効なArXiv ID形式です: {self.id}")

        # URL形式の検証
        if self.pdf_url and not self._is_valid_url(self.pdf_url):
            raise ValueError(f"無効なPDF URL形式です: {self.pdf_url}")

        if self.abs_url and not self._is_valid_url(self.abs_url):
            raise ValueError(f"無効なAbstract URL形式です: {self.abs_url}")

        # 日付の論理的検証
        if self.updated_date < self.published_date:
            raise ValueError("更新日は公開日より後である必要があります")

    def _is_valid_arxiv_id(self, arxiv_id: str) -> bool:
        """
        ArXiv ID形式の検証

        Args:
            arxiv_id: 検証するArXiv ID

        Returns:
            True: 有効な形式の場合
            False: 無効な形式の場合
        """
        import re

        # 新形式: YYMM.NNNNN (例: 2301.12345)
        new_format = re.match(r"^\d{4}\.\d{4,5}$", arxiv_id)

        # 旧形式: subject-class/YYMMnnn (例: math.NT/0309285)
        old_format = re.match(r"^[a-z-]+(\.[A-Z]{2})?/\d{7}$", arxiv_id)

        return bool(new_format or old_format)

    def _is_valid_url(self, url: str) -> bool:
        """
        URL形式の検証

        Args:
            url: 検証するURL

        Returns:
            True: 有効なURL形式の場合
            False: 無効なURL形式の場合
        """
        try:
            result = urlparse(url)
            return bool(result.scheme and result.netloc)
        except Exception:
            return False

    def get_primary_category(self) -> Optional[str]:
        """
        主要カテゴリ（最初のカテゴリ）を取得する

        Returns:
            主要カテゴリ文字列、カテゴリがない場合はNone
        """
        return self.categories[0] if self.categories else None

    def get_authors_string(self, max_authors: int = 3) -> str:
        """
        著者リストを文字列として取得する

        Args:
            max_authors: 表示する最大著者数

        Returns:
            著者名を連結した文字列
        """
        if not self.authors:
            return "著者不明"

        author_names = [author.name for author in self.authors]

        if len(author_names) <= max_authors:
            return ", ".join(author_names)
        else:
            displayed = ", ".join(author_names[:max_authors])
            remaining = len(author_names) - max_authors
            return f"{displayed} ほか{remaining}名"

    def get_formatted_date(self, date_format: str = "%Y-%m-%d") -> str:
        """
        公開日を指定形式でフォーマットして取得する

        Args:
            date_format: 日付フォーマット文字列

        Returns:
            フォーマットされた日付文字列
        """
        return self.published_date.strftime(date_format)

    def get_truncated_summary(self, max_length: int = 200) -> str:
        """
        指定文字数で切り詰められた概要を取得する

        Args:
            max_length: 最大文字数

        Returns:
            切り詰められた概要文字列
        """
        if len(self.summary) <= max_length:
            return self.summary

        # 単語の途中で切らないよう配慮
        truncated = self.summary[:max_length].rsplit(" ", 1)[0]
        return f"{truncated}..."

    def has_source_files(self) -> bool:
        """
        ソースファイル（LaTeX等）が利用可能かどうかを確認する

        Returns:
            True: ソースファイルが利用可能
            False: PDFのみ利用可能
        """
        return bool(self.source_url)

    def is_published_in_journal(self) -> bool:
        """
        ジャーナルに掲載されているかどうかを確認する

        Returns:
            True: ジャーナル掲載あり
            False: プレプリントのみ
        """
        return bool(self.journal_ref or self.doi)

    def get_arxiv_url(self) -> str:
        """
        ArXiv抽象ページのURLを取得する

        Returns:
            ArXiv抽象ページのURL
        """
        return f"https://arxiv.org/abs/{self.id}"

    def get_pdf_filename(self, include_title: bool = True) -> str:
        """
        PDFファイル名を生成する

        Args:
            include_title: タイトルを含めるかどうか

        Returns:
            PDFファイル名
        """
        if include_title:
            # タイトルから無効な文字を除去
            safe_title = "".join(
                c for c in self.title if c.isalnum() or c in (" ", "-", "_")
            ).strip()
            safe_title = safe_title.replace(" ", "_")[:50]  # 長すぎる場合は切り詰め
            return f"{self.id}_{safe_title}.pdf"
        else:
            return f"{self.id}.pdf"

    def __str__(self) -> str:
        """文字列表現を返す"""
        return f"{self.title} ({self.get_authors_string()}) [{self.id}]"

    def __repr__(self) -> str:
        """デバッグ用の文字列表現を返す"""
        return f"Paper(id='{self.id}', title='{self.title[:50]}...', authors={len(self.authors)})"
