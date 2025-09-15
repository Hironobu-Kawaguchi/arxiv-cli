#!/usr/bin/env python3
"""
ドメインモデル実動作デモ

ArXiv CLI のドメインモデル（Author, Paper, Bookmark）の
実際の使用例と機能確認を行うデモスクリプト。

実行方法:
    uv run python examples/domain_model_demo.py
"""

from datetime import datetime, timedelta
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from src.domain.models import Author, Paper, Bookmark


def main():
    """メインデモ関数"""
    console = Console()

    console.print(Panel.fit("📚 ArXiv CLI ドメインモデル実動作デモ", style="bold blue"))

    # 1. Authorモデルのデモ
    demo_author_model(console)

    # 2. Paperモデルのデモ
    demo_paper_model(console)

    # 3. Bookmarkモデルのデモ
    demo_bookmark_model(console)

    # 4. 統合使用例のデモ
    demo_integrated_usage(console)

    console.print(
        Panel.fit("✅ 全てのドメインモデルが正常に動作しています", style="bold green")
    )


def demo_author_model(console: Console):
    """Authorモデルのデモ"""
    console.print("\n[bold yellow]1. Authorモデルのデモ[/bold yellow]")

    # 著者の作成
    authors = [
        Author(name="Geoffrey Hinton", affiliation="University of Toronto"),
        Author(
            name="Yoshua Bengio",
            affiliation="University of Montreal",
            email="bengio@iro.umontreal.ca",
            orcid="0000-0002-3863-8693",
        ),
        Author(name="Yann LeCun", affiliation="NYU & Meta"),
        Author(name="Andrew Ng"),  # 所属なし
    ]

    # 著者情報の表示
    table = Table(title="著者リスト")
    table.add_column("名前", style="cyan")
    table.add_column("所属", style="magenta")
    table.add_column("短縮形", style="green")
    table.add_column("連絡先", style="yellow")

    for author in authors:
        contact = "あり" if author.has_contact_info() else "なし"
        table.add_row(
            author.name,
            author.affiliation or "未設定",
            author.get_short_name(),
            contact,
        )

    console.print(table)


def demo_paper_model(console: Console):
    """Paperモデルのデモ"""
    console.print("\n[bold yellow]2. Paperモデルのデモ[/bold yellow]")

    # サンプル論文の作成
    authors = [
        Author(name="Vaswani, Ashish"),
        Author(name="Shazeer, Noam"),
        Author(name="Parmar, Niki"),
    ]

    paper = Paper(
        id="1706.03762",
        title="Attention Is All You Need",
        authors=authors,
        summary="The dominant sequence transduction models are based on complex recurrent or "
        "convolutional neural networks that include an encoder and a decoder. The best "
        "performing models also connect the encoder and decoder through an attention mechanism.",
        published_date=datetime(2017, 6, 12),
        updated_date=datetime(2017, 6, 12),
        categories=["cs.CL", "cs.AI", "cs.LG"],
        pdf_url="https://arxiv.org/pdf/1706.03762.pdf",
        abs_url="https://arxiv.org/abs/1706.03762",
        source_url="https://arxiv.org/src/1706.03762",
        doi="10.48550/arXiv.1706.03762",
        comments="15 pages, 5 figures",
    )

    # 論文情報の表示
    console.print(f"[bold]タイトル:[/bold] {paper.title}")
    console.print(f"[bold]ArXiv ID:[/bold] {paper.id}")
    console.print(f"[bold]著者:[/bold] {paper.get_authors_string()}")
    console.print(f"[bold]カテゴリ:[/bold] {', '.join(paper.categories)}")
    console.print(f"[bold]公開日:[/bold] {paper.get_formatted_date()}")
    console.print(f"[bold]主要カテゴリ:[/bold] {paper.get_primary_category()}")
    console.print(
        f"[bold]ソースファイル:[/bold] {'あり' if paper.has_source_files() else 'なし'}"
    )
    console.print(
        f"[bold]ジャーナル掲載:[/bold] {'あり' if paper.is_published_in_journal() else 'なし'}"
    )
    console.print(f"[bold]ArXiv URL:[/bold] {paper.get_arxiv_url()}")
    console.print(f"[bold]PDFファイル名:[/bold] {paper.get_pdf_filename()}")

    # 概要の切り詰め表示
    console.print(f"\n[bold]概要（200文字）:[/bold] {paper.get_truncated_summary(200)}")


def demo_bookmark_model(console: Console):
    """Bookmarkモデルのデモ"""
    console.print("\n[bold yellow]3. Bookmarkモデルのデモ[/bold yellow]")

    # ブックマークの作成と操作
    bookmark = Bookmark(
        paper_id="1706.03762", saved_date=datetime.now() - timedelta(days=7)
    )

    # タグの追加
    bookmark.add_tag("transformer")
    bookmark.add_tag("attention")
    bookmark.add_tag("nlp")
    bookmark.add_tag("重要")

    # メタ情報の設定
    bookmark.set_rating(5)
    bookmark.set_read_status("read")
    bookmark.update_notes("Transformerの原著論文。必読。")

    # ダウンロード情報の設定
    bookmark.add_download_format("pdf")
    bookmark.add_download_format("latex")
    bookmark.mark_accessed()

    # ブックマーク情報の表示
    info_table = Table(title="ブックマーク詳細")
    info_table.add_column("項目", style="cyan")
    info_table.add_column("値", style="white")

    info_table.add_row("論文ID", bookmark.paper_id)
    info_table.add_row("保存日", bookmark.saved_date.strftime("%Y-%m-%d"))
    info_table.add_row("タグ", ", ".join(bookmark.get_tags_list()))
    info_table.add_row("評価", f"{bookmark.rating}/5" if bookmark.rating else "未評価")
    info_table.add_row("読了状況", bookmark.read_status)
    info_table.add_row("メモ", bookmark.notes)
    info_table.add_row(
        "ダウンロード済み", "はい" if bookmark.is_downloaded else "いいえ"
    )
    info_table.add_row("フォーマット", ", ".join(bookmark.get_download_formats_list()))
    info_table.add_row("保存からの日数", f"{bookmark.get_days_since_saved()}日")
    info_table.add_row("最近保存", "はい" if bookmark.is_recently_saved() else "いいえ")

    console.print(info_table)


def demo_integrated_usage(console: Console):
    """統合使用例のデモ"""
    console.print("\n[bold yellow]4. 統合使用例のデモ[/bold yellow]")

    # 複数の論文とブックマークを管理する例
    papers_data = [
        (
            "2017.01",
            "1706.03762",
            "Attention Is All You Need",
            ["Vaswani", "Shazeer"],
            ["transformer", "nlp"],
            5,
        ),
        (
            "2018.10",
            "1810.04805",
            "BERT: Pre-training of Deep Bidirectional Transformers",
            ["Devlin", "Chang"],
            ["bert", "language-model"],
            5,
        ),
        (
            "2019.02",
            "1902.02671",
            "Transformer-XL: Attentive Language Models Beyond a Fixed-Length Context",
            ["Dai", "Yang"],
            ["transformer", "language-model"],
            4,
        ),
        (
            "2020.05",
            "2005.14165",
            "GPT-3: Language Models are Few-Shot Learners",
            ["Brown", "Mann"],
            ["gpt", "language-model"],
            5,
        ),
    ]

    bookmarks = []

    for date_str, paper_id, title, author_names, tags, rating in papers_data:
        # 日付の解析
        year, month = map(int, date_str.split("."))
        date = datetime(2000 + year, month, 1)

        # 著者の作成
        authors = [Author(name=name) for name in author_names]

        # 論文の作成
        paper = Paper(
            id=paper_id,
            title=title,
            authors=authors,
            summary=f"Sample summary for {title}",
            published_date=date,
            updated_date=date,
            categories=["cs.CL", "cs.AI"],
        )

        # ブックマークの作成
        bookmark = Bookmark(paper_id=paper_id)
        for tag in tags:
            bookmark.add_tag(tag)
        bookmark.set_rating(rating)
        bookmark.set_read_status("read" if rating == 5 else "reading")

        bookmarks.append((paper, bookmark))

    # 統合テーブルの表示
    integrated_table = Table(title="研究進捗管理ダッシュボード")
    integrated_table.add_column("論文", style="cyan")
    integrated_table.add_column("著者", style="magenta")
    integrated_table.add_column("タグ", style="green")
    integrated_table.add_column("評価", style="yellow")
    integrated_table.add_column("状況", style="blue")

    for paper, bookmark in bookmarks:
        integrated_table.add_row(
            f"{paper.title[:40]}..." if len(paper.title) > 40 else paper.title,
            paper.get_authors_string(max_authors=2),
            ", ".join(bookmark.get_tags_list()[:3]),
            f"{bookmark.rating}/5",
            "✅ 完了" if bookmark.read_status == "read" else "📖 読書中",
        )

    console.print(integrated_table)

    # フィルタリング例
    console.print("\n[bold cyan]タグフィルタリング例:[/bold cyan]")
    language_model_papers = [
        (paper, bookmark)
        for paper, bookmark in bookmarks
        if bookmark.matches_tag_filter(["language-model"])
    ]

    console.print(f"言語モデル関連論文: {len(language_model_papers)}件")
    for paper, bookmark in language_model_papers:
        console.print(f"  • {paper.title} (評価: {bookmark.rating}/5)")


def demo_json_serialization(console: Console):
    """JSON シリアライゼーションのデモ"""
    console.print("\n[bold yellow]5. JSON シリアライゼーションのデモ[/bold yellow]")

    # ブックマークの作成
    bookmark = Bookmark(paper_id="2301.12345")
    bookmark.add_tag("test")
    bookmark.set_rating(4)
    bookmark.update_notes("テスト用ブックマーク")

    # JSON変換
    json_data = bookmark.to_dict()
    console.print("JSON変換結果:")
    console.print(json_data)

    # JSON から復元
    restored_bookmark = Bookmark.from_dict(json_data)
    console.print(f"\n復元されたブックマーク: {restored_bookmark}")
    console.print(
        f"同一性チェック: {'✅ 成功' if restored_bookmark.paper_id == bookmark.paper_id else '❌ 失敗'}"
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        console = Console()
        console.print(f"[bold red]エラーが発生しました:[/bold red] {e}")
        raise
