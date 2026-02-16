# Langfuse API 移行ガイド

このドキュメントは、Langfuseの旧APIから新API（OpenTelemetryベース）への移行ガイドです。

## 概要

Langfuseは、**OpenTelemetry（OTel）標準**に準拠した新しいAPIに移行しました。
これにより、業界標準のObservabilityツールとの互換性が向上し、より柔軟なトレーシングが可能になりました。

---

## 主な変更点

### 1. トレースの作成

#### 旧API（非推奨）
```python
from langfuse import Langfuse

langfuse = Langfuse()
trace = langfuse.trace(name="my-trace")
```

#### 新API（推奨）
```python
from langfuse import Langfuse

langfuse = Langfuse()

with langfuse.start_as_current_span(name="my-trace") as span:
    # トレース内の処理
    pass

# データを送信
langfuse.flush()
```

**重要な変更**:
- ❌ `trace()` メソッドは廃止
- ✅ `start_as_current_span()` を使用
- ✅ コンテキストマネージャー（`with`文）を使う
- ✅ `flush()` でデータを確実に送信

---

### 2. ネストしたスパンの作成

#### 旧API（非推奨）
```python
trace = langfuse.trace(name="parent")
span1 = trace.span(name="child-1")
span2 = trace.span(name="child-2")
```

#### 新API（推奨）
```python
with langfuse.start_as_current_span(name="parent") as parent:
    with langfuse.start_as_current_span(name="child-1") as child1:
        # 子スパン1の処理
        pass

    with langfuse.start_as_current_span(name="child-2") as child2:
        # 子スパン2の処理
        pass
```

**重要な変更**:
- ネストは自動的にコンテキストから判断される
- 明示的な親子関係の指定は不要

---

### 3. LLM生成（Generation）の作成

#### 旧API（非推奨）
```python
trace = langfuse.trace(name="llm-call")
generation = trace.generation(
    name="gpt-4-call",
    model="gpt-4",
    input="Hello"
)
```

#### 新API（推奨）
```python
with langfuse.start_as_current_generation(
    name="gpt-4-call",
    model="gpt-4",
    input="Hello"
) as generation:
    # LLM呼び出し
    response = "Hi there!"

    # 出力を記録
    langfuse.update_current_generation(output=response)
```

**重要な変更**:
- ✅ `start_as_current_generation()` を使用
- ✅ `update_current_generation()` で出力を更新

---

### 4. スコアリング

#### 旧API（非推奨）
```python
langfuse.score(
    trace_id="trace-id",
    name="quality",
    value=0.95
)
```

#### 新API（推奨）
```python
# 現在のスパンにスコアを追加
langfuse.score_current_span(
    name="quality",
    value=0.95,
    comment="高品質"
)

# または、現在のトレース全体にスコアを追加
langfuse.score_current_trace(
    name="overall-quality",
    value=0.9
)
```

**重要な変更**:
- ✅ `score_current_span()` で現在のスパンにスコア
- ✅ `score_current_trace()` でトレース全体にスコア
- トレースIDの明示的な指定は不要（コンテキストから自動取得）

---

### 5. メタデータとInput/Output

#### 旧API（非推奨）
```python
trace = langfuse.trace(
    name="task",
    metadata={"user": "alice"}
)
```

#### 新API（推奨）
```python
with langfuse.start_as_current_span(
    name="task",
    input="ユーザー入力",
    output="処理結果",
    metadata={"user": "alice"}
) as span:
    # 処理
    pass

# または、後から更新
with langfuse.start_as_current_span(name="task") as span:
    result = "処理結果"

    langfuse.update_current_span(
        output=result,
        metadata={"status": "success"}
    )
```

**重要な変更**:
- ✅ `input` と `output` を明示的に指定できる
- ✅ `update_current_span()` で後から更新可能

---

## トレースIDとURLの取得

#### 旧API（非推奨）
```python
trace = langfuse.trace(name="my-trace")
trace_id = trace.id
```

#### 新API（推奨）
```python
with langfuse.start_as_current_span(name="my-trace") as span:
    # 現在のトレースIDを取得
    trace_id = langfuse.get_current_trace_id()

    # トレースのURLを取得
    trace_url = langfuse.get_trace_url(trace_id=trace_id)
    print(f"View trace: {trace_url}")
```

**重要な変更**:
- ✅ `get_current_trace_id()` でトレースIDを取得
- ✅ `get_trace_url()` でダッシュボードURLを取得

---

## データの送信

#### 旧API
```python
# 自動的にバッチ送信される
```

#### 新API
```python
# 同じく自動的にバッチ送信されるが、
# 確実に送信したい場合は明示的にflushを呼ぶ
langfuse.flush()

# アプリケーション終了時
langfuse.shutdown()
```

**重要な変更**:
- ✅ `flush()` でバッチを即座に送信
- ✅ `shutdown()` で全データを送信してクリーンアップ

---

## OpenTelemetry統合

新しいAPIは完全にOpenTelemetry準拠です。

### メリット

1. **業界標準**: OpenTelemetryは業界標準のObservability API
2. **相互運用性**: 他のOTel対応ツールと連携可能
3. **自動インスツルメンテーション**: 多くのライブラリが自動的にトレースされる

### 自動インスツルメンテーション対応

以下のライブラリは自動的にトレースされます：

- **OpenAI**: `from langfuse.openai import openai`
- **Anthropic**: `from langfuse.anthropic import anthropic`
- **LangChain**: `from langfuse.callback import CallbackHandler`
- **LlamaIndex**: `from langfuse.llama_index import LlamaIndexInstrumentor`

---

## 完全な移行例

### 旧API
```python
from langfuse import Langfuse

langfuse = Langfuse()

# トレース作成
trace = langfuse.trace(name="rag-pipeline")

# スパン作成
span1 = trace.span(name="retrieval")
# ... 処理 ...
span1.end()

# 生成
generation = trace.generation(
    name="llm-call",
    model="gpt-4",
    input="質問"
)
# ... LLM呼び出し ...
generation.end(output="回答")

# スコア追加
langfuse.score(
    trace_id=trace.id,
    name="quality",
    value=0.9
)
```

### 新API
```python
from langfuse import Langfuse

langfuse = Langfuse()

# トレース作成
with langfuse.start_as_current_span(
    name="rag-pipeline",
    input="ユーザー質問"
) as root:

    # 検索スパン
    with langfuse.start_as_current_span(name="retrieval") as retrieval:
        # 検索処理
        docs = ["doc1", "doc2"]
        langfuse.update_current_span(output=docs)

    # LLM生成
    with langfuse.start_as_current_generation(
        name="llm-call",
        model="gpt-4",
        input="質問"
    ) as generation:
        # LLM呼び出し
        response = "回答"
        langfuse.update_current_generation(output=response)

    # スコア追加
    langfuse.score_current_trace(
        name="quality",
        value=0.9
    )

# データ送信
langfuse.flush()
```

---

## よくあるエラーと解決方法

### エラー: AttributeError: 'Langfuse' object has no attribute 'trace'

**原因**: 旧APIのコードを新バージョンで実行している

**解決**:
```python
# ❌ 旧API
trace = langfuse.trace(name="my-trace")

# ✅ 新API
with langfuse.start_as_current_span(name="my-trace") as span:
    pass
```

### エラー: トレースがダッシュボードに表示されない

**原因**: `flush()` を呼んでいない、またはスパンが正しく終了していない

**解決**:
```python
# withブロックを正しく使う
with langfuse.start_as_current_span(name="task") as span:
    # 処理
    pass

# データを送信
langfuse.flush()
```

---

## 参考リンク

- [Langfuse公式ドキュメント](https://langfuse.com/docs)
- [OpenTelemetry公式サイト](https://opentelemetry.io/)
- [Langfuse Python SDK](https://github.com/langfuse/langfuse-python)

---

## まとめ

| 操作 | 旧API | 新API |
|------|-------|-------|
| トレース作成 | `trace()` | `start_as_current_span()` |
| スパン作成 | `trace.span()` | `start_as_current_span()` |
| 生成作成 | `trace.generation()` | `start_as_current_generation()` |
| スコア追加 | `score(trace_id=...)` | `score_current_span()` / `score_current_trace()` |
| データ送信 | 自動 | `flush()` / `shutdown()` |
| トレースID取得 | `trace.id` | `get_current_trace_id()` |

新しいAPIは**OpenTelemetry標準に準拠**し、より強力で柔軟なトレーシングを実現します。
