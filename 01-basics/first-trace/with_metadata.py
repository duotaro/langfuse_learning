"""
メタデータとInput/Outputの活用

このスクリプトは、以下を示します：
- input/outputの記録
- metadataの活用
- スパンの更新（update_current_span）
- レベル設定（ERROR, WARNING, DEFAULT）
"""

import os
import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("メタデータとInput/Outputの活用")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

print("\nユーザーリクエストを処理します...\n")

# ユースケース: ユーザーからのリクエスト処理
user_request = {
    "user_id": "user_12345",
    "query": "東京の天気を教えて",
    "language": "ja"
}

# ルートスパン: リクエスト処理全体
with langfuse.start_as_current_span(
    name="process-user-request",
    input=user_request,  # 入力データを記録
    metadata={
        "service": "weather-bot",
        "version": "1.0.0",
        "environment": "development"
    }
) as root:
    trace_id = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id}")
    print(f"ユーザー: {user_request['user_id']}")
    print(f"質問: {user_request['query']}\n")

    # ステップ1: ユーザー認証
    print("ステップ1: ユーザー認証中...")
    with langfuse.start_as_current_span(
        name="authenticate-user",
        input={"user_id": user_request["user_id"]},
        metadata={"auth_method": "token"}
    ) as auth_span:
        time.sleep(0.2)
        auth_result = {"authenticated": True, "user_name": "Alice"}
        print(f"  ✓ 認証成功: {auth_result['user_name']}")

        # 出力を記録
        langfuse.update_current_span(output=auth_result)

    # ステップ2: クエリ解析
    print("\nステップ2: クエリ解析中...")
    with langfuse.start_as_current_span(
        name="parse-query",
        input={"query": user_request["query"]},
        metadata={"language": user_request["language"]}
    ) as parse_span:
        time.sleep(0.3)
        parsed_query = {
            "intent": "weather_query",
            "location": "東京",
            "entities": ["東京"]
        }
        print(f"  ✓ 解析完了: {parsed_query['intent']}")

        # 出力を記録
        langfuse.update_current_span(output=parsed_query)

    # ステップ3: 外部API呼び出し（エラーハンドリング付き）
    print("\nステップ3: 天気API呼び出し中...")
    try:
        with langfuse.start_as_current_span(
            name="call-weather-api",
            input={"location": parsed_query["location"]},
            metadata={"api": "openweathermap", "timeout": 5}
        ) as api_span:
            time.sleep(0.4)

            # 成功ケース
            weather_data = {
                "location": "東京",
                "temperature": 22,
                "condition": "晴れ",
                "humidity": 60
            }
            print(f"  ✓ 天気データ取得: {weather_data['condition']}, {weather_data['temperature']}°C")

            # 出力を記録
            langfuse.update_current_span(
                output=weather_data,
                metadata={"response_time_ms": 400}
            )

    except Exception as e:
        # エラーケースの例（実際にはエラーにしない）
        print(f"  ⚠ エラー発生: {str(e)}")

        # エラーレベルでスパンを更新
        langfuse.update_current_span(
            level="ERROR",
            status_message=str(e),
            metadata={"error_type": "APIError"}
        )

    # ステップ4: 応答生成
    print("\nステップ4: 応答生成中...")
    with langfuse.start_as_current_span(
        name="generate-response",
        input={
            "weather_data": weather_data,
            "language": user_request["language"]
        }
    ) as response_span:
        time.sleep(0.2)
        response = f"東京の天気は{weather_data['condition']}で、気温は{weather_data['temperature']}度です。"
        print(f"  ✓ 応答生成: {response}")

        # 出力を記録
        langfuse.update_current_span(
            output={"response": response},
            metadata={"response_length": len(response)}
        )

    # ルートスパンの出力を記録
    final_output = {
        "response": response,
        "user_name": auth_result["user_name"],
        "processing_time_ms": 1100
    }

    print(f"\n最終応答: {response}")

    # トレース全体の出力を更新
    langfuse.update_current_span(
        output=final_output,
        metadata={"total_steps": 4, "status": "success"}
    )

# データを送信
print("\nデータを送信中...")
langfuse.flush()
print("送信完了！")

# トレースのURLを取得
trace_url = langfuse.get_trace_url(trace_id=trace_id)

print("\n" + "=" * 60)
print("✓ メタデータ付きトレースが正常に作成されました！")
print("\nダッシュボードで確認:")
if trace_url:
    print(f"{trace_url}")
else:
    print(f"{os.getenv('LANGFUSE_HOST')}/project/default")
print("=" * 60)

print("\n【学んだこと】")
print("- input: スパンへの入力データを記録")
print("- output: スパンからの出力データを記録")
print("- metadata: 追加情報（バージョン、環境など）を記録")
print("- update_current_span(): スパン実行中に情報を更新")
print("- level: スパンの重要度（ERROR, WARNING, DEFAULT）を設定")
print("\n【ダッシュボードで確認すべきこと】")
print("- 各スパンのInput/Outputタブ")
print("- Metadataタブの追加情報")
print("- エラーレベルのスパンの表示")
