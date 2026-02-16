"""
ネストしたスパン

このスクリプトは、スパンのネスト（入れ子構造）を示します。
複数のステップを持つ処理をトレースする際の基本パターンです。
"""

import os
import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("ネストしたスパン")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

print("\n複数のステップを持つタスクを実行します...\n")

# ルートスパン: タスク全体
with langfuse.start_as_current_span(name="multi-step-task") as root:
    trace_id = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id}\n")

    # ステップ1: データ準備
    print("ステップ1: データ準備中...")
    with langfuse.start_as_current_span(name="step-1-prepare-data") as step1:
        time.sleep(0.3)
        data = {"items": [1, 2, 3, 4, 5]}
        print(f"  ✓ データ準備完了: {data}")

    # ステップ2: データ処理
    print("\nステップ2: データ処理中...")
    with langfuse.start_as_current_span(name="step-2-process-data") as step2:

        # ステップ2-1: フィルタリング（さらにネスト）
        print("  ステップ2-1: フィルタリング...")
        with langfuse.start_as_current_span(name="step-2-1-filter") as substep1:
            time.sleep(0.2)
            filtered_data = [x for x in data["items"] if x > 2]
            print(f"    ✓ フィルタリング完了: {filtered_data}")

        # ステップ2-2: 変換（さらにネスト）
        print("  ステップ2-2: 変換...")
        with langfuse.start_as_current_span(name="step-2-2-transform") as substep2:
            time.sleep(0.2)
            transformed_data = [x * 2 for x in filtered_data]
            print(f"    ✓ 変換完了: {transformed_data}")

    # ステップ3: 結果保存
    print("\nステップ3: 結果保存中...")
    with langfuse.start_as_current_span(name="step-3-save-result") as step3:
        time.sleep(0.2)
        result = {"processed_data": transformed_data}
        print(f"  ✓ 結果保存完了: {result}")

print("\nすべてのステップが完了しました！")

# データを送信
print("\nデータを送信中...")
langfuse.flush()
print("送信完了！")

# トレースのURLを取得
trace_url = langfuse.get_trace_url(trace_id=trace_id)

print("\n" + "=" * 60)
print("✓ ネストしたトレースが正常に作成されました！")
print("\nダッシュボードで確認:")
if trace_url:
    print(f"{trace_url}")
else:
    print(f"{os.getenv('LANGFUSE_HOST')}/project/default")
print("=" * 60)

print("\n【学んだこと】")
print("- スパンは自由にネストできる")
print("- 親子関係は自動的に管理される")
print("- ダッシュボードではツリー構造で表示される")
print("- 各スパンの実行時間が計測される")
print("\n【トレース構造】")
print("multi-step-task (親)")
print("├── step-1-prepare-data")
print("├── step-2-process-data (親)")
print("│   ├── step-2-1-filter (子)")
print("│   └── step-2-2-transform (子)")
print("└── step-3-save-result")
