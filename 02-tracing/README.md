# Phase 2.1: 詳細なトレーシング

## 概要

Phase 1では、Langfuseの基本的なトレーシング（スパンの作成、ネスト、メタデータ、RAGパイプライン）を学びました。

Phase 2.1では、**実務で必要となるより高度なトレーシング機能**を学習します。

### Phase 1との違い

| Phase 1（基礎） | Phase 2.1（実務レベル） |
|---|---|
| スパンの作成・ネスト | エラーハンドリングとログレベル |
| メタデータの基本 | タグ・メタデータの戦略的活用 |
| 単一リクエストのトレース | セッション・ユーザー追跡 |
| 手動のスパン管理 | `@observe` デコレータで自動化 |
| 自動生成のID | カスタムトレースIDで外部連携 |

---

## 学習ファイル一覧

以下の順序で学習を進めてください：

### 1. `error_handling.py` - エラーハンドリングとログレベル
- スパンのレベル（`DEBUG`, `DEFAULT`, `WARNING`, `ERROR`）
- `status_message` でエラー内容を記録
- ダッシュボードでエラーを素早く発見する方法

### 2. `session_user_tracking.py` - セッション・ユーザー追跡
- `update_current_trace()` で `session_id`, `user_id` を設定
- 同一セッション内の複数トレースをグループ化
- ユーザーごとのトレース追跡

### 3. `observe_decorator.py` - @observe デコレータ
- `@observe()` デコレータによる自動トレーシング
- 関数にデコレータを付けるだけでスパンが自動作成
- ネストした関数呼び出しで親子関係が自動構築
- context manager パターンとの使い分け

### 4. `custom_trace_ids.py` - カスタムトレースID
- `Langfuse.create_trace_id(seed=...)` で決定的なトレースID生成
- 外部システムのIDとLangfuseトレースを紐付け
- `trace_context` パラメータでの手動指定

### 5. `tags_and_metadata.py` - タグとメタデータ活用
- タグを使ったトレースの分類・フィルタリング
- メタデータの効果的な活用パターン
- ダッシュボードでのフィルタリング活用

### 6. `complex_pipeline.py` - 総合演習：複雑なパイプライン
- Phase 2.1で学んだ全機能を組み合わせた実践例
- マルチステップのAIエージェント風パイプライン
- 実務でのベストプラクティス

---

## 実行方法

```bash
# プロジェクトルートから実行
# 仮想環境を有効化
source venv/bin/activate

# 各ファイルを順番に実行
python 02-tracing/error_handling.py
python 02-tracing/session_user_tracking.py
python 02-tracing/observe_decorator.py
python 02-tracing/custom_trace_ids.py
python 02-tracing/tags_and_metadata.py
python 02-tracing/complex_pipeline.py
```

## 前提条件

- Phase 1が完了していること
- `.env` ファイルにLangfuseの接続情報が設定済み
- `langfuse` パッケージがインストール済み（`requirements.txt` 参照）

---

## 学習のポイント

各ファイルを実行した後は、**必ずLangfuseダッシュボード**で結果を確認してください。
コードを書くだけでなく、ダッシュボードでの見え方を理解することが実務では重要です。
