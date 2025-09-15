"""
Paperモデルのユニットテスト

論文ドメインモデルの各機能が正しく動作することを確認する。
バリデーション、URL検証、表示メソッド、不変性のテストを行う。
"""

import pytest
from datetime import datetime

from src.domain.models.paper import Paper
from src.domain.models.author import Author


class TestPaper:
    """Paperモデルのテスト"""

    def setup_method(self):
        """各テストメソッドの前に実行される設定"""
        self.sample_authors = [
            Author(name="John Doe"),
            Author(name="Jane Smith", affiliation="MIT"),
        ]

        self.valid_paper_data = {
            "id": "2301.12345",
            "title": "Sample Paper Title",
            "authors": self.sample_authors,
            "summary": "This is a sample paper summary.",
            "published_date": datetime(2023, 1, 15),
            "updated_date": datetime(2023, 1, 20),
            "categories": ["cs.AI", "cs.LG"],
            "pdf_url": "https://arxiv.org/pdf/2301.12345.pdf",
            "abs_url": "https://arxiv.org/abs/2301.12345",
        }

    def test_paper_creation_with_required_fields(self):
        """必須フィールドのみでの論文作成が正常に動作することを確認"""
        paper = Paper(
            id="2301.12345",
            title="Sample Title",
            authors=self.sample_authors,
            summary="Sample summary",
            published_date=datetime(2023, 1, 15),
            updated_date=datetime(2023, 1, 20),
        )

        assert paper.id == "2301.12345"
        assert paper.title == "Sample Title"
        assert len(paper.authors) == 2
        assert paper.summary == "Sample summary"
        assert paper.categories == []
        assert paper.pdf_url == ""

    def test_paper_creation_with_all_fields(self):
        """すべてのフィールドを指定した論文作成が正常に動作することを確認"""
        paper = Paper(
            **self.valid_paper_data,
            source_url="https://arxiv.org/src/2301.12345",
            doi="10.1234/example.doi",
            journal_ref="Journal of AI Research",
            comments="Submitted to ICML 2023",
        )

        assert paper.source_url == "https://arxiv.org/src/2301.12345"
        assert paper.doi == "10.1234/example.doi"
        assert paper.journal_ref == "Journal of AI Research"
        assert paper.comments == "Submitted to ICML 2023"

    def test_paper_id_validation_empty(self):
        """空の論文IDでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["id"] = ""

        with pytest.raises(ValueError, match="論文IDは必須です"):
            Paper(**data)

    def test_paper_id_validation_whitespace(self):
        """空白のみの論文IDでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["id"] = "   "

        with pytest.raises(ValueError, match="論文IDは必須です"):
            Paper(**data)

    def test_paper_title_validation_empty(self):
        """空のタイトルでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["title"] = ""

        with pytest.raises(ValueError, match="論文タイトルは必須です"):
            Paper(**data)

    def test_paper_authors_validation_empty(self):
        """空の著者リストでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["authors"] = []

        with pytest.raises(ValueError, match="著者リストは空にできません"):
            Paper(**data)

    def test_paper_summary_validation_empty(self):
        """空の概要でエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["summary"] = ""

        with pytest.raises(ValueError, match="論文概要は必須です"):
            Paper(**data)

    def test_arxiv_id_validation_new_format_valid(self):
        """新形式のArXiv IDが正しく検証されることを確認"""
        valid_ids = ["2301.12345", "1909.01234", "2012.05678"]

        for arxiv_id in valid_ids:
            data = self.valid_paper_data.copy()
            data["id"] = arxiv_id
            paper = Paper(**data)
            assert paper.id == arxiv_id

    def test_arxiv_id_validation_old_format_valid(self):
        """旧形式のArXiv IDが正しく検証されることを確認"""
        valid_ids = ["math.NT/0309285", "cs.AI/9901001", "hep-ph/0012345"]

        for arxiv_id in valid_ids:
            data = self.valid_paper_data.copy()
            data["id"] = arxiv_id
            paper = Paper(**data)
            assert paper.id == arxiv_id

    def test_arxiv_id_validation_invalid_format(self):
        """無効なArXiv ID形式でエラーが発生することを確認"""
        invalid_ids = ["123456", "abc.def", "2301", "invalid-format"]

        for invalid_id in invalid_ids:
            data = self.valid_paper_data.copy()
            data["id"] = invalid_id
            with pytest.raises(ValueError, match="無効なArXiv ID形式です"):
                Paper(**data)

    def test_url_validation_invalid_pdf_url(self):
        """無効なPDF URLでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["pdf_url"] = "not-a-url"

        with pytest.raises(ValueError, match="無効なPDF URL形式です"):
            Paper(**data)

    def test_url_validation_invalid_abs_url(self):
        """無効なAbstract URLでエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["abs_url"] = "invalid-url-format"

        with pytest.raises(ValueError, match="無効なAbstract URL形式です"):
            Paper(**data)

    def test_date_validation_updated_before_published(self):
        """更新日が公開日より前の場合にエラーが発生することを確認"""
        data = self.valid_paper_data.copy()
        data["updated_date"] = datetime(2023, 1, 10)  # published_dateより前

        with pytest.raises(
            ValueError, match="更新日は公開日より後である必要があります"
        ):
            Paper(**data)

    def test_get_primary_category(self):
        """主要カテゴリが正しく取得できることを確認"""
        paper = Paper(**self.valid_paper_data)
        assert paper.get_primary_category() == "cs.AI"

        # カテゴリなしの場合
        data = self.valid_paper_data.copy()
        data["categories"] = []
        paper_no_cat = Paper(**data)
        assert paper_no_cat.get_primary_category() is None

    def test_get_authors_string_few_authors(self):
        """少数の著者の文字列表現が正しく動作することを確認"""
        paper = Paper(**self.valid_paper_data)
        assert paper.get_authors_string() == "John Doe, Jane Smith"

    def test_get_authors_string_many_authors(self):
        """多数の著者の文字列表現が正しく動作することを確認"""
        many_authors = [Author(name=f"Author {i}") for i in range(5)]
        data = self.valid_paper_data.copy()
        data["authors"] = many_authors

        paper = Paper(**data)
        result = paper.get_authors_string(max_authors=3)
        assert result == "Author 0, Author 1, Author 2 ほか2名"

    def test_get_formatted_date(self):
        """フォーマットされた日付が正しく取得できることを確認"""
        paper = Paper(**self.valid_paper_data)

        assert paper.get_formatted_date() == "2023-01-15"
        assert paper.get_formatted_date("%Y/%m/%d") == "2023/01/15"

    def test_get_truncated_summary(self):
        """切り詰められた概要が正しく動作することを確認"""
        long_summary = "This is a very long summary " * 20
        data = self.valid_paper_data.copy()
        data["summary"] = long_summary

        paper = Paper(**data)
        truncated = paper.get_truncated_summary(50)

        assert len(truncated) <= 53  # "..."を考慮
        assert truncated.endswith("...")

    def test_get_truncated_summary_short_text(self):
        """短いテキストの場合に切り詰められないことを確認"""
        paper = Paper(**self.valid_paper_data)
        original_summary = paper.summary
        truncated = paper.get_truncated_summary(200)

        assert truncated == original_summary
        assert not truncated.endswith("...")

    def test_has_source_files(self):
        """ソースファイルの有無チェックが正しく動作することを確認"""
        # ソースURLなし
        paper = Paper(**self.valid_paper_data)
        assert not paper.has_source_files()

        # ソースURLあり
        data = self.valid_paper_data.copy()
        data["source_url"] = "https://arxiv.org/src/2301.12345"
        paper_with_source = Paper(**data)
        assert paper_with_source.has_source_files()

    def test_is_published_in_journal(self):
        """ジャーナル掲載チェックが正しく動作することを確認"""
        # ジャーナル参照なし
        paper = Paper(**self.valid_paper_data)
        assert not paper.is_published_in_journal()

        # ジャーナル参照あり
        data = self.valid_paper_data.copy()
        data["journal_ref"] = "Nature AI"
        paper_with_journal = Paper(**data)
        assert paper_with_journal.is_published_in_journal()

        # DOIあり
        data2 = self.valid_paper_data.copy()
        data2["doi"] = "10.1038/s41586-023-12345-6"
        paper_with_doi = Paper(**data2)
        assert paper_with_doi.is_published_in_journal()

    def test_get_arxiv_url(self):
        """ArXiv URLが正しく生成されることを確認"""
        paper = Paper(**self.valid_paper_data)
        assert paper.get_arxiv_url() == "https://arxiv.org/abs/2301.12345"

    def test_get_pdf_filename_with_title(self):
        """タイトル付きPDFファイル名が正しく生成されることを確認"""
        paper = Paper(**self.valid_paper_data)
        filename = paper.get_pdf_filename(include_title=True)
        assert filename == "2301.12345_Sample_Paper_Title.pdf"

    def test_get_pdf_filename_without_title(self):
        """タイトルなしPDFファイル名が正しく生成されることを確認"""
        paper = Paper(**self.valid_paper_data)
        filename = paper.get_pdf_filename(include_title=False)
        assert filename == "2301.12345.pdf"

    def test_get_pdf_filename_long_title(self):
        """長いタイトルが適切に切り詰められることを確認"""
        data = self.valid_paper_data.copy()
        data["title"] = "A" * 100  # 非常に長いタイトル

        paper = Paper(**data)
        filename = paper.get_pdf_filename(include_title=True)

        # 長すぎる場合は切り詰められる
        assert len(filename) <= len("2301.12345_") + 50 + len(".pdf")
        assert filename.startswith("2301.12345_")
        assert filename.endswith(".pdf")

    def test_str_representation(self):
        """文字列表現が正しく動作することを確認"""
        paper = Paper(**self.valid_paper_data)
        expected = "Sample Paper Title (John Doe, Jane Smith) [2301.12345]"
        assert str(paper) == expected

    def test_repr_representation(self):
        """デバッグ用文字列表現が正しく動作することを確認"""
        paper = Paper(**self.valid_paper_data)
        repr_str = repr(paper)

        assert "Paper(" in repr_str
        assert "id='2301.12345'" in repr_str
        assert "authors=2" in repr_str

    def test_paper_immutability(self):
        """論文オブジェクトが不変であることを確認"""
        paper = Paper(**self.valid_paper_data)

        # frozen=Trueなので、フィールドを変更しようとするとエラーになる
        with pytest.raises(AttributeError):
            paper.title = "New Title"  # type: ignore
