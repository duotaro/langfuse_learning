"""
セッション・ユーザー追跡

このスクリプトは、以下を学びます：
- update_current_trace() で session_id, user_id を設定する方法
- 同一セッション内の複数トレースをグループ化
- ユーザーごとのトレース追跡
- ダッシュボードのセッションビュー活用

【なぜ重要か】
実務では、ユーザーが複数回のやり取りを行います（チャットの会話など）。
session_id を設定すると、一連のやり取りをグループとして追跡でき、
user_id を設定すると、特定ユーザーの全トレースを一覧できます。
これはデバッグや品質改善において非常に重要です。
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("セッション・ユーザー追跡")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# ============================================================
# セッションIDとユーザーIDの概念説明
# ============================================================
print("""
【概念】
- session_id: 一連のやり取り（会話）をまとめるID
  例: チャットセッション、1回のワークフロー実行
- user_id: ユーザーを識別するID
  例: ログインユーザーID、APIキーの所有者

ダッシュボードでは：
- セッションビューで同じsession_idのトレースをまとめて表示
- ユーザービューで同じuser_idの全トレースを一覧表示
""")

# ============================================================
# 例1: チャットセッションのシミュレーション
# ============================================================
print("--- 例1: チャットセッション（同一ユーザー、同一セッション） ---\n")

# セッションとユーザーの設定
session_id = "chat-session-001"
user_id = "user-alice"

# 会話の各ターンを個別のトレースとして記録
conversations = [
    {"role": "user", "message": "東京の天気を教えて"},
    {"role": "user", "message": "明日はどう？"},
    {"role": "user", "message": "傘は必要？"},
]

trace_ids = []

for i, conv in enumerate(conversations, 1):
    print(f"ターン {i}: 「{conv['message']}」")

    # 各ターンが1つのトレースになる
    with langfuse.start_as_current_span(
        name=f"chat-turn-{i}",
        input={"message": conv["message"], "turn": i}
    ) as span:
        trace_id = langfuse.get_current_trace_id()
        trace_ids.append(trace_id)

        # ★ update_current_trace() でセッションIDとユーザーIDを設定
        # これにより、このトレースがどのセッション・ユーザーのものか記録される
        langfuse.update_current_trace(
            session_id=session_id,
            user_id=user_id,
        )

        # 処理のシミュレーション
        time.sleep(0.2)

        # 応答を生成
        responses = [
            "東京は晴れ、気温22度です。",
            "明日は曇りのち雨、気温18度の予報です。",
            "はい、明日は午後から雨なので傘を持っていくことをおすすめします。",
        ]
        response = responses[i - 1]
        print(f"  → 応答: {response}")

        langfuse.update_current_span(
            output={"response": response}
        )

print(f"\n  セッションID: {session_id}")
print(f"  ユーザーID: {user_id}")
print(f"  作成されたトレース数: {len(trace_ids)}")

# ============================================================
# 例2: 別のユーザーの別セッション
# ============================================================
print("\n--- 例2: 別のユーザーの別セッション ---\n")

session_id_2 = "chat-session-002"
user_id_2 = "user-bob"

with langfuse.start_as_current_span(
    name="chat-turn-1",
    input={"message": "Pythonの基礎を教えて"}
) as span:
    trace_id_bob = langfuse.get_current_trace_id()

    # 別のユーザー・別のセッションとして記録
    langfuse.update_current_trace(
        session_id=session_id_2,
        user_id=user_id_2,
    )

    time.sleep(0.2)
    print(f"  ユーザー: {user_id_2}")
    print(f"  セッション: {session_id_2}")
    print(f"  質問: Pythonの基礎を教えて")
    print(f"  → 応答: Pythonは初心者に優しいプログラミング言語です...")

    langfuse.update_current_span(
        output={"response": "Pythonは初心者に優しいプログラミング言語です..."}
    )

# ============================================================
# 例3: 同じユーザーの新しいセッション
# ============================================================
print("\n--- 例3: 同じユーザーの新しいセッション ---\n")

# Aliceが新しいセッションを開始
session_id_3 = "chat-session-003"

with langfuse.start_as_current_span(
    name="chat-turn-1",
    input={"message": "レシピを提案して"}
) as span:
    trace_id_alice_2 = langfuse.get_current_trace_id()

    # 同じユーザー（Alice）だが、新しいセッション
    langfuse.update_current_trace(
        session_id=session_id_3,
        user_id=user_id,  # user-alice（同じユーザー）
    )

    time.sleep(0.2)
    print(f"  ユーザー: {user_id}（Aliceの新しいセッション）")
    print(f"  セッション: {session_id_3}")
    print(f"  質問: レシピを提案して")
    print(f"  → 応答: 今日のおすすめは和風パスタです！")

    langfuse.update_current_span(
        output={"response": "今日のおすすめは和風パスタです！"}
    )

# ============================================================
# 例4: セッション内でのマルチステップ処理
# ============================================================
print("\n--- 例4: セッション内でのマルチステップ処理 ---\n")

session_id_4 = "workflow-session-001"
user_id_4 = "user-charlie"

with langfuse.start_as_current_span(
    name="document-analysis",
    input={"document": "quarterly_report.pdf"}
) as span:
    trace_id_workflow = langfuse.get_current_trace_id()

    # セッションとユーザーを設定
    langfuse.update_current_trace(
        session_id=session_id_4,
        user_id=user_id_4,
    )

    print(f"  ユーザー: {user_id_4}")
    print(f"  セッション: {session_id_4}")

    # ステップ1: ドキュメント解析
    with langfuse.start_as_current_span(
        name="parse-document",
        input={"file": "quarterly_report.pdf"}
    ) as parse_span:
        time.sleep(0.2)
        print("  ステップ1: ドキュメント解析完了")
        langfuse.update_current_span(output={"pages": 15, "format": "pdf"})

    # ステップ2: 要約生成
    with langfuse.start_as_current_span(
        name="generate-summary",
        input={"pages": 15}
    ) as summary_span:
        time.sleep(0.3)
        print("  ステップ2: 要約生成完了")
        langfuse.update_current_span(output={"summary_length": 500})

    # ステップ3: キーポイント抽出
    with langfuse.start_as_current_span(
        name="extract-key-points",
        input={"summary_length": 500}
    ) as extract_span:
        time.sleep(0.2)
        print("  ステップ3: キーポイント抽出完了")
        langfuse.update_current_span(output={"key_points": 5})

    langfuse.update_current_span(
        output={"status": "completed", "key_points": 5}
    )

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

# セッション構造のサマリー
print("\n【作成されたセッション構造】")
print(f"""
セッション一覧:
├── {session_id} (user-alice)
│   ├── ターン1: 東京の天気を教えて
│   ├── ターン2: 明日はどう？
│   └── ターン3: 傘は必要？
├── {session_id_2} (user-bob)
│   └── ターン1: Pythonの基礎を教えて
├── {session_id_3} (user-alice)
│   └── ターン1: レシピを提案して
└── {session_id_4} (user-charlie)
    └── ドキュメント解析ワークフロー

ユーザー一覧:
├── user-alice: 2セッション（{session_id}, {session_id_3}）
├── user-bob: 1セッション（{session_id_2}）
└── user-charlie: 1セッション（{session_id_4}）
""")

print("【学んだこと】")
print("- update_current_trace(session_id=...) でセッションを設定")
print("- update_current_trace(user_id=...) でユーザーを設定")
print("- 同じsession_idを持つトレースはセッションビューでグループ化")
print("- 同じuser_idを持つトレースはユーザービューで一覧表示")
print("- session_idは会話やワークフロー単位、user_idはユーザー単位")

print("\n【ダッシュボードで確認すべきこと】")
print("1. Sessions タブ: セッションごとにトレースがグループ化されている")
print("2. Users タブ: ユーザーごとのトレース一覧")
print("3. user-alice が2つのセッションを持っていること")
print("4. 各セッション内のトレースの時系列表示")
