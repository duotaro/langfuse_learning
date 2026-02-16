# 環境セットアップガイド

このガイドでは、Langfuseを使い始めるための環境構築を行います。

**所要時間**: 約30分

---

## セットアップの流れ

1. Python仮想環境の作成
2. Langfuse SDKのインストール
3. クラウド版Langfuseアカウントの作成
4. APIキーの取得と設定
5. 動作確認

---

## 1. Python仮想環境の作成

プロジェクトのルートディレクトリで実行します。

```bash
# このリポジトリのルートに移動
cd /Users/tyamauchi/projects/ai/langfuse

# Python仮想環境を作成
python3 -m venv venv

# 仮想環境を有効化（macOS/Linux）
source venv/bin/activate

# 仮想環境を有効化（Windows）
# venv\Scripts\activate

# 確認：仮想環境が有効化されているか
which python
# => /Users/tyamauchi/projects/ai/langfuse/venv/bin/python となればOK
```

### 仮想環境の無効化

作業が終わったら以下で無効化できます（今は不要）：
```bash
deactivate
```

---

## 2. Langfuse SDKのインストール

仮想環境が有効化された状態で実行します。

```bash
# 最新のpipにアップグレード
pip install --upgrade pip

# Langfuse SDKをインストール
pip install langfuse

# インストール確認
pip list | grep langfuse
# => langfuse  X.X.X となればOK
```

### requirements.txtの作成

依存関係を記録しておきます：

```bash
# requirements.txtを作成
pip freeze > requirements.txt
```

---

## 3. クラウド版Langfuseアカウントの作成

### 手順

1. ブラウザで https://cloud.langfuse.com を開く
2. 「Sign Up」をクリック
3. 以下のいずれかでサインアップ
   - Googleアカウント（推奨）
   - GitHubアカウント
   - メールアドレス

### 初回ログイン後

1. **Organization（組織）**の作成を求められます
   - 名前: 任意（例: "my-learning"）
   - これをクリック

2. **Project（プロジェクト）**が自動作成されます
   - デフォルトは "default" という名前
   - 後で変更可能

---

## 4. APIキーの取得

### 手順

1. Langfuseダッシュボードで左サイドバーの **Settings（設定）** をクリック
2. **API Keys** タブを選択
3. **Create new API key** をクリック
4. 以下の3つの値が表示されます：
   - **Public Key** (pk-lf-...)
   - **Secret Key** (sk-lf-...)
   - **Host** (https://cloud.langfuse.com)

### 重要な注意事項

- **Secret Keyは一度しか表示されません**
- 必ずコピーして安全な場所に保存してください
- 紛失した場合は新しいキーを作成してください

---

## 5. 環境変数の設定

APIキーを環境変数として設定します。

### 方法1: .envファイルを使う（推奨）

プロジェクトルートに `.env` ファイルを作成します：

```bash
# .envファイルを作成
touch .env
```

`.env` ファイルに以下を記載（実際の値に置き換えてください）：

```bash
LANGFUSE_PUBLIC_KEY="pk-lf-your-public-key-here"
LANGFUSE_SECRET_KEY="sk-lf-your-secret-key-here"
LANGFUSE_HOST="https://cloud.langfuse.com"
```

**注意**: `.env` ファイルは `.gitignore` に含まれているため、Gitにコミットされません。

### 方法2: シェルで直接設定（一時的）

```bash
export LANGFUSE_PUBLIC_KEY="pk-lf-your-public-key-here"
export LANGFUSE_SECRET_KEY="sk-lf-your-secret-key-here"
export LANGFUSE_HOST="https://cloud.langfuse.com"
```

この方法は、シェルを閉じると環境変数が消えます。

---

## 6. python-dotenvのインストール（.env使用時）

.envファイルを使う場合、python-dotenvをインストールします：

```bash
pip install python-dotenv

# requirements.txtに追加
pip freeze > requirements.txt
```

---

## 7. 動作確認

簡単なPythonスクリプトで動作確認します。

### test_connection.py

`01-basics/setup/test_connection.py` を作成：

```python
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
print(f"\nPublic Key: {os.getenv('LANGFUSE_PUBLIC_KEY')[:20]}...")
print(f"Secret Key: {os.getenv('LANGFUSE_SECRET_KEY')[:20]}...")
print(f"Host: {os.getenv('LANGFUSE_HOST')}")

# テストトレース（スパン）の作成
print("\nテストトレースを作成中...")

# 新しいAPI: start_as_current_span() を使用
with langfuse.start_as_current_span(
    name="connection-test",
    metadata={"test": "接続確認", "type": "setup-test"}
) as span:
    trace_id = langfuse.get_current_trace_id()
    print(f"✓ トレースID: {trace_id}")

# データを確実に送信
langfuse.flush()

print("\n成功！Langfuseへの接続が確認できました。")
print("ダッシュボードでトレースを確認してください:")
print(f"{os.getenv('LANGFUSE_HOST')}/project/default")
print("=" * 50)
```

### 実行

```bash
# スクリプトを実行
python 01-basics/setup/test_connection.py
```

### 期待される出力

```
==================================================
Langfuse接続テスト
==================================================

Public Key: pk-lf-xxxxxxxxxxxxx...
Secret Key: sk-lf-xxxxxxxxxxxxx...
Host: https://cloud.langfuse.com

テストトレースを作成中...
✓ トレースID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
✓ サブスパン作成成功

データを送信中...
✓ データ送信完了

成功！Langfuseへの接続が確認できました。
ダッシュボードでトレースを確認してください:
https://cloud.langfuse.com/traces/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
==================================================
```

---

## 8. ダッシュボードで確認

1. 出力されたURLをブラウザで開く
2. 左サイドバーの **Traces** をクリック
3. "connection-test" という名前のトレースが表示されればOK

---

## トラブルシューティング

### エラー: "Unauthorized" または認証エラー

- APIキーが正しく設定されているか確認
- Public KeyとSecret Keyを間違えていないか確認
- .envファイルのパスが正しいか確認

### エラー: "Module not found: langfuse"

- 仮想環境が有効化されているか確認: `which python`
- langfuseがインストールされているか確認: `pip list | grep langfuse`

### エラー: AttributeError: 'Langfuse' object has no attribute 'trace'

- **新しいバージョンではAPIが変更されています**
- `langfuse.trace()` ではなく `langfuse.start_as_current_span()` を使用してください
- 詳細は `01-basics/concepts/API_MIGRATION.md` を参照

### トレースがダッシュボードに表示されない

- `langfuse.flush()` を呼び出してデータを送信
- 数秒待ってからページをリロード（非同期で送信されるため）
- プロジェクトが正しく選択されているか確認
- APIキーが正しいプロジェクトのものか確認

---

## セットアップ完了チェックリスト

- [ ] Python仮想環境が作成され、有効化されている
- [ ] langfuse SDKがインストールされている
- [ ] クラウド版Langfuseアカウントを作成した
- [ ] APIキーを取得し、環境変数に設定した
- [ ] test_connection.pyが正常に実行できた
- [ ] ダッシュボードでトレースを確認できた

---

## 次のステップ

セットアップが完了したら、最初のトレースを作成してみましょう。

次: `../first-trace/README.md` で最初のトレース作成を学ぶ
