# 第6回 解答

## 宿題・基礎

第6回の配布コードを取り込み、サーバー側の `app/mcp_server.py` に `server.tool()(tools.get_lecture_summary)` を追加した。配布のクライアントとMCP接続設定で、変更前後の公開ツールを比較した。

| 確認した項目 | 結果 |
| --- | --- |
| 変更前のツール一覧 | `glossary_search_glossary` の1件 |
| 変更後のツール一覧 | 既存ツールに `glossary_get_lecture_summary` が加わり2件 |
| 「第2回では何を学びますか？」 | テストモデルが `glossary_get_lecture_summary({"lecture": 2})` を呼び出した |
| MCPからの戻り値 | 第2回「ファインチューニングとLoRA」の本文がモデルに戻った |

stdioで配布サーバーを実際に起動し、FunctionModelで呼び出しを指定した。Geminiが質問から自発的にツールを選ぶかは未確認。

## 再現

```bash
uv run --frozen python -m app.mcp_agent --list-tools
uv run --frozen pytest -q tests/test_lecture06_mcp.py
```
