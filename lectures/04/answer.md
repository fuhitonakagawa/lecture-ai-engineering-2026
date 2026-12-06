# 第4回 解答

## 宿題・基礎

用語集にないことを明示したうえでの一般的な説明を、根拠の基準では許容する方針にした。[変更後の基準](rubric-basic.md)は配布版の末尾にこの方針を1文追加したもの。同じ評価セット10件と講師ラベルを使い、配布の規則ベースのテストモデルで比較した。自分でのラベル付けと、Geminiでの再採点は未実施。

| 指標 | 変更前 | 変更後 |
| --- | ---: | ---: |
| 根拠の一致 | 9/9 | 10/10 |
| 範囲・ヒント・分かりやすさ・回の表示 | 各10/10 | 各10/10 |
| 総合の一致 | 9/9 | 10/10 |
| 自動判定できたケース | 9/10 | 10/10 |
| 要確認の項目 | 1 | 0 |
| 不一致の項目 | 0 | 0 |

ケース05の根拠が `unsure` から `pass` になった。一致率は両方100%だが、変更前は要確認の1件が分母から外れている。今回観測した変化は判定できた件数の増加。テストモデルは基準の文言を規則で読むため、Geminiが同じ判断をするかは別途検証が必要。

## 再現

リポジトリ直下から実行する。

```bash
uv run --frozen python -m app.judge --model test --labels lectures/04/reference/labels_instructor.jsonl --out /tmp/lec04-before.json
uv run --frozen python -m app.judge --model test --labels lectures/04/reference/labels_instructor.jsonl --rubric lectures/04/rubric-basic.md --out /tmp/lec04-after.json
uv run --frozen pytest -q tests/test_judge.py
```
