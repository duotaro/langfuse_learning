"""
実践的な例: RAG（検索拡張生成）システム

このスクリプトは、実際のアプリケーションに近い構造を示します：
- 検索→生成のフロー
- Generationの使い方
- スコアリングの基本
- 実践的なメタデータ管理
"""

import os
import time
from dotenv import load_dotenv
from langfuse import Langfuse

# .envファイルから環境変数を読み込む
load_dotenv()

print("=" * 60)
print("実践的な例: RAGシステム")
print("=" * 60)

# Langfuseクライアントを初期化
langfuse = Langfuse()

print("\nユーザーの質問に対してRAGシステムで回答します...\n")

# ユーザーの質問
user_question = "Pythonのリスト内包表記とは何ですか？"
user_id = "user_67890"

# ルートスパン: RAGパイプライン全体
with langfuse.start_as_current_span(
    name="rag-pipeline",
    input={"question": user_question, "user_id": user_id},
    metadata={
        "pipeline_version": "2.0",
        "model": "gpt-4",
        "language": "ja"
    }
) as root:
    trace_id = langfuse.get_current_trace_id()
    print(f"トレースID: {trace_id}")
    print(f"質問: {user_question}\n")

    # ステップ1: 質問の埋め込みベクトル化
    print("ステップ1: 質問をベクトル化中...")
    with langfuse.start_as_current_span(
        name="embed-query",
        input={"text": user_question},
        metadata={"embedding_model": "text-embedding-ada-002"}
    ) as embed_span:
        time.sleep(0.3)

        # 擬似的な埋め込みベクトル
        query_embedding = [0.1, 0.2, 0.3, "..."]  # 実際は1536次元など
        print(f"  ✓ ベクトル化完了（次元数: 1536）")

        langfuse.update_current_span(
            output={"embedding_dim": 1536},
            metadata={"tokens_used": 15}
        )

    # ステップ2: ベクトル検索
    print("\nステップ2: ベクトルデータベースから関連文書を検索中...")
    with langfuse.start_as_current_span(
        name="vector-search",
        input={"query_embedding": "vector[1536]", "top_k": 3},
        metadata={
            "database": "pinecone",
            "index": "python-docs",
            "similarity_metric": "cosine"
        }
    ) as search_span:
        time.sleep(0.4)

        # 検索結果（擬似データ）
        retrieved_docs = [
            {
                "id": "doc_123",
                "content": "リスト内包表記は、Pythonで簡潔にリストを生成する方法です。",
                "score": 0.92,
                "metadata": {"source": "python_tutorial.md"}
            },
            {
                "id": "doc_456",
                "content": "[x*2 for x in range(10)] のように記述します。",
                "score": 0.87,
                "metadata": {"source": "python_examples.md"}
            },
            {
                "id": "doc_789",
                "content": "従来のforループよりも読みやすく、高速です。",
                "score": 0.83,
                "metadata": {"source": "python_best_practices.md"}
            }
        ]

        print(f"  ✓ {len(retrieved_docs)}件の関連文書を取得")
        for i, doc in enumerate(retrieved_docs, 1):
            print(f"    {i}. スコア: {doc['score']:.2f} - {doc['content'][:40]}...")

        langfuse.update_current_span(
            output={
                "num_results": len(retrieved_docs),
                "top_score": retrieved_docs[0]["score"]
            },
            metadata={
                "search_time_ms": 400,
                "total_candidates": 1000
            }
        )

    # ステップ3: コンテキスト構築
    print("\nステップ3: コンテキストを構築中...")
    with langfuse.start_as_current_span(
        name="build-context",
        input={"retrieved_docs": len(retrieved_docs)}
    ) as context_span:
        time.sleep(0.2)

        # 検索結果からコンテキストを構築
        context = "\n\n".join([
            f"[文書{i+1}] {doc['content']}"
            for i, doc in enumerate(retrieved_docs)
        ])

        print(f"  ✓ コンテキスト構築完了（{len(context)}文字）")

        langfuse.update_current_span(
            output={"context_length": len(context)},
            metadata={"num_docs_used": len(retrieved_docs)}
        )

    # ステップ4: プロンプト生成
    print("\nステップ4: プロンプトを生成中...")
    with langfuse.start_as_current_span(
        name="build-prompt",
        input={"question": user_question, "context": context[:100] + "..."}
    ) as prompt_span:
        time.sleep(0.1)

        # RAG用プロンプト
        prompt = f"""以下のコンテキストを使って、質問に回答してください。

コンテキスト:
{context}

質問: {user_question}

回答:"""

        print(f"  ✓ プロンプト生成完了（{len(prompt)}文字）")

        langfuse.update_current_span(
            output={"prompt_length": len(prompt)}
        )

    # ステップ5: LLM生成（Generation）
    print("\nステップ5: LLMで回答を生成中...")
    with langfuse.start_as_current_generation(
        name="llm-generation",
        model="gpt-4",
        input=prompt,
        metadata={
            "temperature": 0.7,
            "max_tokens": 500
        }
    ) as generation:
        time.sleep(0.8)

        # LLMの応答（擬似データ）
        llm_response = """リスト内包表記は、Pythonで簡潔にリストを生成するための構文です。

基本的な書き方は以下の通りです：
[式 for 変数 in イテラブル]

例えば、0から9までの数を2倍にしたリストを作る場合：
[x*2 for x in range(10)]

従来のforループと比べて、より読みやすく、また実行速度も高速です。"""

        print(f"  ✓ LLM応答生成完了")
        print(f"\n--- 生成された回答 ---")
        print(llm_response)
        print("--- 回答終了 ---\n")

        # Generationの出力とトークン使用量を記録
        langfuse.update_current_generation(
            output=llm_response,
            usage_details={
                "input_tokens": 250,
                "output_tokens": 120,
                "total_tokens": 370
            },
            metadata={
                "finish_reason": "stop",
                "response_time_ms": 800
            }
        )

    # ステップ6: 応答の後処理
    print("ステップ6: 応答を整形中...")
    with langfuse.start_as_current_span(
        name="post-process",
        input={"raw_response": llm_response[:50] + "..."}
    ) as post_span:
        time.sleep(0.1)

        # 最終的な応答
        final_response = {
            "answer": llm_response,
            "sources": [doc["metadata"]["source"] for doc in retrieved_docs],
            "confidence": 0.92
        }

        print(f"  ✓ 後処理完了")
        print(f"  参照元: {', '.join(final_response['sources'])}")

        langfuse.update_current_span(output=final_response)

    # ステップ7: スコアリング
    print("\nステップ7: 回答の品質を評価中...")

    # 検索の関連性スコア
    langfuse.score_current_trace(
        name="retrieval_relevance",
        value=retrieved_docs[0]["score"],
        comment=f"トップ文書のスコア: {retrieved_docs[0]['score']}"
    )
    print(f"  ✓ 検索関連性スコア: {retrieved_docs[0]['score']}")

    # 回答の品質スコア（擬似的な評価）
    answer_quality = 0.88
    langfuse.score_current_trace(
        name="answer_quality",
        value=answer_quality,
        comment="明確で正確な回答"
    )
    print(f"  ✓ 回答品質スコア: {answer_quality}")

    # ユーザー満足度（擬似的）
    user_satisfaction = 0.95
    langfuse.score_current_trace(
        name="user_satisfaction",
        value=user_satisfaction,
        comment="ユーザーから高評価"
    )
    print(f"  ✓ ユーザー満足度: {user_satisfaction}")

    # ルートスパンの出力を更新
    langfuse.update_current_span(
        output=final_response,
        metadata={
            "total_processing_time_ms": 2800,
            "num_docs_retrieved": len(retrieved_docs),
            "llm_tokens_used": 370,
            "pipeline_success": True
        }
    )

# データを送信
print("\nデータを送信中...")
langfuse.flush()
print("送信完了！")

# トレースのURLを取得
trace_url = langfuse.get_trace_url(trace_id=trace_id)

print("\n" + "=" * 60)
print("✓ RAGシステムのトレースが正常に作成されました！")
print("\nダッシュボードで確認:")
if trace_url:
    print(f"{trace_url}")
else:
    print(f"{os.getenv('LANGFUSE_HOST')}/project/default")
print("=" * 60)

print("\n【学んだこと】")
print("- 実際のアプリケーションフロー（RAG）のトレース")
print("- start_as_current_generation() でLLM呼び出しを記録")
print("- update_current_generation() でトークン使用量を記録")
print("- score_current_trace() で複数のスコアを追加")
print("- 各ステップのメタデータで詳細情報を記録")
print("\n【ダッシュボードで確認すべきこと】")
print("1. トレース全体の構造（7つのステップ）")
print("2. LLM Generationの詳細（トークン数、コスト）")
print("3. 各スパンの実行時間とボトルネック")
print("4. 3つのスコア（検索関連性、回答品質、満足度）")
print("5. メタデータに記録された詳細情報")
