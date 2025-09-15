"""
ブックマークモデル

ユーザーが保存した論文のブックマーク情報を管理するドメインモデル。
タグ付け、メモ、保存日時等の情報を保持する。
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Set


@dataclass
class Bookmark:
    """
    論文ブックマークを表すドメインモデル

    ユーザーがローカルに保存した論文の情報とメタデータを管理する。
    可変オブジェクトとして設計されており、タグやメモの追加・変更が可能。

    Attributes:
        paper_id: 論文のArXiv ID
        saved_date: ブックマーク保存日時
        tags: タグのセット
        notes: ユーザーメモ
        is_downloaded: ダウンロード済みフラグ
        download_formats: ダウンロード済みフォーマットのセット
        last_accessed: 最終アクセス日時（オプション）
        rating: ユーザー評価（1-5、オプション）
        read_status: 読了状況（"unread", "reading", "read"）
    """

    paper_id: str
    saved_date: datetime = field(default_factory=datetime.now)
    tags: Set[str] = field(default_factory=set)
    notes: str = ""
    is_downloaded: bool = False
    download_formats: Set[str] = field(default_factory=set)
    last_accessed: Optional[datetime] = None
    rating: Optional[int] = None
    read_status: str = "unread"

    def __post_init__(self) -> None:
        """
        オブジェクト初期化後の検証処理

        Raises:
            ValueError: フィールド値が無効な場合
        """
        if not self.paper_id or not self.paper_id.strip():
            raise ValueError("論文IDは必須です")

        if self.rating is not None and (self.rating < 1 or self.rating > 5):
            raise ValueError("評価は1-5の範囲で指定してください")

        if self.read_status not in ["unread", "reading", "read"]:
            raise ValueError(
                "読了状況は 'unread', 'reading', 'read' のいずれかを指定してください"
            )

        # タグの正規化（空文字列や空白のみのタグを除去）
        self.tags = {tag.strip() for tag in self.tags if tag.strip()}

        # ダウンロードフォーマットの正規化
        valid_formats = {"pdf", "latex", "abstract", "meta"}
        invalid_formats = self.download_formats - valid_formats
        if invalid_formats:
            raise ValueError(f"無効なダウンロードフォーマット: {invalid_formats}")

    def add_tag(self, tag: str) -> bool:
        """
        タグを追加する

        Args:
            tag: 追加するタグ

        Returns:
            True: 新しいタグが追加された場合
            False: 既に存在するタグの場合

        Raises:
            ValueError: 無効なタグの場合
        """
        if not tag or not tag.strip():
            raise ValueError("空のタグは追加できません")

        normalized_tag = tag.strip().lower()
        if normalized_tag in self.tags:
            return False

        self.tags.add(normalized_tag)
        return True

    def remove_tag(self, tag: str) -> bool:
        """
        タグを削除する

        Args:
            tag: 削除するタグ

        Returns:
            True: タグが削除された場合
            False: 存在しないタグの場合
        """
        normalized_tag = tag.strip().lower() if tag else ""
        if normalized_tag in self.tags:
            self.tags.remove(normalized_tag)
            return True
        return False

    def has_tag(self, tag: str) -> bool:
        """
        指定されたタグを持っているかチェックする

        Args:
            tag: チェックするタグ

        Returns:
            True: タグを持っている場合
            False: タグを持っていない場合
        """
        return tag.strip().lower() in self.tags

    def add_download_format(self, format_type: str) -> None:
        """
        ダウンロード済みフォーマットを追加する

        Args:
            format_type: フォーマット種別（pdf, latex, abstract, meta）

        Raises:
            ValueError: 無効なフォーマットの場合
        """
        valid_formats = {"pdf", "latex", "abstract", "meta"}
        if format_type not in valid_formats:
            raise ValueError(f"無効なフォーマット: {format_type}")

        self.download_formats.add(format_type)
        self.is_downloaded = True

    def remove_download_format(self, format_type: str) -> None:
        """
        ダウンロード済みフォーマットを削除する

        Args:
            format_type: フォーマット種別
        """
        self.download_formats.discard(format_type)
        if not self.download_formats:
            self.is_downloaded = False

    def update_notes(self, notes: str) -> None:
        """
        メモを更新する

        Args:
            notes: 新しいメモ内容
        """
        self.notes = notes.strip()

    def set_rating(self, rating: Optional[int]) -> None:
        """
        評価を設定する

        Args:
            rating: 評価値（1-5、Noneで未評価）

        Raises:
            ValueError: 無効な評価値の場合
        """
        if rating is not None and (rating < 1 or rating > 5):
            raise ValueError("評価は1-5の範囲で指定してください")
        self.rating = rating

    def set_read_status(self, status: str) -> None:
        """
        読了状況を設定する

        Args:
            status: 読了状況（"unread", "reading", "read"）

        Raises:
            ValueError: 無効な読了状況の場合
        """
        if status not in ["unread", "reading", "read"]:
            raise ValueError(
                "読了状況は 'unread', 'reading', 'read' のいずれかを指定してください"
            )
        self.read_status = status

    def mark_accessed(self) -> None:
        """最終アクセス日時を現在時刻に更新する"""
        self.last_accessed = datetime.now()

    def get_tags_list(self) -> List[str]:
        """
        タグをソートされたリストとして取得する

        Returns:
            アルファベット順にソートされたタグのリスト
        """
        return sorted(list(self.tags))

    def get_download_formats_list(self) -> List[str]:
        """
        ダウンロード済みフォーマットをソートされたリストとして取得する

        Returns:
            ソートされたフォーマットのリスト
        """
        return sorted(list(self.download_formats))

    def get_days_since_saved(self) -> int:
        """
        保存してからの経過日数を取得する

        Returns:
            経過日数
        """
        return (datetime.now() - self.saved_date).days

    def get_days_since_accessed(self) -> Optional[int]:
        """
        最終アクセスからの経過日数を取得する

        Returns:
            経過日数、アクセス履歴がない場合はNone
        """
        if self.last_accessed is None:
            return None
        return (datetime.now() - self.last_accessed).days

    def is_recently_saved(self, days: int = 7) -> bool:
        """
        最近保存されたかどうかをチェックする

        Args:
            days: 基準となる日数

        Returns:
            True: 指定日数以内に保存された場合
            False: それ以前に保存された場合
        """
        return self.get_days_since_saved() <= days

    def matches_tag_filter(self, tag_filter: List[str]) -> bool:
        """
        タグフィルターにマッチするかチェックする

        Args:
            tag_filter: フィルター用のタグリスト

        Returns:
            True: いずれかのタグにマッチする場合
            False: マッチするタグがない場合
        """
        if not tag_filter:
            return True

        filter_tags = {tag.strip().lower() for tag in tag_filter}
        return bool(self.tags.intersection(filter_tags))

    def to_dict(self) -> dict:
        """
        辞書形式でデータを出力する（JSON保存用）

        Returns:
            辞書形式のブックマークデータ
        """
        return {
            "paper_id": self.paper_id,
            "saved_date": self.saved_date.isoformat(),
            "tags": list(self.tags),
            "notes": self.notes,
            "is_downloaded": self.is_downloaded,
            "download_formats": list(self.download_formats),
            "last_accessed": (
                self.last_accessed.isoformat() if self.last_accessed else None
            ),
            "rating": self.rating,
            "read_status": self.read_status,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Bookmark":
        """
        辞書からブックマークオブジェクトを作成する

        Args:
            data: 辞書形式のブックマークデータ

        Returns:
            Bookmarkオブジェクト
        """
        bookmark = cls(
            paper_id=data["paper_id"],
            saved_date=datetime.fromisoformat(data["saved_date"]),
            tags=set(data.get("tags", [])),
            notes=data.get("notes", ""),
            is_downloaded=data.get("is_downloaded", False),
            download_formats=set(data.get("download_formats", [])),
            rating=data.get("rating"),
            read_status=data.get("read_status", "unread"),
        )

        if data.get("last_accessed"):
            bookmark.last_accessed = datetime.fromisoformat(data["last_accessed"])

        return bookmark

    def __str__(self) -> str:
        """文字列表現を返す"""
        tag_str = f" [{', '.join(sorted(self.tags))}]" if self.tags else ""
        return f"Bookmark({self.paper_id}){tag_str}"

    def __repr__(self) -> str:
        """デバッグ用の文字列表現を返す"""
        return f"Bookmark(paper_id='{self.paper_id}', tags={len(self.tags)}, status='{self.read_status}')"
