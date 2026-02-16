"""
Langfuse接続テスト

このスクリプトは、Langfuseへの接続が正しく設定されているか確認します。
"""

import os
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

# Langfuseクライアントを初期化
langfuse = Langfuse()

print("=" * 50)
print("Langfuse接続テスト")
print("=" * 50)

# 環境変数の確認
public_key = os.getenv('LANGFUSE_PUBLIC_KEY')
secret_key = os.getenv('LANGFUSE_SECRET_KEY')
host = os.getenv('LANGFUSE_HOST')

if public_key:
    print(f"\nPublic Key: {public_key[:20]}...")
else:
    print("\n⚠ Warning: LANGFUSE_PUBLIC_KEY が設定されていません")

if secret_key:
    print(f"Secret Key: {secret_key[:20]}...")
else:
    print("⚠ Warning: LANGFUSE_SECRET_KEY が設定されていません")

print(f"Host: {host}")

# テストスパン（トレース）の作成
print("\nテストトレースを作成中...")

# 新しいAPI: start_as_current_span() を使用
with langfuse.start_as_current_span(
    name="connection-test",
    metadata={"test": "接続確認", "type": "setup-test"}
) as span:
    # トレースIDとスパンIDを取得
    trace_id = langfuse.get_current_trace_id()
    print(f"✓ トレースID: {trace_id}")

    # ネストしたスパンの例
    with langfuse.start_as_current_span(
        name="sub-task",
        metadata={"description": "ネストしたスパンのテスト"}
    ) as sub_span:
        print(f"✓ サブスパン作成成功")

# データを確実に送信
print("\nデータを送信中...")
langfuse.flush()
print("✓ データ送信完了")

# トレースURLを取得
trace_url = langfuse.get_trace_url(trace_id=trace_id)

print("\n" + "=" * 50)
print("成功！Langfuseへの接続が確認できました。")
print("\nダッシュボードでトレースを確認してください:")
if trace_url:
    print(f"{trace_url}")
else:
    print(f"{host}/project/default")
print("=" * 50)
