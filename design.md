# システム設計

## 目的
要件定義(requirements.md)に基づく、システム設計を明確にし、実装タスク(tasks.md)と連携させる。

## 仕様ファイル
- requirements.md: 要件定義
- design.md: システム設計
- tasks.md: 実装タスク

## 開発ポリシー
- 実装開始は、仕様駆動開発(Spec Driven Development: SDD)形式で進める。仕様変更時は、仕様ファイルを連動して修正する。
- 実装の進め方は、先にテストを書いてから実装を行うテスト駆動開発（Test-Driven Development：TDD）形式で進める。
- 実装は可読性を重視し、日本語でのドキュメンテーションコメントを記載する。
- 1つの機能を実装完了するたびに、テスト、コード品質チェックが全てパスすることを確認し、実装計画(tasks.md)を更新し、コミットを行う。
- 開発マイルストーンを設定し、仕様ファイルを更新する。必要に応じユーザーフィードバックを受け仕様の改善を行う。

## システム概要
ArXiv論文検索・管理CLIアプリケーション「arxiv-cli」の設計。
研究者が効率的に論文を検索・管理できるコマンドラインツールを提供する。

## スコープ
- ArXiv APIを活用した論文検索・取得機能
- ローカルでの論文情報管理（ブックマーク、タグ付け）
- CLIインターフェースによる直感的な操作
- 設定ファイルによるカスタマイズ

## 全体アーキテクチャ

### アーキテクチャパターン
- **レイヤードアーキテクチャ**を採用
- **Command Pattern**によるCLIコマンド実装
- **Repository Pattern**によるデータアクセス抽象化

### システム構成図
```
[CLI Layer]
    ↓
[Application Layer]
    ↓
[Domain Layer]
    ↓
[Infrastructure Layer]
    ↓
[External APIs / Local Storage]
```

### コンポーネント設計
1. **CLI Layer**: コマンド解析、ユーザー入力処理
2. **Application Layer**: ビジネスロジック、ユースケース実装
3. **Domain Layer**: ドメインモデル、ビジネスルール
4. **Infrastructure Layer**: ArXiv API呼び出し、ローカルストレージ

## ディレクトリ/ファイル構成
```
arxiv-cli/
├── src/
│   ├── cli/
│   │   ├── __init__.py
│   │   ├── main.py              # メインエントリーポイント
│   │   ├── commands/
│   │   │   ├── __init__.py
│   │   │   ├── search.py        # 検索コマンド
│   │   │   ├── bookmark.py      # ブックマーク管理
│   │   │   ├── download.py      # ダウンロードコマンド
│   │   │   └── config.py        # 設定コマンド
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── formatter.py     # 出力フォーマット
│   │       └── validator.py     # 入力検証
│   ├── application/
│   │   ├── __init__.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── search_service.py
│   │   │   ├── bookmark_service.py
│   │   │   └── download_service.py
│   │   └── usecases/
│   │       ├── __init__.py
│   │       ├── search_papers.py
│   │       ├── manage_bookmarks.py
│   │       └── download_paper.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── paper.py         # 論文モデル
│   │   │   ├── author.py        # 著者モデル
│   │   │   └── bookmark.py      # ブックマークモデル
│   │   └── repositories/
│   │       ├── __init__.py
│   │       ├── paper_repository.py
│   │       └── bookmark_repository.py
│   └── infrastructure/
│       ├── __init__.py
│       ├── apis/
│       │   ├── __init__.py
│       │   └── arxiv_api.py     # ArXiv API クライアント
│       ├── storage/
│       │   ├── __init__.py
│       │   ├── json_storage.py  # JSONファイル保存
│       │   └── config_storage.py
│       └── logging/
│           ├── __init__.py
│           └── logger.py
├── tests/
│   ├── unit/
│   ├── integration/
│   └── e2e/
├── docs/
├── config/
│   └── default_config.json
├── main.py                      # CLIエントリーポイント
├── pyproject.toml
└── README.md
```

## UI仕様

### コマンド体系
```bash
# 基本検索
arxiv-cli search "machine learning"
arxiv-cli search --author "Hinton"
arxiv-cli search --category "cs.AI"
arxiv-cli search --from "2024-01-01" --to "2024-12-31"

# ブックマーク管理
arxiv-cli bookmark add <paper_id>
arxiv-cli bookmark list
arxiv-cli bookmark remove <paper_id>
arxiv-cli bookmark tag <paper_id> <tag>

# ダウンロード
arxiv-cli download pdf <paper_id>                                     # PDF のみ
arxiv-cli download run <paper_id>                                     # 既定は pdf,meta,latex の全形式
arxiv-cli download run <paper_id> --format pdf --format meta          # 明示指定
arxiv-cli download batch                                              # ブックマーク一括（既定は全形式）

# 設定
arxiv-cli config set download_dir "/path/to/papers"
arxiv-cli config list
```

### 出力フォーマット
- **一覧表示（表）**: ID, Title, Authors, Date, Cats, Tags（列選択可）
- **詳細表示（ブロック）**: Title/Authors/Summary/URLs を項目別に整形
- **端末幅対応**: 折返し/省略の切替（`--no-truncate` で全表示）
- **モード**: `--plain`（色・罫線なし）, `--json` / `--ndjson`（機械可読）
- **プログレス表示**: ダウンロード進捗
- **エラー表示**: 分かりやすいメッセージ（次のアクションを併記）

### 出力オプション
- 共通: `--plain`, `--json`, `--ndjson`
- search: `--columns id,title,authors,date,cats`, `--details`, `--no-truncate`
- bookmark list: `--columns id,tags,status`, `--no-truncate`

## データ設計

### ドメインモデル
```python
@dataclass
class Paper:
    id: str                    # ArXiv ID (例: 2301.12345)
    title: str                 # 論文タイトル
    authors: List[Author]      # 著者リスト
    summary: str               # 概要
    published_date: datetime   # 公開日
    updated_date: datetime     # 更新日
    categories: List[str]      # カテゴリリスト
    pdf_url: str              # PDF URL
    abs_url: str              # Abstract URL（表示用リンク。テキスト保存は非対応）
    source_url: Optional[str]  # LaTeXソースURL
    doi: Optional[str]         # DOI
    journal_ref: Optional[str] # 雑誌参照
    msc_class: Optional[str]   # MSCクラス
    acm_class: Optional[str]   # ACMクラス
    report_no: Optional[str]   # レポート番号
    comments: Optional[str]    # コメント

@dataclass
class Bookmark:
    paper_id: str             # 論文ID
    saved_date: datetime      # 保存日
    tags: List[str]           # タグリスト
    notes: str                # メモ
```

### ローカルストレージ
- **bookmarks.json**: ブックマーク情報
- **config.json**: アプリケーション設定
- **cache/**: API応答キャッシュ
- **downloads/**: マルチフォーマットファイル
  - **pdf/**: PDFファイル
  - **latex/**: LaTeXソース（.tar.gz）
  - **meta/**: メタデータ JSONファイル
  - 備考: meta.summary は abstract と重複するため、abstract テキスト保存は仕様から削除
  - **download_history.json**: ダウンロード履歴（ID/形式/パス/時刻）

## 外部サービス設計

### ArXiv API統合
- **エンドポイント**: `http://export.arxiv.org/api/query`
- **レート制限**: 3秒間に1リクエスト
- **リトライ戦略**: 指数バックオフ
- **キャッシュ**: 24時間有効

### API呼び出し例
```python
class ArXivClient:
    def search_papers(self, query: str, max_results: int = 10) -> List[Paper]:
        """論文検索API呼び出し"""

    def get_paper_details(self, paper_id: str) -> Paper:
        """論文詳細取得API呼び出し"""

    def download_pdf(self, paper_id: str) -> bytes:
        """PDF ダウンロード"""

    def download_source(self, paper_id: str) -> bytes | tuple[Iterator[bytes], int]:
        """LaTeX ソースダウンロード"""

    # 備考: Abstract テキスト取得は行わない（meta の summary と重複）
    # 備考: ダウンロードはPDF/LaTeXともにレート制限・リトライ・指数バックオフ対応

    def get_metadata(self, paper_id: str) -> dict:
        """メタデータ取得"""
```

## 例外処理
- **ネットワークエラー**: 接続タイムアウト、DNS解決失敗
- **APIエラー**: レート制限、無効なクエリ
- **ファイルシステムエラー**: 権限不足、ディスク容量不足
- **データ検証エラー**: 無効な論文ID、設定値

## システム設定パラメータ
```json
{
  "api": {
    "base_url": "http://export.arxiv.org/api/query",
    "timeout": 30,
    "rate_limit_delay": 3
  },
  "storage": {
    "bookmark_file": "~/.arxiv-cli/bookmarks.json",
    "config_file": "~/.arxiv-cli/config.json",
    "download_dir": "~/Downloads/arxiv"
  },
  "display": {
    "max_results": 10,
    "date_format": "%Y-%m-%d",
    "truncate_summary": 200
  }
}
```

## ログ・監査
- **アプリケーションログ**: `~/.arxiv-cli/logs/app.log`
- **APIアクセスログ**: リクエスト/レスポンス詳細
- **エラーログ**: スタックトレース、エラー詳細
- **ログローテーション**: 日次、最大10ファイル保持

## 非機能要件への対応

### パフォーマンス
- **レスポンスキャッシュ**: 同一クエリの高速化
- **並行処理制限**: API rate limit 遵守
- **メモリ効率**: 大量検索結果のストリーミング処理

### 可用性
- **オフラインモード**: ブックマーク一覧表示
- **グレースフルデグラデーション**: API障害時の対応
- **リトライメカニズム**: 一時的な障害からの自動復旧

### 拡張性
- **プラグインアーキテクチャ**: 新機能追加の容易さ
- **設定駆動**: カスタマイズ可能性
- **モジュール設計**: 疎結合による保守性向上

## テスト設計

### テスト戦略
- **単体テスト**: 各クラス・関数の動作確認
- **統合テスト**: API連携、ファイルI/O
- **E2Eテスト**: CLIコマンド実行テスト

### テストカバレッジ目標
- **単体テスト**: 90%以上
- **統合テスト**: 主要フロー100%
- **E2Eテスト**: 全コマンド実行確認

## 受入基準
1. 全機能要件の実装完了
2. 全テストケースの成功
3. コードカバレッジ80%以上達成
4. 日本語ドキュメント完備
5. パフォーマンス要件（3秒以内応答）達成

## セキュリティ・コンプライアンス
- **API認証**: 不要（ArXivは公開API）
- **データプライバシー**: ローカル保存のみ
- **ファイル権限**: 適切なパーミッション設定
- **入力検証**: SQLインジェクション等の対策

## 変更履歴
- 2025-09-15: 初版作成 - ArXiv論文検索CLIアプリのシステム設計
