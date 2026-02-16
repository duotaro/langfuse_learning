"""
最もシンプルなトレース

このスクリプトは、Langfuseの最も基本的な使い方を示します。
- スパンの作成
- トレースIDの取得
- データの送信
"""

import os
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("最もシンプルなトレース")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

# 最もシンプルなスパンを作成
print("\n1. シンプルなスパンを作成中...")
with langfuse.start_as_current_span(name="simple-task") as span:
    # このブロック内で何か処理を行う
    print("   - タスクを実行しています...")

    # トレースIDを取得
    trace_id = langfuse.get_current_trace_id()
    print(f"   - トレースID: {trace_id}")

    # 簡単な処理のシミュレーション
    import time
    time.sleep(0.5)  # 0.5秒待機

    print("   - タスク完了！")

# データを確実にLangfuseに送信
print("\n2. データを送信中...")
langfuse.flush()
print("   - 送信完了！")

# トレースのURLを取得
trace_url = langfuse.get_trace_url(trace_id=trace_id)

print("\n" + "=" * 60)
print("✓ トレースが正常に作成されました！")
print("\nダッシュボードで確認:")
if trace_url:
    print(f"{trace_url}")
else:
    print(f"{os.getenv('LANGFUSE_HOST')}/project/default")
print("=" * 60)

print("\n【学んだこと】")
print("- with文でスパンを作成")
print("- get_current_trace_id() でトレースIDを取得")
print("- flush() でデータを送信")
print("- get_trace_url() でダッシュボードのURLを取得")
