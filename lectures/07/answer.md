# 第7回 解答

## 演習

講義の[配布コード](https://github.com/matsuolab/lecture-ai-engineering-2026/tree/99750187aece75d2a3625a4eec77b657db54a0bd/simplechat)で、フロントエンドの `npm ci` と `npm run build`、Lambda の `python3 -m py_compile` が成功した。演習用 AWS アカウントへの接続を確認できていないため、Terraform の plan・apply と公開後の動作確認は未実施。

- STEP 3 の plan の最後の行：
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック：
- STEP 4 の apply の最後の行：
- STEP 4 の `cloudfront_distribution_id`：
- STEP 5 のログイン前の API の結果：
- STEP 5 の Lambda のログ：

## 宿題

- どこまで進んだか：基礎の途中（配布コードのビルド、構成と公開範囲の確認、仮定に基づく月額試算）。
- AI ツールを使った箇所と、自分で確かめた範囲：Codex が配布コードの確認とローカル検証を実行し、試算と記録を作成した。受講者本人による AWS 上の確認は未記録。

### 構成と公開範囲

| AWS サービス | 配布コードで確認した構成 |
| --- | --- |
| CloudFront / S3 | CloudFront の画面はインターネットから閲覧できる。S3 はパブリックアクセスをブロックし、CloudFront が OAC で取得する。 |
| Cognito | 管理者が `allowed_emails` に基づいてユーザーを作成する。自己サインアップは無効。 |
| API Gateway | REST API の `POST /chat` は Cognito のトークンが必要。`OPTIONS` は CORS のプリフライト用で認証なし。 |
| Lambda / Bedrock | 認証を通過したチャットリクエストを Lambda が処理し、Bedrock の Amazon Nova Lite を呼び出す。 |
| CloudWatch Logs | Lambda のログにモデル、Bedrock の応答および `usage`、Lambda の実行時間が出る。 |

### デプロイ後の確認項目

1. 演習用のアカウント・ロールとリージョンを確認する。plan で作成されるリソース、S3 の公開設定、Cognito の利用者登録、Lambda の実行権限を確認し、想定した差分なら apply する。
2. 未ログインのブラウザで画面が開くことを確認し、トークンを付けずに `POST /chat` を送って HTTP 401 が返るか確認する。
3. 招待済み利用者でログインし、個人情報を含まない質問「雲はなぜ白く見えますか？」を送って回答を確認する。CloudWatch Logs で同じ実行の時刻、リクエスト ID、`Using model`、`usage`、`REPORT` を照合し、入力・出力トークン数と実行時間を記録する。

### 月額試算

演習用の小規模利用として、10 人 × 1 日 5 問 × 20 日 = 月 1,000 問を想定した。1 問ごとに入力 1,000 トークン（会話履歴を含む）、出力 300 トークンと仮定した。米国内の Amazon Nova Lite Standard 従量料金は、100 万トークンあたり入力 $0.06、出力 $0.24。

| 内訳 | 月間トークン | 月額 |
| --- | ---: | ---: |
| 入力 | 1,000,000 | $0.060 |
| 出力 | 300,000 | $0.072 |
| 推論の合計 |  | **$0.132** |

無料利用枠やクレジット適用前の推論費用。アプリ全体の月額には、API リクエスト、Lambda 実行、画面配信・転送、S3 保存、Cognito、ログなどの料金が加わる。実行後は `usage` を使って仮定を更新する。会話が長い場合は履歴も入力トークンとして課金される。

- [Amazon Bedrock 料金](https://aws.amazon.com/bedrock/pricing/)
- [AWS 公式ブログの Nova モデル別料金表](https://aws.amazon.com/blogs/machine-learning/effective-cost-optimization-strategies-for-amazon-bedrock/)

## 片付け

この作業では AWS リソースを作成していない。
