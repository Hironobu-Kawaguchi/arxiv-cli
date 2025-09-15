# ArXiv CLI

AI研究者向けのArXiv論文検索・管理CLIアプリケーション

## 概要

ArXiv CLIは、ArXiv論文データベースを効率的に検索・管理できる論文検索ツールです。研究者が最新論文を素早く見つけ、整理できる機能を提供します。

### 主な機能

- **論文検索**: キーワード、著者名、カテゴリによる柔軟な論文検索
- **マルチフォーマット対応**: PDF、LaTeX、Abstract等の複数形式対応
- **ブックマーク管理**: 興味のある論文をローカルに保存・管理
- **タグ機能**: 論文の分類・整理
- **設定管理**: ユーザー設定のカスタマイズ

## 要件

### 環境
- Python 3.12 以上
- インターネット接続（ArXiv API アクセス用）

### インストール

```bash
# リポジトリのクローン
git clone <repository-url>
cd arxiv-cli

# 依存関係のインストール
uv sync

# ドメインモデルの動作確認
uv run python -c "from src.domain.models import Paper, Author, Bookmark; print('ドメインモデル読み込み成功')"
```

## 開発状況

このプロジェクトは仕様駆動開発形式で進行中です。

### 完了済み（マイルストーン1-2）

#### プロジェクト基盤
- クリーンアーキテクチャの実装（CLI/Application/Domain/Infrastructure）
- 依存関係管理（uv/pyproject.toml/API/ストレージ層）
- 設定管理システム（Pydantic + JSON設定）
- テスト基盤（pytest + coverage 80%以上目標）

#### ドメインモデル
- **Author モデル**: 著者情報のデータクラス
- **Paper モデル**: 論文情報・ArXiv IDとメタデータ
- **Bookmark モデル**: ブックマーク機能とタグ管理
- **リポジトリインターフェース**: データアクセス抽象化

**テスト数**: 86テスト実装済み（Author: 20, Paper: 28, Bookmark: 38）

### 今後の開発（マイルストーン3-12）

- ArXiv API連携とデータ取得
- データ永続化（JSON ストレージ）
- アプリケーション層実装
- CLI コマンド実装
- 論文検索・ブックマーク機能
- マルチフォーマットダウンロード機能

## ディレクトリ構成

```
arxiv-cli/
├── src/
│   ├── cli/                    # CLI層 - ユーザーUI
│   ├── application/            # アプリケーション層 - ビジネスロジック
│   ├── domain/                 # ドメイン層 - ビジネスルールとモデル
│   └── infrastructure/         # インフラ層 - 外部連携
├── tests/                      # テスト関連
├── config/                     # 設定ファイル
└── docs/                       # ドキュメント
```

## 開発・テスト

### 開発コマンド

```bash
# 依存関係インストール
uv sync

# テスト実行
uv run pytest                   # 全テスト
uv run pytest tests/unit/      # 単体テスト
uv run pytest --cov=src        # カバレッジ測定

# コード品質チェック
uv run black .                  # コードフォーマット
uv run mypy src/               # 型チェック
uv run flake8                  # リント

# デモ・動作確認
uv run python examples/domain_model_demo.py  # ドメインモデル実行例
```

## アプリケーション層（サービス/ユースケース）

- サービス: `SearchService`, `BookmarkService`, `DownloadService`
- ユースケース: `src/application/usecases/` の薄い関数（CLI から呼び出しやすい形）

使用例（擬似コード）:
```python
from src.application.services.search_service import SearchService
svc = SearchService()
papers = svc.search("machine learning", max_results=5)
```

### 使用例（予定）

```python
from datetime import datetime
from src.domain.models import Paper, Author, Bookmark

# 著者作成
authors = [
    Author(name="Geoffrey Hinton", affiliation="University of Toronto"),
    Author(name="Yoshua Bengio", affiliation="University of Montreal")
]

# 論文作成
paper = Paper(
    id="2301.12345",
    title="Deep Learning Advances in 2023",
    authors=authors,
    summary="Latest developments in deep learning...",
    published_date=datetime(2023, 1, 15),
    updated_date=datetime(2023, 1, 20),
    categories=["cs.AI", "cs.LG"],
    pdf_url="https://arxiv.org/pdf/2301.12345.pdf",
    abs_url="https://arxiv.org/abs/2301.12345"
)

# ブックマーク作成・管理
bookmark = Bookmark(paper_id=paper.id)
bookmark.add_tag("deep-learning")
bookmark.add_tag("important")
bookmark.set_rating(5)
bookmark.set_read_status("reading")

print(f"論文: {paper}")
print(f"著者: {paper.get_authors_string()}")
print(f"ブックマーク: {bookmark}")
```

## 設定

アプリケーション設定は `~/.arxiv-cli/config.json` に保存されます。

```json
{
  "api": {
    "base_url": "http://export.arxiv.org/api/query",
    "timeout": 30,
    "rate_limit_delay": 3.0
  },
  "storage": {
    "download_dir": "~/Downloads/arxiv",
    "cache_dir": "~/.arxiv-cli/cache"
  },
  "display": {
    "max_results": 10,
    "date_format": "%Y-%m-%d"
  },
  "download": {
    "default_formats": ["pdf"],
    "create_subdirs": true
  }
}
```

## データ保存

- ブックマークは `~/.arxiv-cli/bookmarks.json` に JSON 形式で保存されます。
- API 応答等のキャッシュは `~/.arxiv-cli/cache/` に保存され、有効期限で自動的にパージ可能です。
- これらのパスは設定ファイル（storage セクション）で変更できます。テストや一時利用では `ConfigManager(config_dir=...)` で分離可能です。

## CLI 基本使用

インストール後は `arxiv-cli` が利用できます。テストや一時利用では設定ルートを環境変数で切り替えられます。

```bash
# ヘルプ
arxiv-cli --help

# 検索（API にアクセス）
arxiv-cli search run "machine learning" --page 1 --page-size 5
arxiv-cli search run --author Hinton --category cs.AI --from 2024-01-01 --to 2024-12-31

# ブックマーク
ARXIV_CLI_CONFIG_DIR=/tmp/acli arxiv-cli bookmark add 2301.12345 --tag ai
ARXIV_CLI_CONFIG_DIR=/tmp/acli arxiv-cli bookmark list
ARXIV_CLI_CONFIG_DIR=/tmp/acli arxiv-cli bookmark tag add 2301.12345 ml
ARXIV_CLI_CONFIG_DIR=/tmp/acli arxiv-cli bookmark search --tag ai --all
ARXIV_CLI_CONFIG_DIR=/tmp/acli arxiv-cli bookmark export --out /tmp/acli/export.json

# 設定表示
arxiv-cli config list
```

## 将来の使用方法（予定）

```bash
# 論文検索
arxiv-cli search "machine learning"
arxiv-cli search --author "Hinton" --category "cs.AI"

# ブックマーク管理
arxiv-cli bookmark add 2301.12345
arxiv-cli bookmark list --tag "important"

# ダウンロード
arxiv-cli download pdf 2301.12345
arxiv-cli download run 2301.12345 --format pdf --format abstract --format meta
arxiv-cli download batch --format pdf
```

## 開発方針

このプロジェクトは仕様駆動開発（SDD）とテスト駆動開発（TDD）の手法で開発されています。

1. **仕様ファイル**: requirements.md, design.md, tasks.md による設計・開発
2. **品質管理**: 全機能実装後にテスト実行、品質チェック、tasks.md進捗更新、コミット
3. **マイルストーン**: 12段階の開発マイルストーンによる管理

## 貢献

[貢献ガイドは準備中]

## 参考資料

- [ArXiv API Documentation](https://arxiv.org/help/api)
- [要件定義](requirements.md) - 機能仕様
- [システム設計](design.md) - アーキテクチャと技術仕様
- [実装タスク](tasks.md) - 開発マイルストーンと進捗管理
