"""
総合演習: 複雑なAIエージェントパイプライン

このスクリプトは、Phase 2.1で学んだ全機能を組み合わせた実践的な例です：
- エラーハンドリングとログレベル（error_handling.py）
- セッション・ユーザー追跡（session_user_tracking.py）
- @observe デコレータ（observe_decorator.py）
- カスタムトレースID（custom_trace_ids.py）
- タグとメタデータ（tags_and_metadata.py）

【シナリオ】
カスタマーサポートAIエージェントが、ユーザーの問い合わせを処理します。
1. ユーザー認証
2. 問い合わせ内容の分類
3. ナレッジベース検索
4. 回答生成（LLM）
5. 回答の品質チェック
6. 応答返却

エラーが発生する可能性のあるステップでは適切にハンドリングし、
すべてのステップをトレースして可視化します。
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse, observe

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("総合演習: カスタマーサポートAIエージェント")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()


# ============================================================
# 各処理ステップを @observe で定義
# ============================================================


@observe()
def authenticate_user(user_id: str, api_key: str) -> dict:
    """ユーザー認証を行う"""
    time.sleep(0.2)

    # 認証のシミュレーション
    if not api_key.startswith("sk-"):
        # 認証失敗の場合はERRORレベルで記録
        langfuse.update_current_span(
            level="ERROR",
            status_message=f"無効なAPIキー: {api_key[:5]}..."
        )
        raise ValueError("無効なAPIキーです")

    result = {
        "authenticated": True,
        "user_name": "田中太郎",
        "plan": "enterprise",
        "rate_limit": 100
    }
    print(f"  ✓ 認証成功: {result['user_name']}（{result['plan']}プラン）")
    return result


@observe()
def classify_inquiry(message: str) -> dict:
    """問い合わせ内容を分類する"""
    time.sleep(0.2)

    # 簡易的な分類ロジック
    categories = {
        "返品": {"category": "return", "priority": "high"},
        "配送": {"category": "shipping", "priority": "medium"},
        "使い方": {"category": "how-to", "priority": "low"},
    }

    # キーワードマッチング（実際にはLLMで分類する）
    classification = {"category": "general", "priority": "medium"}
    for keyword, cat_info in categories.items():
        if keyword in message:
            classification = cat_info
            break

    # 分類の信頼度が低い場合はWARNINGで記録
    confidence = 0.65 if classification["category"] == "general" else 0.92
    classification["confidence"] = confidence

    if confidence < 0.7:
        langfuse.update_current_span(
            level="WARNING",
            status_message=f"分類の信頼度が低い: {confidence}"
        )
        print(f"  ⚠ 分類完了（信頼度低: {confidence}）: {classification}")
    else:
        print(f"  ✓ 分類完了: {classification}")

    return classification


@observe()
def search_knowledge_base(query: str, category: str) -> list:
    """ナレッジベースを検索する"""
    time.sleep(0.3)

    # 検索結果のシミュレーション
    knowledge_base = {
        "return": [
            {"id": "kb-001", "title": "返品ポリシー", "content": "商品到着後30日以内であれば返品可能です。", "score": 0.95},
            {"id": "kb-002", "title": "返品手続き", "content": "マイページから返品申請を行ってください。", "score": 0.88},
        ],
        "shipping": [
            {"id": "kb-010", "title": "配送状況確認", "content": "注文履歴から配送状況を確認できます。", "score": 0.91},
        ],
        "general": [
            {"id": "kb-100", "title": "よくある質問", "content": "こちらのFAQをご確認ください。", "score": 0.60},
        ],
    }

    results = knowledge_base.get(category, knowledge_base["general"])

    # メタデータに検索の詳細を記録
    langfuse.update_current_span(
        metadata={
            "search_category": category,
            "results_count": len(results),
            "top_score": results[0]["score"] if results else 0
        }
    )

    print(f"  ✓ 検索完了: {len(results)}件のドキュメントを取得")
    for doc in results:
        print(f"    - [{doc['score']:.2f}] {doc['title']}")

    return results


@observe(as_type="generation")
def generate_response(query: str, context: list, category: str) -> str:
    """LLMで回答を生成する"""
    time.sleep(0.5)

    # コンテキストからプロンプトを構築
    context_text = "\n".join([f"- {doc['content']}" for doc in context])

    # 擬似LLM応答
    responses = {
        "return": "返品についてのお問い合わせありがとうございます。商品到着後30日以内であれば返品が可能です。マイページの注文履歴から返品申請を行ってください。",
        "shipping": "配送状況については、注文履歴ページからリアルタイムで確認いただけます。",
        "general": "お問い合わせありがとうございます。こちらのFAQページに詳しい情報がございます。",
    }
    response = responses.get(category, responses["general"])

    # Generation の詳細情報を更新
    langfuse.update_current_generation(
        model="gpt-4",
        usage_details={
            "input_tokens": 350,
            "output_tokens": 80,
            "total_tokens": 430
        },
        metadata={
            "temperature": 0.3,
            "max_tokens": 500,
            "context_docs": len(context)
        }
    )

    print(f"  ✓ 回答生成完了（{len(response)}文字）")
    return response


@observe()
def check_response_quality(response: str, category: str) -> dict:
    """回答の品質をチェックする"""
    time.sleep(0.2)

    # 品質チェックのシミュレーション
    quality = {
        "relevance": 0.90,
        "completeness": 0.85,
        "tone": "professional",
        "contains_harmful": False,
        "overall_score": 0.87
    }

    # 品質スコアが低い場合はWARNING
    if quality["overall_score"] < 0.7:
        langfuse.update_current_span(
            level="WARNING",
            status_message=f"品質スコアが低い: {quality['overall_score']}"
        )
        print(f"  ⚠ 品質チェック完了（スコア低）: {quality['overall_score']}")
    else:
        print(f"  ✓ 品質チェック完了: スコア {quality['overall_score']}")

    return quality


# ============================================================
# メインパイプライン
# ============================================================
@observe()
def customer_support_pipeline(
    user_id: str,
    session_id: str,
    message: str,
    request_id: str
) -> dict:
    """カスタマーサポートパイプライン（メイン処理）"""

    # セッション・ユーザー追跡
    langfuse.update_current_trace(
        user_id=user_id,
        session_id=session_id,
        tags=["production", "customer-support", "v2.1"],
    )

    print(f"\n  リクエストID: {request_id}")
    print(f"  ユーザー: {user_id}")
    print(f"  セッション: {session_id}")
    print(f"  問い合わせ: {message}\n")

    # ステップ1: ユーザー認証
    print("ステップ1: ユーザー認証")
    try:
        auth_result = authenticate_user(
            user_id=user_id,
            api_key="sk-valid-key-12345"
        )
    except ValueError as e:
        langfuse.update_current_span(
            level="ERROR",
            status_message=f"認証エラー: {str(e)}"
        )
        return {"error": str(e), "status": "auth_failed"}

    # ステップ2: 問い合わせ分類
    print("\nステップ2: 問い合わせ分類")
    classification = classify_inquiry(message)

    # ステップ3: ナレッジベース検索
    print("\nステップ3: ナレッジベース検索")
    search_results = search_knowledge_base(
        query=message,
        category=classification["category"]
    )

    # ステップ4: 回答生成
    print("\nステップ4: 回答生成（LLM）")
    response = generate_response(
        query=message,
        context=search_results,
        category=classification["category"]
    )

    # ステップ5: 品質チェック
    print("\nステップ5: 品質チェック")
    quality = check_response_quality(
        response=response,
        category=classification["category"]
    )

    # スコアリング
    langfuse.score_current_trace(
        name="response_quality",
        value=quality["overall_score"],
        comment=f"カテゴリ: {classification['category']}, 関連性: {quality['relevance']}"
    )
    langfuse.score_current_trace(
        name="classification_confidence",
        value=classification["confidence"],
        comment=f"分類: {classification['category']}"
    )

    # 最終結果
    result = {
        "response": response,
        "category": classification["category"],
        "priority": classification["priority"],
        "quality_score": quality["overall_score"],
        "sources": [doc["title"] for doc in search_results],
        "status": "completed"
    }

    print(f"\n  最終結果:")
    print(f"    カテゴリ: {result['category']}")
    print(f"    優先度: {result['priority']}")
    print(f"    品質スコア: {result['quality_score']}")
    print(f"    参照元: {', '.join(result['sources'])}")

    return result


# ============================================================
# パイプラインの実行
# ============================================================
print("\n" + "=" * 60)
print("パイプライン実行: 問い合わせ1（返品について）")
print("=" * 60)

# カスタムトレースIDを使用
request_id_1 = "support-ticket-001"
custom_trace_id_1 = Langfuse.create_trace_id(seed=request_id_1)

# trace_context は @observe では langfuse_trace_id パラメータで指定
result_1 = customer_support_pipeline(
    user_id="customer-tanaka",
    session_id="support-session-001",
    message="注文した商品を返品したいのですが、手続きを教えてください",
    request_id=request_id_1,
    langfuse_trace_id=custom_trace_id_1,
)

print(f"\n  応答: {result_1['response']}")

# ============================================================
# 2回目の問い合わせ（同じセッション）
# ============================================================
print("\n" + "=" * 60)
print("パイプライン実行: 問い合わせ2（配送について、同じセッション）")
print("=" * 60)

request_id_2 = "support-ticket-002"
custom_trace_id_2 = Langfuse.create_trace_id(seed=request_id_2)

result_2 = customer_support_pipeline(
    user_id="customer-tanaka",
    session_id="support-session-001",  # 同じセッション
    message="あと、前回注文した商品の配送状況も知りたいです",
    request_id=request_id_2,
    langfuse_trace_id=custom_trace_id_2,
)

print(f"\n  応答: {result_2['response']}")

# ============================================================
# 3回目の問い合わせ（一般的な質問 - 分類の信頼度が低い）
# ============================================================
print("\n" + "=" * 60)
print("パイプライン実行: 問い合わせ3（一般的な質問）")
print("=" * 60)

request_id_3 = "support-ticket-003"
custom_trace_id_3 = Langfuse.create_trace_id(seed=request_id_3)

result_3 = customer_support_pipeline(
    user_id="customer-tanaka",
    session_id="support-session-001",
    message="このサービスについてもっと詳しく教えてください",
    request_id=request_id_3,
    langfuse_trace_id=custom_trace_id_3,
)

print(f"\n  応答: {result_3['response']}")

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

# ============================================================
# サマリー
# ============================================================
print(f"""
{'=' * 60}
【総合演習サマリー】
{'=' * 60}

作成されたトレース:
├── {request_id_1}: 返品問い合わせ
│   ├── authenticate_user
│   ├── classify_inquiry（信頼度: 高）
│   ├── search_knowledge_base（2件取得）
│   ├── generate_response（Generation）
│   └── check_response_quality
├── {request_id_2}: 配送問い合わせ
│   └── （同じ構造）
└── {request_id_3}: 一般質問（分類の信頼度: 低 → WARNING）
    └── （同じ構造）

使用した Phase 2.1 の機能:
✓ エラーハンドリング: try/except + level="ERROR"/"WARNING"
✓ セッション追跡: 3つのトレースが同一セッションにグループ化
✓ ユーザー追跡: customer-tanaka のすべてのトレースを追跡
✓ @observe: 全ステップを関数デコレータで自動トレース
✓ カスタムID: チケットIDからトレースIDを生成
✓ タグ: ['production', 'customer-support', 'v2.1']
✓ メタデータ: 各ステップの詳細情報を記録
✓ スコアリング: 回答品質と分類信頼度を記録
""")

print("【ダッシュボードで確認すべきこと】")
print("1. Sessions ビュー: support-session-001 に3つのトレースがグループ化")
print("2. Users ビュー: customer-tanaka のトレース一覧")
print("3. タグフィルタ: 'customer-support' で関連トレースだけ表示")
print("4. 各トレースの親子関係（@observe の自動ネスト）")
print("5. generate_response が Generation として記録されていること")
print("6. 問い合わせ3の classify_inquiry に WARNING が表示されていること")
print("7. 各トレースのスコア（品質、分類信頼度）")
print("8. カスタムトレースIDでの検索")
