"""
@observe デコレータによる自動トレーシング

このスクリプトは、以下を学びます：
- @observe() デコレータの基本的な使い方
- デコレータを付けるだけでスパンが自動作成される仕組み
- ネストした関数呼び出しで親子関係が自動構築されること
- as_type パラメータでスパンの種類を指定する方法
- context manager パターン（with文）との使い分け

【なぜ重要か】
Phase 1では with langfuse.start_as_current_span() を使ってスパンを手動で作成しました。
@observe デコレータを使うと、関数にデコレータを付けるだけで自動的にスパンが作成されます。
特に複数の関数を組み合わせる場合、コードがとてもすっきりします。
実務では、既存の関数にデコレータを追加するだけでトレーシングを有効にできるので、
既存コードへの影響が最小限で済みます。
"""

import time
from dotenv import load_dotenv
from langfuse import Langfuse, observe

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("@observe デコレータによる自動トレーシング")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# ============================================================
# 例1: 基本的な @observe の使い方
# ============================================================
print("\n--- 例1: 基本的な @observe ---\n")


# @observe() を付けるだけで、この関数が呼ばれると自動的にスパンが作成される
# スパン名はデフォルトで関数名（"greet_user"）になる
@observe()
def greet_user(user_name: str) -> str:
    """ユーザーに挨拶する"""
    time.sleep(0.2)
    greeting = f"こんにちは、{user_name}さん！"
    print(f"  生成した挨拶: {greeting}")
    return greeting


# @observe() を付けた関数を呼び出すだけでトレースが作成される
result = greet_user("太郎")
print(f"  結果: {result}")

# ============================================================
# 例2: ネストした @observe（親子関係の自動構築）
# ============================================================
print("\n--- 例2: ネストした @observe（親子関係） ---\n")


@observe()
def validate_input(text: str) -> dict:
    """入力テキストを検証する"""
    time.sleep(0.1)
    result = {
        "is_valid": len(text) > 0,
        "length": len(text),
        "language": "ja"
    }
    print(f"  [validate_input] 検証結果: {result}")
    return result


@observe()
def process_text(text: str) -> str:
    """テキストを処理する"""
    time.sleep(0.2)
    processed = text.upper()
    print(f"  [process_text] 処理結果: {processed}")
    return processed


@observe()
def format_output(processed_text: str, metadata: dict) -> dict:
    """出力をフォーマットする"""
    time.sleep(0.1)
    output = {
        "text": processed_text,
        "metadata": metadata,
        "timestamp": "2026-02-16T10:00:00"
    }
    print(f"  [format_output] フォーマット完了")
    return output


# ★ 親関数も @observe で装飾
# この関数内で呼ばれる @observe 関数は自動的に子スパンになる
@observe()
def text_pipeline(text: str) -> dict:
    """テキスト処理パイプライン（親関数）"""
    print("  [text_pipeline] パイプライン開始")

    # 各関数呼び出しが自動的に子スパンとして記録される
    validation = validate_input(text)
    processed = process_text(text)
    result = format_output(processed, validation)

    print("  [text_pipeline] パイプライン完了")
    return result


# 親関数を呼ぶだけで、全体の親子関係が自動的に構築される
pipeline_result = text_pipeline("こんにちは世界")
print(f"  最終結果: {pipeline_result}")

# ============================================================
# 例3: @observe の name パラメータ
# ============================================================
print("\n--- 例3: カスタム名の指定 ---\n")


# name パラメータでスパン名をカスタマイズできる
# デフォルトは関数名だが、より分かりやすい名前を付けたい場合に使う
@observe(name="embedding-generation")
def generate_embedding(text: str) -> list:
    """テキストの埋め込みベクトルを生成する"""
    time.sleep(0.2)
    # 擬似的な埋め込みベクトル
    embedding = [0.1, 0.2, 0.3, 0.4, 0.5]
    print(f"  [embedding-generation] ベクトル生成完了（{len(embedding)}次元）")
    return embedding


result = generate_embedding("サンプルテキスト")
print(f"  ベクトル: {result}")

# ============================================================
# 例4: as_type で Generation として記録
# ============================================================
print("\n--- 例4: as_type='generation' でLLM呼び出しを記録 ---\n")


# as_type="generation" を指定すると、Generationとして記録される
# LLM呼び出しをラップする関数に最適
@observe(as_type="generation")
def call_llm(prompt: str) -> str:
    """LLMを呼び出す（擬似）"""
    time.sleep(0.3)
    # 擬似的なLLM応答
    response = f"「{prompt}」に対する回答: これはAIが生成した応答です。"
    print(f"  [call_llm] LLM応答生成完了")

    # Generationの詳細情報を更新
    # @observe 内では langfuse.update_current_generation() で更新可能
    langfuse.update_current_generation(
        model="gpt-4",
        usage_details={
            "input_tokens": 50,
            "output_tokens": 30,
            "total_tokens": 80
        },
        metadata={"temperature": 0.7}
    )

    return response


@observe()
def qa_system(question: str) -> dict:
    """Q&Aシステム"""
    print(f"  [qa_system] 質問: {question}")

    # LLM呼び出し（as_type="generation" で記録される）
    answer = call_llm(question)

    return {"question": question, "answer": answer}


qa_result = qa_system("Pythonとは何ですか？")
print(f"  Q&A結果: {qa_result}")

# ============================================================
# 例5: @observe と update_current_trace の組み合わせ
# ============================================================
print("\n--- 例5: @observe + セッション/ユーザー追跡 ---\n")


@observe()
def chat_handler(message: str, user_id: str, session_id: str) -> str:
    """チャットハンドラー"""
    # @observe の中でも update_current_trace が使える
    langfuse.update_current_trace(
        user_id=user_id,
        session_id=session_id,
    )

    # スパンの追加情報を更新
    langfuse.update_current_span(
        metadata={"handler_version": "2.0"}
    )

    time.sleep(0.2)
    response = f"「{message}」への応答です。"
    print(f"  [chat_handler] ユーザー: {user_id}, セッション: {session_id}")
    print(f"  [chat_handler] 応答: {response}")
    return response


chat_result = chat_handler(
    message="今日の予定を教えて",
    user_id="user-alice",
    session_id="observe-session-001"
)

# ============================================================
# 比較: context manager vs @observe
# ============================================================
print("\n--- 比較: context manager vs @observe ---\n")

print("【context manager パターン（Phase 1で学習）】")
print("""
  with langfuse.start_as_current_span(name="my-task") as span:
      # 処理
      langfuse.update_current_span(output=result)
""")

print("【@observe パターン（Phase 2.1で学習）】")
print("""
  @observe()
  def my_task():
      # 処理
      return result  # 戻り値が自動的にoutputに記録される
""")

print("【使い分けのガイドライン】")
print("  @observe を使うべき場合:")
print("    - 既存の関数にトレーシングを追加したい")
print("    - 関数の入出力を自動的に記録したい")
print("    - ネストした関数呼び出しの親子関係を自動構築したい")
print("  context manager を使うべき場合:")
print("    - 関数化されていないインライン処理をトレースしたい")
print("    - スパンの開始時に詳細なパラメータを設定したい")
print("    - 1つの関数内で複数のスパンを明示的に管理したい")

# データを送信
print("\n" + "=" * 60)
print("データを送信中...")
langfuse.flush()
print("送信完了！")
print("=" * 60)

print("\n【学んだこと】")
print("- @observe() で関数にデコレータを付けるだけでスパンが自動作成")
print("- ネストした @observe 関数は自動的に親子関係が構築される")
print("- name パラメータでスパン名をカスタマイズ可能")
print("- as_type='generation' でLLM Generationとして記録")
print("- @observe 内でも update_current_span() や update_current_trace() が使える")
print("- 関数の引数は自動的にinput、戻り値は自動的にoutputに記録される")

print("\n【ダッシュボードで確認すべきこと】")
print("1. text_pipeline のトレース構造（4つのスパンの親子関係）")
print("2. call_llm が Generation として記録されていること")
print("3. 各スパンのinput/output（関数の引数/戻り値が自動記録）")
print("4. chat_handler のセッション・ユーザー情報")
