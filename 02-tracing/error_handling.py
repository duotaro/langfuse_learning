"""
エラーハンドリングとログレベル

このスクリプトは、以下を学びます：
- スパンのレベル（DEBUG, DEFAULT, WARNING, ERROR）の使い分け
- status_message でエラー内容を記録する方法
- try/except と組み合わせたエラートレーシング
- ダッシュボードでエラーを素早く発見する方法

【なぜ重要か】
本番環境では必ずエラーが発生します。Langfuseのログレベルを適切に設定すると、
ダッシュボードでエラーを素早くフィルタリングして発見できます。
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("エラーハンドリングとログレベル")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# ============================================================
# 例1: 正常処理（DEFAULTレベル）
# ============================================================
print("\n--- 例1: 正常処理（DEFAULTレベル） ---\n")

with langfuse.start_as_current_span(
    name="normal-operation",
    input={"task": "データ変換"},
    metadata={"example": "1-normal"}
) as span:
    trace_id_1 = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id_1}")

    # 正常な処理
    print("  処理を実行中...")
    time.sleep(0.3)
    result = {"status": "success", "items_processed": 100}
    print(f"  ✓ 正常完了: {result}")

    # DEFAULTレベル（明示しなくてもデフォルト）
    # 正常時はレベルを指定しなくてもOK
    langfuse.update_current_span(
        output=result,
        level="DEFAULT",
        status_message="すべてのアイテムを正常に処理しました"
    )

# ============================================================
# 例2: 警告あり（WARNINGレベル）
# ============================================================
print("\n--- 例2: 警告あり（WARNINGレベル） ---\n")

with langfuse.start_as_current_span(
    name="operation-with-warning",
    input={"task": "大量データの処理"},
    metadata={"example": "2-warning"}
) as span:
    trace_id_2 = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id_2}")

    print("  大量データを処理中...")
    time.sleep(0.3)

    # 処理は成功したが、パフォーマンスに懸念がある場合
    processing_time_ms = 4500  # 4.5秒かかった（閾値は3秒）
    threshold_ms = 3000

    if processing_time_ms > threshold_ms:
        print(f"  ⚠ 処理時間が閾値を超過: {processing_time_ms}ms（閾値: {threshold_ms}ms）")

        # WARNINGレベルで記録
        # → ダッシュボードで黄色く表示され、注意が必要なことが分かる
        langfuse.update_current_span(
            output={"items_processed": 10000, "time_ms": processing_time_ms},
            level="WARNING",
            status_message=f"処理時間が閾値を超過: {processing_time_ms}ms > {threshold_ms}ms"
        )
    else:
        langfuse.update_current_span(
            output={"items_processed": 10000, "time_ms": processing_time_ms}
        )

# ============================================================
# 例3: エラー発生（ERRORレベル）
# ============================================================
print("\n--- 例3: エラー発生（ERRORレベル） ---\n")

with langfuse.start_as_current_span(
    name="operation-with-error",
    input={"task": "外部API呼び出し", "url": "https://api.example.com/data"},
    metadata={"example": "3-error"}
) as span:
    trace_id_3 = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id_3}")

    print("  外部APIを呼び出し中...")
    time.sleep(0.3)

    try:
        # エラーをシミュレーション
        raise ConnectionError("接続がタイムアウトしました（10秒経過）")

    except ConnectionError as e:
        error_message = str(e)
        print(f"  ✗ エラー発生: {error_message}")

        # ERRORレベルでスパンを更新
        # → ダッシュボードで赤く表示され、すぐに気づける
        langfuse.update_current_span(
            level="ERROR",
            status_message=f"ConnectionError: {error_message}",
            output={"error": error_message, "error_type": "ConnectionError"},
            metadata={"retry_count": 0, "timeout_seconds": 10}
        )

        # 注意: エラーが発生しても、トレースは正常に記録される
        print("  → エラーはLangfuseに記録されました")

# ============================================================
# 例4: リトライ付きエラーハンドリング（実践パターン）
# ============================================================
print("\n--- 例4: リトライ付きエラーハンドリング ---\n")

with langfuse.start_as_current_span(
    name="retry-operation",
    input={"task": "APIデータ取得（リトライ付き）"},
    metadata={"example": "4-retry", "max_retries": 3}
) as span:
    trace_id_4 = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id_4}")

    max_retries = 3
    success = False

    for attempt in range(1, max_retries + 1):
        # 各リトライを子スパンとして記録
        with langfuse.start_as_current_span(
            name=f"attempt-{attempt}",
            input={"attempt": attempt, "max_retries": max_retries}
        ) as retry_span:
            print(f"  試行 {attempt}/{max_retries}...")
            time.sleep(0.2)

            if attempt < 3:
                # 最初の2回は失敗
                error_msg = f"試行 {attempt} 失敗: サーバーが応答しません"
                print(f"    ✗ {error_msg}")

                langfuse.update_current_span(
                    level="WARNING",
                    status_message=error_msg,
                    output={"success": False, "attempt": attempt}
                )
            else:
                # 3回目で成功
                print(f"    ✓ 試行 {attempt} 成功！")
                success = True

                langfuse.update_current_span(
                    level="DEFAULT",
                    status_message="正常に完了",
                    output={"success": True, "data": {"value": 42}}
                )

    # 親スパンの最終ステータスを更新
    if success:
        langfuse.update_current_span(
            output={"success": True, "total_attempts": max_retries},
            level="WARNING",  # リトライが必要だったのでWARNING
            status_message=f"成功（{max_retries}回の試行が必要）"
        )
    else:
        langfuse.update_current_span(
            output={"success": False, "total_attempts": max_retries},
            level="ERROR",
            status_message=f"全{max_retries}回の試行が失敗"
        )

# ============================================================
# 例5: DEBUGレベル（詳細な開発情報）
# ============================================================
print("\n--- 例5: DEBUGレベル ---\n")

with langfuse.start_as_current_span(
    name="debug-operation",
    input={"task": "データ解析"},
    metadata={"example": "5-debug"}
) as span:
    trace_id_5 = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id_5}")

    # DEBUGレベルは、開発時の詳細情報を記録するのに使う
    # 本番環境では通常フィルタリングで除外する
    with langfuse.start_as_current_span(
        name="debug-parse-input"
    ) as debug_span:
        time.sleep(0.1)
        print("  [DEBUG] 入力データのパース中...")

        # DEBUGレベルで詳細情報を記録
        langfuse.update_current_span(
            level="DEBUG",
            status_message="入力データのパース詳細",
            output={
                "raw_size_bytes": 1024,
                "parsed_fields": ["name", "age", "email"],
                "encoding": "utf-8"
            }
        )

    with langfuse.start_as_current_span(
        name="process-data"
    ) as process_span:
        time.sleep(0.2)
        print("  処理を実行中...")

        langfuse.update_current_span(
            output={"result": "完了"},
            level="DEFAULT"
        )

    print("  ✓ 完了")

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

print("\n【学んだこと】")
print("- DEFAULT: 正常な処理（デフォルト、レベル指定不要）")
print("- DEBUG: 開発時の詳細情報（本番ではフィルタリングで除外）")
print("- WARNING: 動作はするが注意が必要な場合（パフォーマンス低下など）")
print("- ERROR: エラーが発生した場合（API障害、例外など）")
print("- status_message: レベルと一緒にエラー内容や注意事項を記録")
print("- try/except と組み合わせてエラーを確実に記録する")

print("\n【ダッシュボードで確認すべきこと】")
print("1. 各トレースのレベル表示（色分け）")
print("2. ERRORレベルでフィルタリングしてエラーだけ表示")
print("3. status_message の内容")
print("4. リトライパターンの子スパン構造")
print("5. DEBUGスパンの詳細情報")
