# 学習進捗

このファイルは、Langfuse学習の進捗を記録します。

**最終更新**: 2026-02-16

---

## 現在の状況

**現在のPhase**: Phase 2 - コア機能
**進捗**: Phase 2.1 詳細なトレーシング（コード実装完了）

---

## Phase 1: 基礎理解（目標: 1-2日）

### 1.1 Langfuseの基本概念
- [x] LLMOpsの理解
- [x] Observabilityの重要性を理解
- [x] Langfuseの主要コンポーネント学習
  - [x] Trace（トレース）
  - [x] Span（スパン）
  - [x] Generation（生成）
  - [x] Score（スコア）
- [x] `01-basics/concepts/README.md` 作成（新APIに対応）
- [x] `01-basics/concepts/API_MIGRATION.md` 作成（旧API→新API移行ガイド）

### 1.2 環境セットアップ
- [x] Git リポジトリ初期化
- [x] .gitignore 作成
- [x] Python venv 環境作成
- [x] クラウド版Langfuseアカウント作成
- [x] APIキー取得
- [x] langfuse SDKインストール
- [x] 環境変数設定
- [x] `01-basics/setup/` ディレクトリ作成
- [x] `01-basics/setup/SETUP.md` 作成（新APIに対応）
- [x] `01-basics/setup/test_connection.py` 作成・動作確認

### 1.3 最初のトレース作成
- [x] `01-basics/first-trace/README.md` 作成
- [x] `simple_trace.py` - シンプルなトレース
- [x] `nested_spans.py` - ネストしたスパン
- [x] `with_metadata.py` - メタデータとInput/Output
- [x] `realistic_example.py` - 実践的なRAG例
- [ ] すべてのスクリプトを実行して動作確認
- [ ] ダッシュボードで各トレースを確認

**Phase 1 完了日**: コード実装完了（実行は次のステップ）

---

## Phase 2: コア機能（目標: 3-5日）

### 2.1 詳細なトレーシング
- [x] `02-tracing/README.md` 作成（概要、学習の流れ）
- [x] `02-tracing/error_handling.py` - エラーハンドリングとログレベル
  - [x] スパンのレベル（DEBUG, DEFAULT, WARNING, ERROR）
  - [x] status_message でエラー内容を記録
  - [x] try/except と組み合わせたエラートレーシング
  - [x] リトライパターンのトレーシング
- [x] `02-tracing/session_user_tracking.py` - セッション・ユーザー追跡
  - [x] update_current_trace() で session_id, user_id を設定
  - [x] 同一セッション内の複数トレースのグループ化
  - [x] ユーザーごとのトレース追跡
  - [x] マルチステップ処理のセッション管理
- [x] `02-tracing/observe_decorator.py` - @observe デコレータ
  - [x] @observe() の基本的な使い方
  - [x] ネストした関数呼び出しの親子関係自動構築
  - [x] name パラメータでカスタム名指定
  - [x] as_type="generation" でLLM Generationとして記録
  - [x] context manager パターンとの使い分け
- [x] `02-tracing/custom_trace_ids.py` - カスタムトレースID
  - [x] Langfuse.create_trace_id(seed=...) で決定的ID生成
  - [x] trace_context パラメータでの手動指定
  - [x] 外部システムIDとの連携パターン
  - [x] 分散トレーシングの基本概念
- [x] `02-tracing/tags_and_metadata.py` - タグとメタデータ活用
  - [x] update_current_trace(tags=[...]) でタグ設定
  - [x] 環境別・チーム別・機能別のタグ設計
  - [x] メタデータの効果的な活用パターン
  - [x] A/Bテストでのタグ・メタデータ活用
- [x] `02-tracing/complex_pipeline.py` - 総合演習
  - [x] 全機能を組み合わせたカスタマーサポートAIエージェント
  - [x] エラーハンドリング + セッション追跡 + @observe + カスタムID + タグ
- [ ] すべてのスクリプトを実行して動作確認
- [ ] ダッシュボードで各トレースを確認

### 2.2 プロンプト管理
- [ ] 未着手

### 2.3 評価とスコアリング
- [ ] 未着手

### 2.4 データセットとテスト
- [ ] 未着手

**Phase 2 完了日**: 未完了

---

## Phase 3: 実践（目標: 1週間）

### 3.1 OpenAI統合
- [ ] 未着手

### 3.2 Anthropic Claude統合
- [ ] 未着手

### 3.3 LangChain統合
- [ ] 未着手

### 3.4 LlamaIndex統合
- [ ] 未着手

### 3.5 実践的なユースケース実装
- [ ] 未着手

**Phase 3 完了日**: 未完了

---

## Phase 4: 応用（継続的）

### 4.1 チーム運用
- [ ] 未着手

### 4.2 コスト最適化
- [ ] 未着手

### 4.3 パフォーマンスチューニング
- [ ] 未着手

### 4.4 高度なトピック
- [ ] 未着手

---

## 学習メモ

### 2026-02-15

**午前: リポジトリ準備**
- リポジトリ作成
- README.md、CLAUDE.md、LEARNING_PLAN.md作成
- 学習環境決定：クラウド版Langfuse + venv
- 学習スタイル決定：「まず動かす」アプローチ

**午後: 環境構築とAPI移行対応**
- Git リポジトリ初期化
- Python venv環境作成
- Langfuse SDK インストール
- クラウド版Langfuseアカウント作成
- 接続テスト実行
- **重要な発見**: LangfuseのAPIが新しくなっている（OpenTelemetryベース）
  - 旧API: `langfuse.trace()` → 新API: `langfuse.start_as_current_span()`
  - すべてのドキュメントを新APIに更新
  - API移行ガイド作成（`01-basics/concepts/API_MIGRATION.md`）

**完了した内容**:
- Phase 1.1: 基本概念の理解 ✅
- Phase 1.2: 環境セットアップ ✅
- 接続テスト成功 ✅
- トレース確認完了 ✅

---

## 次のアクション

1. ~~Gitリポジトリ初期化~~ ✅
2. ~~Python venv環境作成~~ ✅
3. ~~クラウド版Langfuseアカウント作成~~ ✅
4. ~~最初のトレース作成~~ ✅
5. ~~Phase 2.1: 詳細なトレーシング（コード実装）~~ ✅
6. **Phase 2.1**: スクリプト実行とダッシュボード確認
7. **Phase 2.2**: プロンプト管理

### 2026-02-16

**Phase 2.1: 詳細なトレーシング実装**
- `02-tracing/` ディレクトリに6つの学習ファイルを作成
- **重要な発見**: `propagate_attributes()` は存在しない → `update_current_trace()` を使用
  - `session_id`, `user_id`, `tags` はすべて `update_current_trace()` で設定
- `@observe()` デコレータと `with` 文の使い分けを整理
- カスタムトレースID: `Langfuse.create_trace_id(seed=...)` で外部IDと連携可能
- 総合演習でカスタマーサポートAIエージェントパイプラインを実装

---

## 困ったこと・疑問点

（学習中に出てきた疑問や問題を記録）

---

## 参考リンク

- [Langfuse公式ドキュメント](https://langfuse.com/docs)
- [クラウド版Langfuse](https://cloud.langfuse.com)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
