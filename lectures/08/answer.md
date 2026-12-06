# 第8回 解答

## 宿題・基礎

予備モデル `gemini-3.1-flash-lite` を環境変数で指定し、品質ゲートの段階0を実行した。配布のベースラインとの差分として「モデル」のみが表示され、段階0のテスト28件が通った。講座のRAGエージェントと既存のforkのエージェントをそれぞれ使えるよう、第8回の実行環境を `lectures/08/starter/` に置いた。

| 指標 | 講師ベースライン（gemini-3.5-flash-lite） | 予備モデル |
| --- | ---: | --- |
| 退行ケースの合格率 | 100%（3ケース×3回） | 未計測 |
| 出典付与率 | 100% | 未計測 |
| 平均応答時間 | 2.59秒/問 | 未計測 |
| 入力 / 出力トークン | 31,980 / 1,864 | 未計測 |

ベースラインの値は配布の `data/eval/lec08_baseline.json` から転記した。段階0で確認できたのは、既存テストの通過とモデル設定の差分検出まで。Gemini APIキーがないため、予備モデルでの段階1の3回実行とMLflowへの記録は未実施。予備モデルへの切り替え可否は判断保留。

## 再現

```bash
cd lectures/08/starter
AIE_MODEL=gemini-3.1-flash-lite uv run --frozen python -m app.gate --stage 0 --no-record
```

Gemini APIキーを設定した環境では、同じディレクトリで段階1を実行できる。

```bash
AIE_MODEL=gemini-3.1-flash-lite uv run --with mlflow==3.18.0 python -m app.gate --repeat 3 --name 予備モデル
```
