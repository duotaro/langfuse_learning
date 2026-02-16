# Langfuse Learning Repository

LLMOps/GenAIOpsエンジニアとしてLangfuseを完璧に理解するための学習リポジトリです。

## 概要

このリポジトリは、Langfuseの基本から応用まで、体系的に学習するために作成されました。
実際にコードを書きながら、LLMアプリケーションのObservability、モニタリング、評価を習得します。

## Langfuseとは？

Langfuseは、LLMアプリケーションのための包括的なObservability（可観測性）プラットフォームです。

**主な機能：**
- トレーシング：LLM呼び出しの記録と可視化
- プロンプト管理：バージョン管理とA/Bテスト
- 評価：LLM出力の品質測定
- モニタリング：コスト、レイテンシ、エラーの監視
- データセット：テストケースの管理

## リポジトリ構成

```
langfuse/
├── 01-basics/          # 基本概念とセットアップ
├── 02-tracing/         # トレーシングの練習
├── 03-prompts/         # プロンプト管理
├── 04-evaluation/      # 評価とスコアリング
├── 05-integrations/    # 各種統合（LangChain, LlamaIndex等）
├── 06-real-world/      # 実践的なユースケース
├── notes/              # 学習メモ
├── LEARNING_PLAN.md    # 詳細な学習計画
├── CLAUDE.md           # このリポジトリの背景と制約
└── README.md           # このファイル
```

## クイックスタート

詳細な学習ステップは [LEARNING_PLAN.md](./LEARNING_PLAN.md) を参照してください。

**学習の進捗**: [PROGRESS.md](./PROGRESS.md) で現在の進捗を確認できます。

## 学習の進め方

1. **Phase 1: 基礎理解** - Langfuseの基本概念とセットアップ
2. **Phase 2: コア機能** - プロンプト管理、評価、データセット
3. **Phase 3: 実践** - 実際のLLMアプリケーションとの統合
4. **Phase 4: 応用** - チーム運用とベストプラクティス


## 仮想環境の準備
```bash
# 仮想環境（.venvフォルダ）を作成
python3 -m venv .venv

# 仮想環境を有効化（これが 'node_modules' をパスに通す作業に近い）
source .venv/bin/activate

# （参考）仮想環境を終了する場合
deactivate
```

## 参考リンク

- [Langfuse公式ドキュメント](https://langfuse.com/docs)
- [Langfuse GitHub](https://github.com/langfuse/langfuse)
- [Langfuseクイックスタートガイド](https://langfuse.com/docs/get-started)

## ライセンス

このリポジトリは個人学習用です。
