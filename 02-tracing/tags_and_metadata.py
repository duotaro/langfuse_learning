"""
タグとメタデータの活用

このスクリプトは、以下を学びます：
- タグを使ったトレースの分類・フィルタリング
- update_current_trace(tags=[...]) の使い方
- メタデータの効果的な活用パターン
- ダッシュボードでのフィルタリング活用

【なぜ重要か】
本番環境では1日に数千〜数百万のトレースが発生します。
タグを使うと、特定の条件（本番/テスト、機能、優先度など）でトレースをフィルタリングでき、
メタデータを使うと、各トレースに構造化された詳細情報を付与できます。
これにより、問題の特定やパフォーマンス分析が格段に効率化されます。
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("タグとメタデータの活用")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# ============================================================
# タグとメタデータの違い
# ============================================================
print("""
【タグとメタデータの違い】

タグ（tags）:
  - 文字列のリスト（例: ["production", "chat", "v2"]）
  - ダッシュボードでフィルタリングに使用
  - カテゴリ分類に最適
  - update_current_trace(tags=[...]) で設定

メタデータ（metadata）:
  - 辞書型の自由なデータ（例: {"version": "2.0", "region": "ap-northeast-1"}）
  - 各スパンに詳細情報を付与
  - デバッグ情報や設定値の記録に最適
  - start_as_current_span(metadata={...}) で設定
""")

# ============================================================
# 例1: 基本的なタグの使い方
# ============================================================
print("--- 例1: 基本的なタグの使い方 ---\n")

with langfuse.start_as_current_span(
    name="chat-request",
    input={"message": "天気を教えて"}
) as span:
    trace_id_1 = langfuse.get_current_trace_id()

    # ★ update_current_trace() でタグを設定
    # タグはトレースレベルで設定する（スパンではなくトレース全体に付く）
    langfuse.update_current_trace(
        tags=["production", "chat", "weather-bot"],
    )

    time.sleep(0.2)
    print(f"  トレースID: {trace_id_1}")
    print(f"  タグ: ['production', 'chat', 'weather-bot']")
    print("  → ダッシュボードで 'production' でフィルタすると表示される")
    print("  → 'chat' でフィルタすると表示される")
    print("  → 'weather-bot' でフィルタすると表示される")

    langfuse.update_current_span(output={"response": "晴れです"})

# ============================================================
# 例2: 環境別のタグ付け
# ============================================================
print("\n--- 例2: 環境別のタグ付け ---\n")

# 実務では環境ごとにタグを変えると、本番のトレースだけを見たい時に便利
environments = [
    {"env": "development", "tags": ["development", "debug"]},
    {"env": "staging", "tags": ["staging", "pre-release"]},
    {"env": "production", "tags": ["production", "monitored"]},
]

for env_config in environments:
    with langfuse.start_as_current_span(
        name="api-request",
        input={"endpoint": "/api/health"},
        metadata={"environment": env_config["env"]}
    ) as span:
        trace_id = langfuse.get_current_trace_id()

        # 環境に応じたタグを設定
        langfuse.update_current_trace(
            tags=env_config["tags"],
        )

        time.sleep(0.1)
        print(f"  環境: {env_config['env']} → タグ: {env_config['tags']}")

        langfuse.update_current_span(output={"status": "healthy"})

# ============================================================
# 例3: 機能別・チーム別のタグ付け
# ============================================================
print("\n--- 例3: 機能別・チーム別のタグ付け ---\n")

# タグを使って、どのチームのどの機能かを分類する
features = [
    {
        "name": "rag-query",
        "tags": ["production", "rag", "team-search"],
        "input": {"query": "Pythonのリスト内包表記"},
    },
    {
        "name": "chat-completion",
        "tags": ["production", "chat", "team-frontend"],
        "input": {"message": "挨拶して"},
    },
    {
        "name": "content-moderation",
        "tags": ["production", "moderation", "team-safety"],
        "input": {"text": "チェック対象テキスト"},
    },
]

for feature in features:
    with langfuse.start_as_current_span(
        name=feature["name"],
        input=feature["input"]
    ) as span:
        langfuse.update_current_trace(tags=feature["tags"])

        time.sleep(0.1)
        print(f"  機能: {feature['name']} → タグ: {feature['tags']}")

        langfuse.update_current_span(output={"processed": True})

print("\n  → 'team-search' でフィルタ: RAG関連のトレースだけ表示")
print("  → 'moderation' でフィルタ: コンテンツ審査のトレースだけ表示")

# ============================================================
# 例4: メタデータの効果的な活用パターン
# ============================================================
print("\n--- 例4: メタデータの効果的な活用パターン ---\n")

with langfuse.start_as_current_span(
    name="comprehensive-request",
    input={"query": "メタデータの例"},
    # ★ スパンレベルのメタデータ: このスパンに関する詳細情報
    metadata={
        # アプリケーション情報
        "app_version": "2.1.0",
        "api_version": "v3",
        "deployment_id": "deploy-abc-123",

        # 環境情報
        "environment": "production",
        "region": "ap-northeast-1",
        "instance_id": "i-0abc1234def5678",

        # リクエスト情報
        "client_type": "web",
        "client_version": "1.5.0",
        "user_agent": "Mozilla/5.0 ...",

        # 機能フラグ
        "feature_flags": {
            "new_model": True,
            "caching_enabled": True,
            "ab_test_group": "B"
        },

        # パフォーマンス情報
        "queue_wait_time_ms": 50,
    }
) as span:
    trace_id_meta = langfuse.get_current_trace_id()

    langfuse.update_current_trace(
        tags=["production", "web", "v2.1"],
    )

    print(f"  トレースID: {trace_id_meta}")
    print("  メタデータに記録した情報:")
    print("    - アプリケーション情報（バージョン、デプロイID）")
    print("    - 環境情報（リージョン、インスタンスID）")
    print("    - リクエスト情報（クライアント種別）")
    print("    - 機能フラグ（A/Bテストグループなど）")
    print("    - パフォーマンス情報（キュー待ち時間）")

    # 子スパンにも個別のメタデータを設定
    with langfuse.start_as_current_span(
        name="llm-call",
        metadata={
            "model": "gpt-4",
            "temperature": 0.7,
            "max_tokens": 1000,
            "cache_hit": True,
            "cache_key": "hash-abc123"
        }
    ) as llm_span:
        time.sleep(0.2)
        print("  LLM呼び出しメタデータ: モデル設定、キャッシュ情報")
        langfuse.update_current_span(
            output={"response": "メタデータの例の応答"},
            metadata={"response_time_ms": 200}
        )

    langfuse.update_current_span(
        output={"status": "completed"},
        metadata={"total_time_ms": 300}
    )

# ============================================================
# 例5: タグとメタデータの組み合わせ（実務パターン）
# ============================================================
print("\n--- 例5: 実務でのベストプラクティス ---\n")

# A/Bテストのシナリオ
ab_test_configs = [
    {"group": "A", "model": "gpt-3.5-turbo", "prompt_version": "v1"},
    {"group": "B", "model": "gpt-4", "prompt_version": "v2"},
]

for config in ab_test_configs:
    with langfuse.start_as_current_span(
        name="ab-test-query",
        input={"query": "テスト質問"},
        # メタデータ: 詳細な設定値
        metadata={
            "ab_test_name": "model-comparison-2026-02",
            "ab_group": config["group"],
            "model": config["model"],
            "prompt_version": config["prompt_version"],
        }
    ) as span:
        # タグ: フィルタリング用のカテゴリ
        langfuse.update_current_trace(
            tags=[
                "ab-test",
                f"ab-group-{config['group']}",
                config["model"],
                "production"
            ],
        )

        time.sleep(0.2)
        print(f"  A/Bテスト グループ{config['group']}:")
        print(f"    モデル: {config['model']}")
        print(f"    プロンプト: {config['prompt_version']}")
        print(f"    タグ: {['ab-test', f'ab-group-{config[\"group\"]}', config['model']]}")

        langfuse.update_current_span(
            output={"response": f"グループ{config['group']}の応答"}
        )

print("\n  → 'ab-group-A' でフィルタ: グループAのトレースだけ比較")
print("  → 'ab-group-B' でフィルタ: グループBのトレースだけ比較")
print("  → メタデータでモデルやプロンプトバージョンの詳細を確認")

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

print("\n【学んだこと】")
print("- update_current_trace(tags=[...]) でトレースにタグを設定")
print("- タグは文字列のリスト、ダッシュボードでフィルタリングに使用")
print("- メタデータは辞書型、詳細な情報を構造化して記録")
print("- タグは「分類」、メタデータは「詳細情報」と使い分ける")
print("- 環境別、チーム別、機能別のタグ付けで運用を効率化")
print("- A/Bテストではタグでグループ分け、メタデータで設定値を記録")

print("\n【ダッシュボードで確認すべきこと】")
print("1. タグでフィルタリング（例: 'production' のトレースだけ表示）")
print("2. 複数タグの AND/OR フィルタリング")
print("3. 各トレースのメタデータタブで詳細情報を確認")
print("4. A/Bテストグループ間のパフォーマンス比較")

print("\n【タグ設計のベストプラクティス】")
print("- 環境: 'production', 'staging', 'development'")
print("- 機能: 'chat', 'rag', 'moderation'")
print("- チーム: 'team-search', 'team-frontend'")
print("- バージョン: 'v2.0', 'v2.1'")
print("- テスト: 'ab-test', 'ab-group-A'")
print("- 重要度: 'high-priority', 'monitored'")
