"""
Bookmarkモデルのユニットテスト

ブックマークドメインモデルの各機能が正しく動作することを確認する。
タグ管理、評価、読了状況、ダウンロード管理、日付操作のテストを行う。
"""

import pytest
from datetime import datetime, timedelta
from unittest.mock import patch

from src.domain.models.bookmark import Bookmark


class TestBookmark:
    """Bookmarkモデルのテスト"""

    def test_bookmark_creation_minimal(self):
        """最小限のフィールドでのブックマーク作成が正常に動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        assert bookmark.paper_id == "2301.12345"
        assert isinstance(bookmark.saved_date, datetime)
        assert len(bookmark.tags) == 0
        assert bookmark.notes == ""
        assert not bookmark.is_downloaded
        assert len(bookmark.download_formats) == 0
        assert bookmark.last_accessed is None
        assert bookmark.rating is None
        assert bookmark.read_status == "unread"

    def test_bookmark_creation_with_all_fields(self):
        """すべてのフィールドを指定したブックマーク作成が正常に動作することを確認"""
        saved_date = datetime(2023, 1, 15, 10, 30)
        last_accessed = datetime(2023, 1, 20, 15, 45)

        bookmark = Bookmark(
            paper_id="2301.12345",
            saved_date=saved_date,
            tags={"ai", "machine-learning", "research"},
            notes="Important paper for my thesis",
            is_downloaded=True,
            download_formats={"pdf", "latex"},
            last_accessed=last_accessed,
            rating=4,
            read_status="reading",
        )

        assert bookmark.paper_id == "2301.12345"
        assert bookmark.saved_date == saved_date
        assert bookmark.tags == {"ai", "machine-learning", "research"}
        assert bookmark.notes == "Important paper for my thesis"
        assert bookmark.is_downloaded
        assert bookmark.download_formats == {"pdf", "latex"}
        assert bookmark.last_accessed == last_accessed
        assert bookmark.rating == 4
        assert bookmark.read_status == "reading"

    def test_paper_id_validation_empty(self):
        """空の論文IDでエラーが発生することを確認"""
        with pytest.raises(ValueError, match="論文IDは必須です"):
            Bookmark(paper_id="")

    def test_paper_id_validation_whitespace(self):
        """空白のみの論文IDでエラーが発生することを確認"""
        with pytest.raises(ValueError, match="論文IDは必須です"):
            Bookmark(paper_id="   ")

    def test_rating_validation_invalid_low(self):
        """無効な評価値（下限）でエラーが発生することを確認"""
        with pytest.raises(ValueError, match="評価は1-5の範囲で指定してください"):
            Bookmark(paper_id="2301.12345", rating=0)

    def test_rating_validation_invalid_high(self):
        """無効な評価値（上限）でエラーが発生することを確認"""
        with pytest.raises(ValueError, match="評価は1-5の範囲で指定してください"):
            Bookmark(paper_id="2301.12345", rating=6)

    def test_read_status_validation_invalid(self):
        """無効な読了状況でエラーが発生することを確認"""
        with pytest.raises(ValueError, match="読了状況は"):
            Bookmark(paper_id="2301.12345", read_status="invalid")

    def test_download_formats_validation_invalid(self):
        """無効なダウンロードフォーマットでエラーが発生することを確認"""
        with pytest.raises(ValueError, match="無効なダウンロードフォーマット"):
            Bookmark(paper_id="2301.12345", download_formats={"invalid"})

    def test_tags_normalization(self):
        """タグの正規化が正しく行われることを確認"""
        bookmark = Bookmark(
            paper_id="2301.12345",
            tags={"  ai  ", "  ", "", "research", "   ai   "},  # 重複や空白を含む
        )

        # 空文字列や空白のみのタグが除去され、重複が削除される
        assert "ai" in bookmark.tags
        assert "research" in bookmark.tags
        assert "" not in bookmark.tags
        assert "  " not in bookmark.tags
        assert len(bookmark.tags) == 2

    def test_add_tag_new(self):
        """新しいタグの追加が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")
        result = bookmark.add_tag("ai")

        assert result is True
        assert "ai" in bookmark.tags

    def test_add_tag_existing(self):
        """既存タグの追加で False が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai"})
        result = bookmark.add_tag("AI")  # 大文字小文字は正規化される

        assert result is False
        assert len(bookmark.tags) == 1

    def test_add_tag_empty(self):
        """空タグの追加でエラーが発生することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        with pytest.raises(ValueError, match="空のタグは追加できません"):
            bookmark.add_tag("")

        with pytest.raises(ValueError, match="空のタグは追加できません"):
            bookmark.add_tag("   ")

    def test_remove_tag_existing(self):
        """既存タグの削除が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai", "research"})
        result = bookmark.remove_tag("ai")

        assert result is True
        assert "ai" not in bookmark.tags
        assert "research" in bookmark.tags

    def test_remove_tag_non_existing(self):
        """存在しないタグの削除で False が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai"})
        result = bookmark.remove_tag("research")

        assert result is False
        assert "ai" in bookmark.tags

    def test_has_tag(self):
        """タグの存在チェックが正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai", "research"})

        assert bookmark.has_tag("ai")
        assert bookmark.has_tag("AI")  # 大文字小文字は正規化される
        assert bookmark.has_tag("  ai  ")  # 空白は除去される
        assert not bookmark.has_tag("nonexistent")

    def test_add_download_format_valid(self):
        """有効なダウンロードフォーマットの追加が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")
        bookmark.add_download_format("pdf")

        assert "pdf" in bookmark.download_formats
        assert bookmark.is_downloaded is True

    def test_add_download_format_invalid(self):
        """無効なダウンロードフォーマットの追加でエラーが発生することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        with pytest.raises(ValueError, match="無効なフォーマット"):
            bookmark.add_download_format("invalid")

    def test_remove_download_format(self):
        """ダウンロードフォーマットの削除が正しく動作することを確認"""
        bookmark = Bookmark(
            paper_id="2301.12345", download_formats={"pdf", "latex"}, is_downloaded=True
        )

        bookmark.remove_download_format("pdf")
        assert "pdf" not in bookmark.download_formats
        assert "latex" in bookmark.download_formats
        assert bookmark.is_downloaded is True  # まだ他のフォーマットがある

        bookmark.remove_download_format("latex")
        assert len(bookmark.download_formats) == 0
        assert bookmark.is_downloaded is False  # すべてのフォーマットが削除された

    def test_update_notes(self):
        """メモの更新が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")
        bookmark.update_notes("  Important paper  ")

        assert bookmark.notes == "Important paper"  # 前後の空白が除去される

    def test_set_rating_valid(self):
        """有効な評価の設定が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        bookmark.set_rating(4)
        assert bookmark.rating == 4

        bookmark.set_rating(None)
        assert bookmark.rating is None

    def test_set_rating_invalid(self):
        """無効な評価の設定でエラーが発生することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        with pytest.raises(ValueError, match="評価は1-5の範囲で指定してください"):
            bookmark.set_rating(0)

    def test_set_read_status_valid(self):
        """有効な読了状況の設定が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        valid_statuses = ["unread", "reading", "read"]
        for status in valid_statuses:
            bookmark.set_read_status(status)
            assert bookmark.read_status == status

    def test_set_read_status_invalid(self):
        """無効な読了状況の設定でエラーが発生することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")

        with pytest.raises(ValueError, match="読了状況は"):
            bookmark.set_read_status("invalid")

    def test_mark_accessed(self):
        """アクセス日時の更新が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345")
        assert bookmark.last_accessed is None

        with patch("src.domain.models.bookmark.datetime") as mock_datetime:
            mock_now = datetime(2023, 1, 20, 12, 0)
            mock_datetime.now.return_value = mock_now

            bookmark.mark_accessed()
            assert bookmark.last_accessed == mock_now

    def test_get_tags_list(self):
        """ソートされたタグリストの取得が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"z-tag", "a-tag", "m-tag"})
        tags_list = bookmark.get_tags_list()

        assert tags_list == ["a-tag", "m-tag", "z-tag"]

    def test_get_download_formats_list(self):
        """ソートされたダウンロードフォーマットリストの取得が正しく動作することを確認"""
        bookmark = Bookmark(
            paper_id="2301.12345", download_formats={"pdf", "abstract", "latex", "meta"}
        )
        formats_list = bookmark.get_download_formats_list()

        assert formats_list == ["abstract", "latex", "meta", "pdf"]

    def test_get_days_since_saved(self):
        """保存からの経過日数計算が正しく動作することを確認"""
        past_date = datetime.now() - timedelta(days=5)
        bookmark = Bookmark(paper_id="2301.12345", saved_date=past_date)

        days = bookmark.get_days_since_saved()
        assert days == 5

    def test_get_days_since_accessed_with_access(self):
        """アクセスからの経過日数計算が正しく動作することを確認"""
        past_date = datetime.now() - timedelta(days=3)
        bookmark = Bookmark(paper_id="2301.12345", last_accessed=past_date)

        days = bookmark.get_days_since_accessed()
        assert days == 3

    def test_get_days_since_accessed_no_access(self):
        """アクセス履歴なしの場合に None が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345")
        days = bookmark.get_days_since_accessed()
        assert days is None

    def test_is_recently_saved(self):
        """最近保存されたかの判定が正しく動作することを確認"""
        # 5日前
        recent_date = datetime.now() - timedelta(days=5)
        recent_bookmark = Bookmark(paper_id="2301.12345", saved_date=recent_date)
        assert recent_bookmark.is_recently_saved(days=7)
        assert not recent_bookmark.is_recently_saved(days=3)

    def test_matches_tag_filter_empty_filter(self):
        """空のタグフィルターで True が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai"})
        assert bookmark.matches_tag_filter([])

    def test_matches_tag_filter_with_match(self):
        """マッチするタグがある場合に True が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai", "research"})
        assert bookmark.matches_tag_filter(["ai", "nonexistent"])

    def test_matches_tag_filter_no_match(self):
        """マッチするタグがない場合に False が返されることを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai"})
        assert not bookmark.matches_tag_filter(["research", "nlp"])

    def test_to_dict(self):
        """辞書形式への変換が正しく動作することを確認"""
        saved_date = datetime(2023, 1, 15, 10, 30)
        last_accessed = datetime(2023, 1, 20, 15, 45)

        bookmark = Bookmark(
            paper_id="2301.12345",
            saved_date=saved_date,
            tags={"ai", "research"},
            notes="Important paper",
            is_downloaded=True,
            download_formats={"pdf"},
            last_accessed=last_accessed,
            rating=4,
            read_status="reading",
        )

        data = bookmark.to_dict()

        assert data["paper_id"] == "2301.12345"
        assert data["saved_date"] == saved_date.isoformat()
        assert set(data["tags"]) == {"ai", "research"}
        assert data["notes"] == "Important paper"
        assert data["is_downloaded"] is True
        assert set(data["download_formats"]) == {"pdf"}
        assert data["last_accessed"] == last_accessed.isoformat()
        assert data["rating"] == 4
        assert data["read_status"] == "reading"

    def test_from_dict(self):
        """辞書からの変換が正しく動作することを確認"""
        data = {
            "paper_id": "2301.12345",
            "saved_date": "2023-01-15T10:30:00",
            "tags": ["ai", "research"],
            "notes": "Important paper",
            "is_downloaded": True,
            "download_formats": ["pdf"],
            "last_accessed": "2023-01-20T15:45:00",
            "rating": 4,
            "read_status": "reading",
        }

        bookmark = Bookmark.from_dict(data)

        assert bookmark.paper_id == "2301.12345"
        assert bookmark.saved_date == datetime(2023, 1, 15, 10, 30)
        assert bookmark.tags == {"ai", "research"}
        assert bookmark.notes == "Important paper"
        assert bookmark.is_downloaded is True
        assert bookmark.download_formats == {"pdf"}
        assert bookmark.last_accessed == datetime(2023, 1, 20, 15, 45)
        assert bookmark.rating == 4
        assert bookmark.read_status == "reading"

    def test_from_dict_minimal(self):
        """最小限のデータからの変換が正しく動作することを確認"""
        data = {"paper_id": "2301.12345", "saved_date": "2023-01-15T10:30:00"}

        bookmark = Bookmark.from_dict(data)

        assert bookmark.paper_id == "2301.12345"
        assert bookmark.saved_date == datetime(2023, 1, 15, 10, 30)
        assert len(bookmark.tags) == 0
        assert bookmark.notes == ""
        assert bookmark.last_accessed is None

    def test_str_representation(self):
        """文字列表現が正しく動作することを確認"""
        # タグなし
        bookmark = Bookmark(paper_id="2301.12345")
        assert str(bookmark) == "Bookmark(2301.12345)"

        # タグあり
        bookmark_with_tags = Bookmark(paper_id="2301.12345", tags={"ai", "research"})
        str_repr = str(bookmark_with_tags)
        assert "Bookmark(2301.12345)" in str_repr
        assert "[" in str_repr and "]" in str_repr

    def test_repr_representation(self):
        """デバッグ用文字列表現が正しく動作することを確認"""
        bookmark = Bookmark(paper_id="2301.12345", tags={"ai"}, read_status="reading")
        repr_str = repr(bookmark)

        assert "Bookmark(" in repr_str
        assert "paper_id='2301.12345'" in repr_str
        assert "tags=1" in repr_str
        assert "status='reading'" in repr_str
