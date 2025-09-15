"""
Authorモデルのユニットテスト

著者ドメインモデルの各機能が正しく動作することを確認する。
バリデーション、表示メソッド、不変性のテストを行う。
"""

import pytest

from src.domain.models.author import Author


class TestAuthor:
    """Authorモデルのテスト"""

    def test_author_creation_with_required_fields(self):
        """必須フィールドのみでの著者作成が正常に動作することを確認"""
        author = Author(name="John Doe")

        assert author.name == "John Doe"
        assert author.affiliation is None
        assert author.email is None
        assert author.orcid is None

    def test_author_creation_with_all_fields(self):
        """すべてのフィールドを指定した著者作成が正常に動作することを確認"""
        author = Author(
            name="Jane Smith",
            affiliation="MIT",
            email="jane@example.com",
            orcid="0000-0000-0000-0001",
        )

        assert author.name == "Jane Smith"
        assert author.affiliation == "MIT"
        assert author.email == "jane@example.com"
        assert author.orcid == "0000-0000-0000-0001"

    def test_author_name_validation_empty_string(self):
        """空文字列の著者名でエラーが発生することを確認"""
        with pytest.raises(ValueError, match="著者名は必須です"):
            Author(name="")

    def test_author_name_validation_whitespace_only(self):
        """空白のみの著者名でエラーが発生することを確認"""
        with pytest.raises(ValueError, match="著者名は必須です"):
            Author(name="   ")

    def test_author_name_normalization(self):
        """著者名の前後の空白が正規化されることを確認"""
        author = Author(name="  John Doe  ")
        assert author.name == "John Doe"

    def test_get_display_name_without_affiliation(self):
        """所属なしの表示名が正しく取得できることを確認"""
        author = Author(name="John Doe")
        assert author.get_display_name() == "John Doe"

    def test_get_display_name_with_affiliation(self):
        """所属ありの表示名が正しく取得できることを確認"""
        author = Author(name="Jane Smith", affiliation="MIT")
        assert author.get_display_name() == "Jane Smith (MIT)"

    def test_get_short_name_single_name(self):
        """単一名の短縮形が正しく取得できることを確認"""
        author = Author(name="Einstein")
        assert author.get_short_name() == "Einstein"

    def test_get_short_name_full_name(self):
        """フルネームの短縮形が正しく取得できることを確認"""
        author = Author(name="Albert Einstein")
        assert author.get_short_name() == "Einstein, A."

    def test_get_short_name_three_names(self):
        """3つの名前の短縮形が正しく取得できることを確認"""
        author = Author(name="John Robert Smith")
        assert author.get_short_name() == "Smith, J."

    def test_has_contact_info_no_contact(self):
        """連絡先情報なしの場合のチェックが正しく動作することを確認"""
        author = Author(name="John Doe")
        assert not author.has_contact_info()

    def test_has_contact_info_with_email(self):
        """メールアドレスありの場合のチェックが正しく動作することを確認"""
        author = Author(name="John Doe", email="john@example.com")
        assert author.has_contact_info()

    def test_has_contact_info_with_orcid(self):
        """ORCID ありの場合のチェックが正しく動作することを確認"""
        author = Author(name="John Doe", orcid="0000-0000-0000-0001")
        assert author.has_contact_info()

    def test_has_contact_info_with_both(self):
        """メールとORCID両方ありの場合のチェックが正しく動作することを確認"""
        author = Author(
            name="John Doe", email="john@example.com", orcid="0000-0000-0000-0001"
        )
        assert author.has_contact_info()

    def test_str_representation(self):
        """文字列表現が正しく動作することを確認"""
        author = Author(name="John Doe", affiliation="MIT")
        assert str(author) == "John Doe (MIT)"

        author_no_affiliation = Author(name="Jane Smith")
        assert str(author_no_affiliation) == "Jane Smith"

    def test_repr_representation(self):
        """デバッグ用文字列表現が正しく動作することを確認"""
        author = Author(name="John Doe", affiliation="MIT")
        assert repr(author) == "Author(name='John Doe', affiliation='MIT')"

    def test_author_immutability(self):
        """著者オブジェクトが不変であることを確認"""
        author = Author(name="John Doe")

        # frozen=Trueなので、フィールドを変更しようとするとエラーになる
        with pytest.raises(AttributeError):
            author.name = "Jane Smith"  # type: ignore

    def test_author_equality(self):
        """同じデータの著者オブジェクトが等価として扱われることを確認"""
        author1 = Author(name="John Doe", affiliation="MIT")
        author2 = Author(name="John Doe", affiliation="MIT")
        author3 = Author(name="Jane Smith", affiliation="MIT")

        assert author1 == author2
        assert author1 != author3

    def test_author_hashable(self):
        """著者オブジェクトがハッシュ可能であることを確認（frozenのため）"""
        author1 = Author(name="John Doe", affiliation="MIT")
        author2 = Author(name="John Doe", affiliation="MIT")

        # セットに追加できることを確認
        author_set = {author1, author2}
        assert len(author_set) == 1  # 同じ内容なので1つのみ

    def test_edge_cases_empty_fields(self):
        """空文字列のオプションフィールドが適切に処理されることを確認"""
        # 空文字列はNoneと区別される
        author = Author(name="John Doe", affiliation="", email="")

        assert author.affiliation == ""
        assert author.email == ""
        assert not author.has_contact_info()  # 空文字列は連絡先として扱わない
