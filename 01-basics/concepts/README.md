# Langfuseの基本概念

このディレクトリでは、Langfuseの基本概念を学びます。

## 学習する内容

1. **LLMOpsとは何か**
2. **Observability（可観測性）の重要性**
3. **Langfuseの主要コンポーネント**

---

## 1. LLMOpsとは？

**LLMOps（Large Language Model Operations）**とは、LLMアプリケーションの開発・デプロイ・運用を効率化するための実践手法です。

### 従来のMLOpsとの違い

| 項目 | MLOps | LLMOps |
|------|-------|---------|
| モデル | 自前で学習 | API経由で利用 |
| コスト | 学習コスト主体 | 推論コスト主体 |
| 評価 | 精度・再現率 | 品質・コスト・レイテンシ |
| 課題 | モデルのドリフト | プロンプトの管理・コスト最適化 |

### LLMOpsで重要なこと

1. **トレーシング**: どんなリクエストがあり、どう処理されたか
2. **コスト管理**: APIコールごとにいくらかかったか
3. **品質評価**: 出力は期待通りか
4. **プロンプト管理**: プロンプトのバージョン管理

---

## 2. Observability（可観測性）

### なぜObservabilityが必要か？

LLMアプリケーションは**ブラックボックス**です：
- 何が起きているか見えない
- なぜそう答えたか分からない
- どこでコストがかかっているか不明
- 品質が悪化しても気づけない

### Observabilityで解決できること

- **可視化**: リクエストの流れを追跡
- **デバッグ**: エラーの原因特定
- **最適化**: ボトルネックの発見
- **モニタリング**: 品質・コストの継続的な監視

---

## 3. Langfuseの主要コンポーネント

Langfuseは、**OpenTelemetry標準**をベースに、以下の4つの主要コンポーネントで構成されています。

### 重要な用語の整理

- **Trace（トレース）**: 1つのリクエスト全体の流れ
- **Span（スパン）**: Trace内の個別の処理ステップ
- **Generation（生成）**: LLMへの呼び出し（Spanの特殊な形）
- **Score（スコア）**: 出力の評価

### 3.1 Trace（トレース）

**1つのリクエストの全体フロー**を表します。

例：ユーザーが「東京の天気は？」と質問した場合
```
Trace: ユーザーからの質問処理
├── Span: ユーザー入力を受け取る
├── Span: 天気APIを呼ぶ
├── Generation: LLMで回答を生成
└── Span: ユーザーに返す
```

**Langfuseでの作成方法**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# Traceのルートスパンを作成
with langfuse.start_as_current_span(name="question-processing") as span:
    # この中で処理を行う
    pass
```

### 3.2 Span（スパン）

**Trace内の個別のステップ**を表します。OpenTelemetryの基本単位です。

例：上記のTraceの中の各ステップ
```
Span 1: ユーザー入力を受け取る
Span 2: 天気APIを呼ぶ
Span 3: LLMで回答を生成
Span 4: ユーザーに返す
```

**Spanはネスト（入れ子）にできます**：
```python
# 親スパン
with langfuse.start_as_current_span(name="rag-processing") as parent:
    # 子スパン1
    with langfuse.start_as_current_span(name="vector-search") as child1:
        pass

    # 子スパン2
    with langfuse.start_as_current_span(name="document-retrieval") as child2:
        pass

    # 子スパン3（Generation）
    with langfuse.start_as_current_generation(name="llm-generation") as gen:
        pass
```

### 3.3 Generation（生成）

**LLMへの実際の呼び出し**を表します。Spanの特殊な形で、LLM固有の情報を記録します。

記録される情報：
- プロンプト（入力）
- モデル名（例: gpt-4, claude-3-sonnet）
- 生成結果（出力）
- トークン数
- コスト
- レイテンシ（応答時間）

**作成方法**:
```python
with langfuse.start_as_current_generation(
    name="answer-generation",
    model="gpt-4",
    input="東京の天気は？"
) as generation:
    # LLM呼び出し
    response = "東京は晴れです"

    # 出力を記録（オプション）
    langfuse.update_current_generation(output=response)
```

### 3.4 Score（スコア）

**出力の評価**を表します。

評価の種類：
- **数値**: 0〜1の関連性スコア
- **カテゴリ**: "良い", "普通", "悪い"
- **ブール**: true/false

評価方法：
- 人間による評価（アノテーション）
- 自動評価（別のLLMで評価、ルールベース評価）

**スコアの追加方法**:
```python
# 現在のスパンにスコアを追加
langfuse.score_current_span(
    name="relevance",
    value=0.95,
    comment="高い関連性"
)

# または、現在のトレース全体にスコアを追加
langfuse.score_current_trace(
    name="overall-quality",
    value=0.9
)
```

---

## 4. これらの関係

```
Project（プロジェクト）
 └── Trace（トレース）
      ├── Span（スパン）
      │    └── Span（入れ子のスパン）
      ├── Generation（LLM呼び出し）
      │    ├── 入力プロンプト
      │    ├── 出力テキスト
      │    └── メタデータ（トークン数、コストなど）
      └── Score（評価）
           ├── 名前（例: "relevance"）
           └── 値（例: 0.95）
```

---

## 5. 実際の例で理解する

### シナリオ: 簡単なチャットボット

ユーザー: 「Pythonの良いところを教えて」

**完全なコード例**:
```python
from langfuse import Langfuse

langfuse = Langfuse()

# Traceのルートスパンを作成
with langfuse.start_as_current_span(
    name="chatbot-query",
    input="Pythonの良いところを教えて"
) as trace_span:

    # ユーザー入力処理
    with langfuse.start_as_current_span(name="process-input") as input_span:
        processed_query = "Pythonの良いところを教えて"

    # LLM生成
    with langfuse.start_as_current_generation(
        name="llm-generation",
        model="gpt-4",
        input=processed_query
    ) as generation:
        # LLM呼び出し（擬似コード）
        response = "Pythonは読みやすく、豊富なライブラリがあり..."

        # 出力を記録
        langfuse.update_current_generation(
            output=response,
            usage={
                "input_tokens": 10,
                "output_tokens": 140,
                "total_tokens": 150
            }
        )

    # 回答の品質評価
    langfuse.score_current_trace(
        name="helpfulness",
        value=0.9,
        comment="具体的で分かりやすい"
    )

# データを送信
langfuse.flush()
```

**データ構造**:
- **Trace**: "chatbot-query"
  - **Span 1**: "process-input" (ユーザー入力処理)
  - **Generation**: "llm-generation"
    - プロンプト: "Pythonの良いところを教えて"
    - モデル: gpt-4
    - 出力: "Pythonは読みやすく、豊富なライブラリがあり..."
    - トークン: 150
    - コスト: 自動計算
    - レイテンシ: 自動計測
  - **Score**: "helpfulness" = 0.9

---

## まとめ

| コンポーネント | 役割 | Langfuseでの作成方法 | 例 |
|--------------|------|---------------------|-----|
| Trace | リクエスト全体 | `start_as_current_span()` | "ユーザーの質問処理" |
| Span | 処理のステップ | `start_as_current_span()` | "ベクトル検索", "文書取得" |
| Generation | LLM呼び出し | `start_as_current_generation()` | GPT-4への質問と回答 |
| Score | 評価 | `score_current_span()` / `score_current_trace()` | 関連性スコア 0.95 |

### 重要なポイント

1. **すべてOpenTelemetry標準に準拠**
   - Langfuseは業界標準のOpenTelemetryをベースにしています
   - 他のObservabilityツールとも連携可能

2. **コンテキストマネージャーを使う**
   - `with`文を使ってスパンを作成
   - 自動的に開始・終了時刻が記録される

3. **データ送信は`flush()`**
   - スパンは非同期でバッチ送信される
   - 確実に送信したい場合は`flush()`を呼ぶ

4. **トレースIDの取得**
   - `langfuse.get_current_trace_id()` でトレースIDを取得
   - `langfuse.get_trace_url()` でダッシュボードURLを取得

---

## 次のステップ

概念を理解したら、実際に環境をセットアップして動かしてみましょう。

次: `../setup/SETUP.md` で環境構築を始める
