# Langfuse学習計画

このドキュメントは、Langfuseを基礎から応用まで体系的に学ぶための詳細な学習計画です。

---

## 学習環境と方針（決定版）

このリポジトリでは、以下の環境と方針で学習を進めます：

### 環境構成
- **Langfuse**: クラウド版 (https://cloud.langfuse.com) を使用
  - 理由: セットアップが5分で完了、無料プランで十分学習可能
  - 必要に応じてローカル（Docker）や会社環境も併用可能
- **Python環境**: venv（Python標準の仮想環境）
  - 理由: シンプルで学習に最適、追加ツール不要
- **LLM API**: Phase 3で決定
  - Phase 1-2はLLM APIなしで学習可能（モックデータ、マニュアルトレース）
  - Phase 3でOpenAI/Anthropicのいずれかを選択

### 学習スタイル
**「まず動かす」アプローチ**を採用：
1. 最小限のコードでまず動作させる
2. 実際に動かしながら理解を深める
3. 段階的に機能を追加していく

### 学習の進め方（3ステップ）

#### ステップ1: 環境準備（5-10分）
- Gitリポジトリ初期化
- Python仮想環境作成（venv）
- クラウド版Langfuseセットアップ

#### ステップ2: 最初のトレース作成（10-15分）
- 超シンプルなコードでLangfuseを試す
- LLM APIは不要（手動でトレースを作成）
- ダッシュボードで結果確認

#### ステップ3: 徐々に拡張（Phase 2以降）
- LLM APIを選択・統合
- 実際のLLM呼び出しをトレース
- 実践的なユースケースを実装

---

## 学習の全体像

```
Phase 1: 基礎理解 (1-2日)
    ↓
Phase 2: コア機能 (3-5日)
    ↓
Phase 3: 実践 (1週間)
    ↓
Phase 4: 応用 (継続的)
```

---

## Phase 1: 基礎理解（1-2日）

### 1.1 Langfuseの基本概念
**目標**: Langfuseとは何か、なぜ必要かを理解する

**学習内容**:
- LLMOpsとは何か
- Observabilityの重要性
- Langfuseの主要コンポーネント
  - **Trace**: 1つのリクエストの全体フロー
  - **Span**: Trace内の個別のステップ
  - **Generation**: LLMへの実際の呼び出し
  - **Score**: 出力の評価

**実践**:
- 公式ドキュメントの読解
- Langfuseのダッシュボードの確認（デモ環境）

**成果物**: `01-basics/concepts.md` - 学習メモ

---

### 1.2 環境セットアップ
**目標**: ローカルまたはクラウドでLangfuseを動かせる状態にする

**学習内容**:
- セルフホスト vs クラウド版の選択
- Docker Composeでのローカルセットアップ
- APIキーの取得と設定
- Python SDKのインストール

**実践**:
```bash
# Docker Composeでローカル起動
docker compose up -d

# またはクラウド版の利用
# https://cloud.langfuse.com でサインアップ
```

**成果物**: `01-basics/setup/` - セットアップ手順とスクリプト

---

### 1.3 最初のトレース作成
**目標**: Langfuse SDKを使って最初のトレースを記録する

**学習内容**:
- Langfuse SDKの基本的な使い方（OpenTelemetryベース）
- 環境変数の設定
- `start_as_current_span()` でスパン作成
- ダッシュボードでの確認方法

**実践**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# トレースのルートスパンを作成
with langfuse.start_as_current_span(name="my-first-trace") as span:
    # ここで処理を行う
    print("Hello, Langfuse!")

# データを送信
langfuse.flush()
```

**成果物**: `01-basics/first-trace/` - 最初のトレースコード

---

## Phase 2: コア機能（3-5日）

### 2.1 詳細なトレーシング
**目標**: 複雑なフローをトレースできるようになる

**学習内容**:
- ネストしたSpanの作成
- メタデータの追加
- input/outputの記録
- スパンの更新

**実践**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# RAGパイプラインのトレース例
with langfuse.start_as_current_span(
    name="rag-pipeline",
    input="ユーザーの質問"
) as root:

    # 検索処理
    with langfuse.start_as_current_span(name="retrieval") as retrieval:
        # ベクトル検索
        pass

    # LLM生成処理
    with langfuse.start_as_current_generation(
        name="generation",
        model="gpt-4"
    ) as generation:
        # LLM呼び出し
        pass

langfuse.flush()
```

**成果物**: `02-tracing/` - 各種トレースパターンの実装例

---

### 2.2 プロンプト管理
**目標**: プロンプトのバージョン管理とA/Bテストができる

**学習内容**:
- プロンプトテンプレートの作成
- バージョン管理
- プロンプトの取得と使用
- A/Bテストの実装

**実践**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# プロンプトの取得
prompt = langfuse.get_prompt("my-prompt")

# 変数を埋め込んで使用
if prompt.type == "text":
    formatted = prompt.compile(variable1="value")
elif prompt.type == "chat":
    messages = prompt.compile(variable1="value")

# Generationで使用
with langfuse.start_as_current_generation(
    name="prompt-based-generation",
    model="gpt-4",
    input=formatted
) as gen:
    # LLM呼び出し
    pass
```

**成果物**: `03-prompts/` - プロンプト管理の実践例

---

### 2.3 評価とスコアリング
**目標**: LLM出力を定量的・定性的に評価できる

**学習内容**:
- スコアの種類（数値、カテゴリ、ブール）
- 自動評価の実装
- 人間による評価（アノテーション）
- 評価メトリクスの設計

**実践**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

with langfuse.start_as_current_span(name="evaluated-task") as span:
    # 処理を実行
    result = "LLMの出力"

    # 現在のスパンにスコアを追加
    langfuse.score_current_span(
        name="relevance",
        value=0.95,
        comment="高い関連性"
    )

    # または、トレース全体にスコアを追加
    langfuse.score_current_trace(
        name="overall-quality",
        value=0.9
    )

langfuse.flush()
```

**成果物**: `04-evaluation/` - 評価システムの実装例

---

### 2.4 データセットとテスト
**目標**: テストケースを管理し、継続的にLLMを評価できる

**学習内容**:
- データセットの作成
- テストケースの追加
- バッチ評価の実行
- 回帰テストの実装

**成果物**: `04-evaluation/datasets/` - データセット管理の実装例

---

## Phase 3: 実践（1週間）

### 3.1 OpenAI統合
**目標**: OpenAI APIとLangfuseを統合する

**学習内容**:
- OpenAI SDKの自動インスツルメンテーション
- ストリーミング対応
- コストトラッキング
- エラーハンドリング

**実践**:
```python
from langfuse.openai import openai

# Langfuse対応のOpenAIクライアント
client = openai.OpenAI()

# 自動的にトレーシングされる
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "Hello"}]
)

# または、手動でスパンを作成
from langfuse import Langfuse
langfuse = Langfuse()

with langfuse.start_as_current_span(name="openai-call"):
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "user", "content": "Hello"}]
    )
```

**成果物**: `05-integrations/openai/` - OpenAI統合例

---

### 3.2 Anthropic Claude統合
**目標**: Claude APIとLangfuseを統合する

**実践**:
```python
from langfuse.anthropic import anthropic

# Langfuse対応のAnthropicクライアント
client = anthropic.Anthropic()

# 自動的にトレーシングされる
response = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello"}]
)
```

**成果物**: `05-integrations/anthropic/` - Claude統合例

---

### 3.3 LangChain統合
**目標**: LangChainアプリケーションをトレースする

**学習内容**:
- LangChainコールバックの設定
- 複雑なチェーンのトレーシング
- エージェントのトレーシング

**実践**:
```python
from langfuse.callback import CallbackHandler

handler = CallbackHandler()
chain.invoke(input, config={"callbacks": [handler]})
```

**成果物**: `05-integrations/langchain/` - LangChain統合例

---

### 3.4 LlamaIndex統合
**目標**: LlamaIndexアプリケーションをトレースする

**成果物**: `05-integrations/llamaindex/` - LlamaIndex統合例

---

### 3.5 実践的なユースケース実装
**目標**: 実務で使えるアプリケーションを作成する

**実践例**:
1. **RAGシステム** - 検索拡張生成のフルトレーシング
2. **チャットボット** - セッション管理とユーザートラッキング
3. **バッチ処理** - 大量のLLM呼び出しの監視
4. **マルチエージェント** - 複数のAIエージェントの協調

**成果物**: `06-real-world/` - 実践的なアプリケーション例

---

## Phase 4: 応用（継続的）

### 4.1 チーム運用
**学習内容**:
- プロジェクトとチームの管理
- 権限管理
- アラート設定
- ダッシュボードのカスタマイズ

**成果物**: `notes/team-operations.md` - 運用ガイド

---

### 4.2 コスト最適化
**学習内容**:
- コスト分析
- モデル選択の最適化
- キャッシング戦略
- プロンプト最適化

**成果物**: `notes/cost-optimization.md` - コスト削減戦略

---

### 4.3 パフォーマンスチューニング
**学習内容**:
- レイテンシ分析
- ボトルネック特定
- 並列処理の最適化
- キャッシュ戦略

**成果物**: `notes/performance-tuning.md` - パフォーマンス改善ガイド

---

### 4.4 高度なトピック
**学習内容**:
- カスタムメトリクスの実装
- Webhook統合
- データエクスポート
- プライバシーとセキュリティ

**成果物**: `notes/advanced-topics.md` - 高度な実装ガイド

---

## 学習の進め方のヒント

### 1. 反復学習
- 各フェーズで実際にコードを書く
- エラーに遭遇したら、その解決方法を `notes/troubleshooting.md` に記録

### 2. 実務との接続
- 会社で使う予定のユースケースを意識する
- 実際のプロジェクトで小さく試してみる

### 3. コミュニティ活用
- Langfuse Discordコミュニティに参加
- GitHubのIssueやDiscussionを確認

### 4. 定期的な復習
- 週に一度、学んだことを振り返る
- `notes/weekly-review.md` に気づきを記録

---

## 次のステップ

1. **Phase 1から始める**: `01-basics/` ディレクトリの作成
2. **環境セットアップ**: Docker ComposeまたはクラウドでLangfuseを起動
3. **最初のコード**: シンプルなトレース作成から開始

準備ができたら、最初の学習タスクを始めましょう。
