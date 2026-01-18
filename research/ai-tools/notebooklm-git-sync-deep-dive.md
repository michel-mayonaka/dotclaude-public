---
prompt: "notebook-lmにgitリポジトリのベースブランチ更新をhookに内容同期をさせることができるか？"
date: 2026-01-18 15:30
skill: dot-research/deep-dive
skill_hash: d64dbe4
tags:
  - ai-tools/notebooklm
  - dev-workflow/git
hearing:
  - question: "NotebookLMへのGitリポジトリ同期について、特に知りたい側面はありますか？"
    answer: "実装方法全般"
---

# NotebookLM × Git リポジトリ同期 詳細調査レポート

## エグゼクティブサマリー

NotebookLMへのGitリポジトリ自動同期は**現時点では公式機能として提供されていない**。ただし、NotebookLM Enterprise APIを利用すれば技術的には実現可能。個人版ではAPIが提供されておらず、ブラウザ自動化やサードパーティツールを介した回避策が必要。GitHub Actionsをトリガーとした自動同期は、Enterprise版でのみ公式サポートされるアーキテクチャとなる。

---

## 1. 基本概念

### 1.1 定義と背景

**NotebookLM**はGoogleが提供するAI研究アシスタントで、ドキュメントをソースとしてアップロードし、それに基づいた質問応答や要約生成を行う。2023年にリリースされ、2025年にEnterpriseエディションでAPI機能が追加された。

**Git同期要件**：ベースブランチ（main/master）への更新をトリガーに、リポジトリの内容をNotebookLMのソースとして自動更新すること。

### 1.2 解決する問題

- コードベースのドキュメントを常に最新状態でNotebookLMに反映
- 手動でのソース更新作業の削減
- 開発チーム間でのナレッジベースの自動同期

### 1.3 主要な構成要素

| 要素 | 役割 |
|------|------|
| GitHub/GitLab | ソースコード管理、Webhookトリガー |
| GitHub Actions | CI/CDパイプライン、同期処理の実行 |
| NotebookLM API | ソースの追加・更新（Enterprise版のみ） |
| Google Cloud Storage | 中間ストレージ（Enterprise版で使用） |

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

```
┌─────────────┐    push     ┌─────────────────┐
│   GitHub    │ ──────────> │  GitHub Actions │
│ Repository  │             │   (Workflow)    │
└─────────────┘             └────────┬────────┘
                                     │
                    ┌────────────────┼────────────────┐
                    │                │                │
                    v                v                v
            ┌───────────┐    ┌───────────┐    ┌───────────┐
            │  pyragify │    │    GCS    │    │  Browser  │
            │ (変換)    │    │ (Storage) │    │ Automation│
            └─────┬─────┘    └─────┬─────┘    └─────┬─────┘
                  │                │                │
                  v                v                v
            ┌─────────────────────────────────────────────┐
            │           NotebookLM                        │
            │  ┌─────────────────────────────────────┐    │
            │  │  Enterprise API (Discovery Engine)  │    │
            │  └─────────────────────────────────────┘    │
            └─────────────────────────────────────────────┘
```

### 2.2 主要コンポーネント

#### NotebookLM Enterprise API

Google Cloud Discovery Engine APIを通じて提供される。主要エンドポイント：

- `notebooks.create` - ノートブック作成
- `notebooks.sources.batchCreate` - ソースの一括追加
- `notebooks.sources.uploadFile` - ファイルアップロード
- `notebooks.sources.batchDelete` - ソースの一括削除

ベースURL: `https://{LOCATION}-discoveryengine.googleapis.com/v1alpha/...`

#### storage-notebooklm-sync（GitHub Action）

NotebookLM Enterpriseユーザー向けのGitHub Actionで、リポジトリ内容をGCS経由でNotebookLMに同期する。

**重要**: 現在 "THIS IS NOT READY TO USE YET" との警告があり、開発中のステータス。

#### pyragify

リポジトリコンテンツをNotebookLM対応フォーマットに変換するツール。Python、Markdown、HTML等をセマンティックにチャンキングする。

### 2.3 データフロー / 処理フロー

**Enterprise版での推奨フロー**:

1. `main`ブランチへのpushをGitHub Actionsが検知
2. リポジトリコンテンツをpyragifyで変換（オプション）
3. Google Cloud Storageにアップロード
4. NotebookLM Enterprise APIを呼び出してソースを更新
5. Vertex AI Agent BuilderがData Storeを更新

---

## 3. 技術的詳細

### 3.1 内部実装

#### NotebookLMのソース管理の仕組み

NotebookLMは**静的スナップショット方式**を採用：

- ソースは追加時点のコピーとして保存される
- 元ファイルの変更は自動追跡されない
- Google Driveファイルのみ手動で「Sync with Drive」が可能
- 他のソースタイプは削除→再追加が必要

#### API認証フロー

```bash
# 1. Google Drive アクセス権限を含む認証
gcloud auth login --enable-gdrive-access

# 2. アクセストークン取得
TOKEN=$(gcloud auth print-access-token)

# 3. API呼び出し
curl -X POST \
  "https://us-discoveryengine.googleapis.com/v1alpha/..." \
  -H "Authorization: Bearer $TOKEN"
```

### 3.2 主要なAPI / インターフェース

| API/メソッド | 説明 | 使用例 |
|--------------|------|--------|
| `notebooks.create` | 新規ノートブック作成 | プロジェクト初期化時 |
| `notebooks.sources.batchCreate` | 複数ソース一括追加 | リポジトリ全体の同期 |
| `notebooks.sources.uploadFile` | 単一ファイルアップロード | PDF/音声の追加 |
| `notebooks.get` | ノートブック情報取得 | 同期状態の確認 |
| `notebooks:share` | ノートブック共有 | チーム展開 |

### 3.3 設定オプション

**GitHub Actions ワークフロー設定例**:

```yaml
name: Sync to NotebookLM
on:
  push:
    branches: [main]

jobs:
  sync:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Authenticate to GCP
        uses: google-github-actions/auth@v2
        with:
          credentials_json: ${{ secrets.GCP_SA_KEY }}

      - name: Upload to GCS
        run: |
          gsutil -m cp -r . gs://${{ secrets.CODE_GCS }}/

      - name: Trigger NotebookLM sync
        run: |
          # Enterprise API呼び出し
```

---

## 4. 実践ガイド

### 4.1 導入方法

#### 前提条件

| 要件 | 個人版 | Enterprise版 |
|------|--------|--------------|
| NotebookLM アカウント | 必須 | 必須 |
| Google Cloud プロジェクト | 不要 | 必須 |
| API アクセス | なし | あり |
| 月額費用 | 無料〜$19.99 | $9/ライセンス |

#### Enterprise版セットアップ

```bash
# 1. GCP プロジェクト設定
gcloud config set project YOUR_PROJECT_ID

# 2. 必要なAPIを有効化
gcloud services enable discoveryengine.googleapis.com

# 3. サービスアカウント作成
gcloud iam service-accounts create notebooklm-sync \
  --display-name="NotebookLM Sync"

# 4. 必要な権限を付与
gcloud projects add-iam-policy-binding YOUR_PROJECT_ID \
  --member="serviceAccount:notebooklm-sync@YOUR_PROJECT_ID.iam.gserviceaccount.com" \
  --role="roles/discoveryengine.admin"
```

### 4.2 基本的な使い方

#### 方法1: Enterprise API直接利用

```python
import requests
from google.auth import default
from google.auth.transport.requests import Request

# 認証
credentials, project = default()
credentials.refresh(Request())

# ソース追加
url = f"https://us-discoveryengine.googleapis.com/v1alpha/projects/{project}/locations/us/notebooks/{notebook_id}/sources:batchCreate"

payload = {
    "requests": [
        {
            "source": {
                "rawTextContent": {
                    "text": open("README.md").read()
                }
            }
        }
    ]
}

response = requests.post(
    url,
    headers={"Authorization": f"Bearer {credentials.token}"},
    json=payload
)
```

#### 方法2: pyragify + 手動アップロード（個人版向け）

```bash
# リポジトリをNotebookLM形式に変換
pip install pyragify
pyragify --repo-path . --output-dir ./notebooklm_sources

# 生成されたファイルをNotebookLMに手動アップロード
```

### 4.3 高度な使い方

#### n8nを使った自動化パイプライン

```json
{
  "nodes": [
    {
      "name": "GitHub Webhook",
      "type": "n8n-nodes-base.webhook",
      "parameters": {
        "path": "github-push"
      }
    },
    {
      "name": "Fetch Repository",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "url": "https://api.github.com/repos/{{$json.repository.full_name}}/contents"
      }
    },
    {
      "name": "Transform Content",
      "type": "n8n-nodes-base.code",
      "parameters": {
        "jsCode": "// コンテンツをNotebookLM形式に変換"
      }
    },
    {
      "name": "Update NotebookLM",
      "type": "n8n-nodes-base.httpRequest",
      "parameters": {
        "method": "POST",
        "url": "https://us-discoveryengine.googleapis.com/..."
      }
    }
  ]
}
```

### 4.4 ベストプラクティス

- **差分同期**: 全ファイルではなく変更ファイルのみを同期してAPI呼び出しを最小化
- **チャンキング**: 大きなファイルはpyragify等で適切にチャンク分割（500,000語/ソース制限）
- **バッチ処理**: `batchCreate`を使用して複数ファイルを一括追加
- **エラーハンドリング**: API制限（Alpha版）を考慮したリトライロジックの実装

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: GCS経由の同期（Enterprise）

**状況**: 大規模リポジトリの継続的な同期が必要

**実装**:
```yaml
# GitHub Actions
- name: Sync to GCS
  run: gsutil -m rsync -d -r ./docs gs://bucket/docs

- name: Trigger Data Store refresh
  run: |
    curl -X POST "https://discoveryengine.googleapis.com/v1alpha/.../dataStores:import"
```

**利点**: ファイル単位の引用が可能、スケーラブル

#### パターン2: Webhook + 中間サーバー

**状況**: 個人版でも自動化したい

**実装**:
- GitHub Webhookをカスタムサーバーで受信
- Playwrightでブラウザ自動化
- NotebookLM UIを操作してソースを更新

**利点**: Enterprise契約不要

### 5.2 アンチパターン

#### アンチパターン1: 全ファイル毎回同期

**問題**: API呼び出し回数が膨大になり、コスト増加とレート制限に抵触

**代替案**: 差分検出を実装し、変更ファイルのみを同期

#### アンチパターン2: 巨大ファイルの直接アップロード

**問題**: 500,000語制限に抵触、処理効率が低下

**代替案**: pyragifyでセマンティックチャンキングを実施

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| 操作 | 推定時間 | 備考 |
|------|----------|------|
| ソース追加（1ファイル） | 数秒 | ファイルサイズ依存 |
| バッチ追加（50ファイル） | 30秒〜1分 | 並列処理される |
| Data Store更新 | 数分 | 非同期処理 |

### 6.2 最適化テクニック

- **並列アップロード**: `gsutil -m`オプションで並列転送
- **増分同期**: `gsutil rsync`で差分のみ転送
- **キャッシング**: 変更検出をGitのdiff情報で効率化

### 6.3 スケーラビリティ

**ソース数制限**:
- 個人版: 50ソース/ノートブック
- Plus版: 300ソース/ノートブック
- Enterprise版: 300ソース/ノートブック + カスタム制限

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| 制限 | 詳細 |
|------|------|
| API提供 | Enterprise版のみ（個人版はAPIなし） |
| 自動同期 | Google Driveファイルでも手動同期が必要 |
| ファイルサイズ | 200MB/ファイル、500,000語/ソース |
| APIステータス | Alpha版（機能が予告なく変更される可能性） |
| 同期方式 | 差分更新なし、削除→再追加が必要 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| ソースが更新されない | 静的スナップショット方式 | 削除→再追加、またはAPI経由で更新 |
| API認証エラー | 権限不足 | IAMロールの確認、gdrive-access有効化 |
| ファイルが大きすぎる | 500K語制限 | pyragifyでチャンキング |
| 引用が不正確 | 単一ファイル連結方式 | フォルダ同期方式を使用 |

### 7.3 セキュリティ考慮事項

- **認証情報管理**: サービスアカウントキーはGitHub Secretsで管理
- **アクセス制御**: 最小権限の原則（必要なIAMロールのみ付与）
- **データ保護**: Enterprise版はVPC-SC対応、個人版は非対応
- **監査ログ**: Cloud Audit Logsでアクセス履歴を記録

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| storage-notebooklm-sync | GitHub Action for Enterprise | [GitHub](https://github.com/autheet/storage-notebooklm-sync) |
| pyragify | リポジトリ→NotebookLM形式変換 | [GitHub](https://github.com/ThomasBury/pyragify) |
| notebooklm_source_automation | Playwrightブラウザ自動化 | [GitHub](https://github.com/DataNath/notebooklm_source_automation) |
| nblm-rs | 非公式Rust CLI/Python SDK | [GitHub](https://github.com/K-dash/nblm-rs) |
| notebooklm-easy-use | 一括Drive同期ツール | [GitHub](https://github.com/greenzorro/notebooklm-easy-use) |

### 8.2 代替技術との比較

| 製品 | API | Git連携 | セルフホスト | コスト |
|------|-----|---------|--------------|--------|
| NotebookLM (個人) | なし | 不可 | 不可 | 無料〜$19.99/月 |
| NotebookLM Enterprise | あり | 可能 | 不可 | $9/ライセンス/月 |
| SurfSense | あり | 直接対応 | 可能 | 無料（OSS） |
| Open Notebook | あり | REST API経由 | 可能 | 無料（OSS） |
| InsightsLM | あり | n8n経由 | 可能 | 無料（OSS） |

### 8.3 統合・連携

**n8n連携**: Webhook + HTTPリクエストノードでNotebookLM APIを呼び出し
**Slack連携**: 同期完了通知をSlackに送信
**Notion連携**: NotebookLMの出力をNotionに自動エクスポート

---

## 9. 今後の展望

### 9.1 ロードマップ

Googleは2025年にNotebookLM Enterprise APIをリリースし、継続的に機能拡張中：

- **2025年3月**: Mind Map、出力言語選択機能追加
- **2025年8月**: 教育機関向け展開
- **進行中**: Deep Research機能のAPI対応（未確認）

公式なGit連携機能のロードマップは未発表。

### 9.2 コミュニティ動向

- **需要の高さ**: Google AI Forumで複数のAPI要望スレッドが存在
- **サードパーティ開発**: storage-notebooklm-sync等のOSSプロジェクトが活発
- **代替ソリューション**: SurfSense等のOSS代替がGit連携を先行実装

---

## 10. まとめと推奨事項

### 10.1 総評

**結論**: NotebookLMへのGitリポジトリ自動同期は**技術的に可能だが、現時点ではEnterprise版必須**。

| 評価項目 | 判定 |
|----------|------|
| 公式サポート | Enterprise版のみ |
| 実現難易度 | 中〜高（個人版は高） |
| コスト | Enterprise: $9/月〜、個人版回避策: 開発コスト |
| 将来性 | Google APIの拡張に期待 |

### 10.2 推奨される使用シーン

**Enterprise版を選ぶべきケース**:
- チームでの継続的な利用
- CI/CDパイプラインへの組み込みが必要
- セキュリティ要件が厳しい（VPC-SC必須）

**OSS代替を選ぶべきケース**:
- コスト重視
- データの完全なコントロールが必要
- 高度なカスタマイズが必要

**個人版で妥協するケース**:
- 頻度の低い手動同期で十分
- 小規模なドキュメントセット

### 10.3 次のステップ

1. **要件の明確化**: 同期頻度、ソース数、セキュリティ要件を整理
2. **Enterprise版の評価**: 14日間無料トライアル（5,000ライセンス）を活用
3. **OSS代替の検討**: SurfSenseやOpen Notebookを試用
4. **PoC実装**: storage-notebooklm-syncまたはカスタムGitHub Actionsで検証

---

## 参考リソース

### 公式リソース

- [NotebookLM 公式サイト](https://notebooklm.google/)
- [NotebookLM Enterprise ドキュメント](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/overview)
- [NotebookLM Enterprise API - Notebooks](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks)
- [NotebookLM Enterprise API - Sources](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks-sources)
- [NotebookLM ヘルプセンター](https://support.google.com/notebooklm/)

### 学習リソース

- [NotebookLM + n8n 連携ガイド](https://scalevise.com/resources/notebooklm-with-n8n/)
- [NotebookLM と GitHub の統合（Medium）](https://medium.com/@kombib/notebooklm-and-github-code-and-knowledge-synergy-that-can-transform-your-development-cycle-a0f8bfe916d0)

---

## Sources

- [NotebookLM Enterprise API Documentation](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks)
- [NotebookLM Enterprise Sources API](https://docs.cloud.google.com/gemini/enterprise/notebooklm-enterprise/docs/api-notebooks-sources)
- [storage-notebooklm-sync GitHub Action](https://github.com/autheet/storage-notebooklm-sync)
- [pyragify - Repository to NotebookLM converter](https://github.com/ThomasBury/pyragify)
- [notebooklm_source_automation - Playwright automation](https://github.com/DataNath/notebooklm_source_automation)
- [NotebookLM + n8n Integration Guide](https://scalevise.com/resources/notebooklm-with-n8n/)
- [NotebookLM Pricing Plans](https://notebooklm.google/plans)
- [Google NotebookLM 2025 Updates](https://automatetodominate.ai/blog/google-notebooklm-2025-updates-complete-guide)
- [SurfSense - Open Source Alternative](https://github.com/Decentralised-AI/SurfSense-Open-Source-Alternative-to-NotebookLM)
- [Open Notebook - OSS Implementation](https://github.com/lfnovo/open-notebook)
- [InsightsLM - Self-hosted Alternative](https://github.com/theaiautomators/insights-lm-public)
- [NotebookLM Source Refresh Guide](https://techcoachjuarez.com/2025/08/18/streamline-your-workflow-with-notebooklms-source-refresh/)
- [NotebookLM Help - Add Sources](https://support.google.com/notebooklm/answer/16215270)
- [nblm-rs - Unofficial Rust CLI](https://github.com/K-dash/nblm-rs)
