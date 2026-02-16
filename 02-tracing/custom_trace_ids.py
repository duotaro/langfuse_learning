"""
カスタムトレースID

このスクリプトは、以下を学びます：
- Langfuse.create_trace_id(seed=...) で決定的なトレースIDを生成する方法
- 外部システムのIDとLangfuseトレースを紐付ける方法
- trace_context パラメータでトレースIDを手動指定する方法
- 分散トレーシングの基本概念

【なぜ重要か】
デフォルトではLangfuseが自動的にトレースIDを生成しますが、
実務では外部システム（注文ID、チケットIDなど）とトレースを紐付けたい場面が多くあります。
カスタムトレースIDを使うと：
- 外部システムのIDからLangfuseのトレースを直接検索できる
- 同じseedから同じIDが生成されるので、冪等性のある処理に便利
- 分散システム間でトレースを連携できる
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("カスタムトレースID")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# ============================================================
# 例1: create_trace_id() によるID生成
# ============================================================
print("\n--- 例1: create_trace_id() の基本 ---\n")

# ランダムなトレースIDを生成
random_id_1 = Langfuse.create_trace_id()
random_id_2 = Langfuse.create_trace_id()
print(f"ランダムID 1: {random_id_1}")
print(f"ランダムID 2: {random_id_2}")
print("→ 毎回異なるIDが生成される\n")

# seed を指定して決定的なトレースIDを生成
# 同じseedからは常に同じIDが生成される
seed_id_1 = Langfuse.create_trace_id(seed="order-12345")
seed_id_2 = Langfuse.create_trace_id(seed="order-12345")
seed_id_3 = Langfuse.create_trace_id(seed="order-67890")

print(f"seed='order-12345' → {seed_id_1}")
print(f"seed='order-12345' → {seed_id_2}")
print(f"seed='order-67890' → {seed_id_3}")
print(f"→ 同じseedからは同じID: {seed_id_1 == seed_id_2}")
print(f"→ 異なるseedからは異なるID: {seed_id_1 != seed_id_3}")

# ============================================================
# 例2: trace_context でカスタムIDを使う
# ============================================================
print("\n--- 例2: trace_context でカスタムIDを指定 ---\n")

# 外部システムの注文IDからトレースIDを生成
order_id = "order-2026-0216-001"
custom_trace_id = Langfuse.create_trace_id(seed=order_id)
print(f"注文ID: {order_id}")
print(f"生成されたトレースID: {custom_trace_id}")

# trace_context パラメータでトレースIDを指定してスパンを作成
with langfuse.start_as_current_span(
    name="process-order",
    trace_context={"trace_id": custom_trace_id},
    input={"order_id": order_id, "items": ["商品A", "商品B"]},
    metadata={"source": "web-app", "priority": "normal"}
) as span:
    # get_current_trace_id() で確認
    current_trace_id = langfuse.get_current_trace_id()
    print(f"現在のトレースID: {current_trace_id}")
    print(f"カスタムIDと一致: {current_trace_id == custom_trace_id}")

    langfuse.update_current_trace(
        user_id="user-alice",
        session_id="shopping-session-001",
    )

    # 注文処理のシミュレーション
    with langfuse.start_as_current_span(
        name="validate-order",
        input={"order_id": order_id}
    ) as validate_span:
        time.sleep(0.2)
        print("  ✓ 注文バリデーション完了")
        langfuse.update_current_span(output={"valid": True})

    with langfuse.start_as_current_span(
        name="process-payment",
        input={"amount": 5000, "currency": "JPY"}
    ) as payment_span:
        time.sleep(0.3)
        print("  ✓ 決済処理完了")
        langfuse.update_current_span(output={"payment_id": "pay-xyz-789"})

    langfuse.update_current_span(
        output={"status": "completed", "order_id": order_id}
    )

# ============================================================
# 例3: 冪等性のある処理（同じIDで再実行）
# ============================================================
print("\n--- 例3: 冪等性のある処理 ---\n")

# 同じ注文IDから同じトレースIDが生成されるので、
# 再実行しても同じトレースが更新される（新しいトレースは作られない）
print("同じ注文を再処理する場合:")
same_trace_id = Langfuse.create_trace_id(seed=order_id)
print(f"再生成されたトレースID: {same_trace_id}")
print(f"元のトレースIDと一致: {same_trace_id == custom_trace_id}")
print("→ 同じseedなので同じIDが生成される")
print("→ このIDでトレースを作成すると、既存のトレースが上書きされる")

with langfuse.start_as_current_span(
    name="retry-process-order",
    trace_context={"trace_id": same_trace_id},
    input={"order_id": order_id, "retry": True},
    metadata={"reason": "payment_retry"}
) as span:
    time.sleep(0.2)
    print("  ✓ 注文の再処理完了（同じトレースIDで上書き）")
    langfuse.update_current_span(output={"status": "completed"})

# ============================================================
# 例4: 外部システムとの連携パターン
# ============================================================
print("\n--- 例4: 外部システムとの連携パターン ---\n")

# 実務でよくあるパターン：
# 各システムのIDをseedにしてトレースIDを生成し、
# システム間でトレースを追跡可能にする

external_ids = {
    "ticket": "JIRA-1234",
    "request": "req-abc-def",
    "batch_job": "batch-2026-02-16-001",
}

print("外部ID → Langfuse トレースID のマッピング:")
for system, external_id in external_ids.items():
    trace_id = Langfuse.create_trace_id(seed=external_id)
    print(f"  {system}: {external_id} → {trace_id}")

    # 各外部IDに対応するトレースを作成
    with langfuse.start_as_current_span(
        name=f"process-{system}",
        trace_context={"trace_id": trace_id},
        input={"external_id": external_id, "system": system},
        metadata={"external_system": system, "external_id": external_id}
    ) as span:
        time.sleep(0.1)
        langfuse.update_current_span(
            output={"processed": True}
        )

# ============================================================
# 例5: 分散トレーシングの基本概念
# ============================================================
print("\n--- 例5: 分散トレーシングの考え方 ---\n")

# 分散システムでは、1つのリクエストが複数のサービスを通過する
# trace_context を使って、サービス間でトレースを連携できる

# サービスA: リクエストを受信してトレースを開始
request_id = "req-distributed-001"
shared_trace_id = Langfuse.create_trace_id(seed=request_id)
print(f"共有トレースID: {shared_trace_id}")

# サービスA の処理
print("\n[サービスA] API Gateway")
with langfuse.start_as_current_span(
    name="service-a-gateway",
    trace_context={"trace_id": shared_trace_id},
    input={"request_id": request_id, "path": "/api/analyze"},
    metadata={"service": "api-gateway"}
) as span_a:
    time.sleep(0.1)
    print("  ✓ リクエスト受信・認証完了")
    langfuse.update_current_span(output={"authenticated": True})

    # サービスB を呼び出す（同じトレースIDを共有）
    print("\n[サービスB] 分析サービス")
    with langfuse.start_as_current_span(
        name="service-b-analyzer",
        input={"task": "テキスト分析"},
        metadata={"service": "analyzer"}
    ) as span_b:
        time.sleep(0.2)
        print("  ✓ テキスト分析完了")
        langfuse.update_current_span(output={"sentiment": "positive"})

        # サービスC を呼び出す（さらにネスト）
        print("\n[サービスC] レスポンス生成サービス")
        with langfuse.start_as_current_span(
            name="service-c-responder",
            input={"sentiment": "positive"},
            metadata={"service": "responder"}
        ) as span_c:
            time.sleep(0.1)
            print("  ✓ レスポンス生成完了")
            langfuse.update_current_span(
                output={"response": "分析結果: ポジティブ"}
            )

    langfuse.update_current_span(
        output={"status": "completed", "services_called": 3}
    )

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

print("\n【学んだこと】")
print("- Langfuse.create_trace_id(): ランダムなトレースIDを生成")
print("- Langfuse.create_trace_id(seed=...): seedから決定的なIDを生成")
print("- trace_context={'trace_id': ...}: スパン作成時にIDを指定")
print("- 同じseedからは同じIDが生成される（冪等性）")
print("- 外部システムのIDをseedにして連携が可能")
print("- 分散システム間でトレースIDを共有してトレースを統合")

print("\n【ダッシュボードで確認すべきこと】")
print("1. カスタムIDで作成されたトレースを検索")
print("2. 注文処理トレースの構造")
print("3. 冪等な再処理でトレースが上書きされること")
print("4. 分散トレーシング例の3サービスの親子関係")
