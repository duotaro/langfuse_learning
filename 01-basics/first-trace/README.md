# 最初のトレース作成

このディレクトリでは、Langfuseを使った実践的なトレース作成を学びます。

**前提条件**:
- `../setup/SETUP.md` の環境セットアップが完了していること
- `.env` ファイルにAPIキーが設定されていること

---

## クイックスタート

すべてのスクリプトを順番に実行する場合：

```bash
# 1. 仮想環境を有効化
source venv/bin/activate

# 2. すべてのスクリプトを順番に実行
python 01-basics/first-trace/simple_trace.py
python 01-basics/first-trace/nested_spans.py
python 01-basics/first-trace/with_metadata.py
python 01-basics/first-trace/realistic_example.py
```

各スクリプト実行後、出力されたURLをブラウザで開いてダッシュボードでトレースを確認してください。

---

## 学習の流れ

このディレクトリには、段階的に学べる4つの例が含まれています：

### 1. simple_trace.py - 最もシンプルなトレース
**学ぶこと**:
- 基本的な`start_as_current_span()`の使い方
- トレースIDの取得
- `flush()`でデータ送信

**実行**:
```bash
python 01-basics/first-trace/simple_trace.py
```

---

### 2. nested_spans.py - ネストしたスパン
**学ぶこと**:
- スパンのネスト（入れ子構造）
- 親子関係の自動管理
- 複数のステップを持つ処理のトレース

**実行**:
```bash
python 01-basics/first-trace/nested_spans.py
```

---

### 3. with_metadata.py - メタデータとInput/Output
**学ぶこと**:
- `input`と`output`の記録
- `metadata`の活用
- スパンの更新（`update_current_span()`）
- レベル（ERROR, WARNING, DEFAULT）の設定

**実行**:
```bash
python 01-basics/first-trace/with_metadata.py
```

---

### 4. realistic_example.py - 実践的な例（RAG風）
**学ぶこと**:
- 実際のアプリケーションに近い構造
- 検索→生成のフロー
- Generationの使い方
- スコアリングの基本

**実行**:
```bash
python 01-basics/first-trace/realistic_example.py
```

---

## 実行方法

### 1. 仮想環境を有効化
```bash
source venv/bin/activate
```

### 2. スクリプトを実行
```bash
# 例: simple_trace.py を実行
python 01-basics/first-trace/simple_trace.py
```

### 3. ダッシュボードで確認
各スクリプト実行後、出力されるURLをブラウザで開いてトレースを確認します。

---

## 学習のポイント

### トレースの基本パターン

```python
from langfuse import Langfuse

langfuse = Langfuse()

# パターン1: シンプルなスパン
with langfuse.start_as_current_span(name="task") as span:
    # 処理
    pass

# パターン2: ネストしたスパン
with langfuse.start_as_current_span(name="parent") as parent:
    with langfuse.start_as_current_span(name="child") as child:
        # 子の処理
        pass

# パターン3: Input/Outputを記録
with langfuse.start_as_current_span(
    name="task",
    input="入力データ",
    metadata={"user": "alice"}
) as span:
    result = "処理結果"
    langfuse.update_current_span(output=result)

# データを送信
langfuse.flush()
```

### Generation（LLM呼び出し）のパターン

```python
with langfuse.start_as_current_generation(
    name="llm-call",
    model="gpt-4",
    input="プロンプト"
) as generation:
    # LLM呼び出し（擬似コード）
    response = "LLMの応答"

    # 出力を記録
    langfuse.update_current_generation(
        output=response,
        usage={
            "input_tokens": 10,
            "output_tokens": 50,
            "total_tokens": 60
        }
    )
```

### スコアリングのパターン

```python
with langfuse.start_as_current_span(name="task") as span:
    # 処理
    result = "結果"

    # このスパンにスコアを追加
    langfuse.score_current_span(
        name="quality",
        value=0.95,
        comment="高品質"
    )

    # または、トレース全体にスコア
    langfuse.score_current_trace(
        name="overall",
        value=0.9
    )
```

---

## ダッシュボードで確認すること

各トレースをダッシュボードで確認する際、以下をチェックしましょう：

1. **トレース構造**: 親子関係が正しく表示されているか
2. **Input/Output**: 記録したデータが表示されているか
3. **メタデータ**: 追加情報が表示されているか
4. **タイミング**: 各スパンの実行時間が計測されているか
5. **スコア**: 評価が記録されているか

---

## トラブルシューティング

### トレースが表示されない
```python
# 必ず flush() を呼ぶ
langfuse.flush()
```

### 環境変数が読み込まれない
```bash
# .envファイルの場所を確認
ls -la .env

# 仮想環境が有効化されているか確認
which python
```

### エラー: AttributeError
- 旧APIのコードを使っていないか確認
- `API_MIGRATION.md` を参照

---

## 次のステップ

すべての例を実行し、ダッシュボードで確認できたら、Phase 2に進みましょう。

次: Phase 2では、より高度なトレーシング（RAGシステム、複雑なフロー）を学びます。

---

## 学習チェックリスト

- [x] `simple_trace.py` を実行し、ダッシュボードで確認した
- [x] `nested_spans.py` を実行し、親子関係を理解した
- [x] `with_metadata.py` を実行し、メタデータの活用方法を理解した
- [x] `realistic_example.py` を実行し、実践的な使い方を理解した
- [x] 各トレースの構造をダッシュボードで確認できた
- [x] `flush()` の役割を理解した
- [x] `start_as_current_span()` と `start_as_current_generation()` の違いを理解した

すべてチェックできたら、Phase 1完了です！
