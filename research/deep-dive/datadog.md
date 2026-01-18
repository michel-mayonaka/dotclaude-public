---
prompt: ""
date: 2025-01-15 00:00
skill: unknown
skill_hash: ""
tags:
  - infra/monitoring
  - infra/datadog
hearing: []
---

# Datadog 詳細調査レポート

調査日: 2025-01-15

## 概要

Datadogは2010年にアメリカで設立されたDatadog社が提供するSaaS型のシステム監視サービス。2019年に日本法人も設立。クラウドネイティブなITインフラ・アプリケーションの観測、可視化、分析、保護を一元的に行えるプラットフォーム。

**現在の3本柱:**
1. 統合型オブザーバビリティ
2. セキュリティ
3. AI自動化

2025年のGartner Magic Quadrant™ for Observability PlatformsでLeaderに認定されている。

---

## アーキテクチャ

### Datadog Agent

監視対象のホストに配置するソフトウェア。APIキーを使ってイベントやメトリクスをDatadogに送信する。

**主要コンポーネント:**

| コンポーネント | 役割 |
|---------------|------|
| Collector | チェックを実行し、メトリクスを収集（15秒間隔） |
| Forwarder | HTTPSでDatadogにペイロードを送信。メモリ内でバッファリング |
| APM Agent | トレースを収集（デフォルトで有効） |
| Process Agent | ライブプロセス情報を収集 |
| DogStatsD | ローカルメトリクスを集約 |

**リソース使用量:**
- CPU: 平均約0.08%
- ディスク: 約880MB〜1.3GB
- メトリクスは1秒解像度で保存、ホストメトリクスは15秒間隔でサンプリング

### Kubernetes Cluster Agent

Kubernetes環境向けの専用コンポーネント。API serverとノードベースAgentの間のプロキシとして機能し、クラスタレベルのデータを一元収集・キャッシュすることでAPI serverへの負荷を軽減。

---

## 主要機能

### 1. インフラストラクチャ監視

- サーバー、Kubernetes、コンテナ、マイクロサービス、サーバーレス関数など多様な環境を統合監視
- マルチクラウド、ハイブリッド、オンプレミス環境全体の可視化
- GPU監視（Coreweave、Lambda Labs等のGPU-as-a-Serviceにも対応）
- 構成変更の追跡、タグ管理、セキュリティポスチャの継続的チェック

### 2. APM（Application Performance Monitoring）

- AIを活用したコードレベルの分散トレーシング
- ブラウザ/モバイルアプリケーションからバックエンドサービス、データベースまで追跡
- Trace Explorerでリアルタイム分析
- ログ、メトリクス、RUM、セキュリティシグナルとのシームレスな相関

**2025年の新機能:**
- **Latency Investigator**: 自動で仮説を調査し、履歴トレースと比較
- **Proactive App Recommendations**: テレメトリを分析し、問題を自動検出・修正を提案

### 3. ログ管理

- すべてのサービス、アプリケーション、プラットフォームからログを自動収集
- ログ、メトリクス、リクエストトレース間をシームレスにナビゲート

### 4. ネットワーク監視

- アプリケーション、ネットワーク、デバイス、インフラストラクチャ間の相関分析
- マルチクラウド環境全体の可視性を統一

### 5. リソース監視

- CPU稼働状況、メモリ使用率、ディスク使用状況
- CPUだけでも稼働時間、アイドル時間、IO待機時間など豊富なメトリクス

### 6. アラート・通知

- 任意のメトリクスでアラート設定
- メール、PagerDuty、Slackなど多様なチャネル対応

### 7. セキュリティ機能

- Cloud Workload Security
- Sensitive Data Scanner
- Cloud SIEM
- Application Security Monitoring

---

## 2025年の最新機能（DASH 2025）

### Bits AI SRE
自律型AIエージェント。アラート検知時に複数の仮説を立て、関連テレメトリーデータを自動分析。インシデント発生時は関係者連絡、ナレッジ提示、類似インシデント提示、事後分析レポート作成まで支援。

### LLM Observability
AIモデルの健全性を追跡。「ハルシネーション」、レイテンシー、コストパートークンを監視。

### AI Agents Console
エンタープライズスタック内のAIエージェントの動作と相互作用を監視。アクション、セキュリティ、パフォーマンス、ユーザーエンゲージメントの可視化。

---

## 料金体系

### プラン構成

| プラン | 料金（年間契約） | 料金（オンデマンド） | 主な対象 |
|--------|-----------------|---------------------|----------|
| Free | 無料 | - | 個人・小規模チーム |
| Pro | $15/host/月 | $18/host/月 | 中小規模チーム |
| Enterprise | $23/host/月 | $27/host/月 | 大規模チーム |

### 各プランの特徴

**Free:**
- 最大5ホスト
- 1日のメトリクス保持

**Pro:**
- 850以上のインテグレーション
- 15ヶ月のメトリクス保持
- 100カスタムメトリクス/host含む

**Enterprise:**
- 高度なセキュリティ
- カスタムロール
- 拡張データ保持

### 課金の注意点

- **99パーセンタイル課金**: 月間最高99パーセンタイル使用時間で課金
  - 例: 通常100ホストでも、一時的に150ホストにスケールすると149ホスト分請求される可能性
- **カスタムメトリクス超過**: $5.00/100メトリクス/月
- **年間契約で15-40%割引**

### コスト面の注意

- 全機能を使うと費用が高額化する傾向（特にログやAPM）
- 設定・習得に時間がかかる場合がある

---

## 競合比較

### Datadog vs New Relic vs Splunk

| 観点 | Datadog | New Relic | Splunk |
|------|---------|-----------|--------|
| **強み** | クラウドセキュリティ、500+インテグレーション | 使いやすさ、APM | ログ管理、セキュリティ分析 |
| **価格モデル** | ホストベース + サービス | データ取り込み量 | データボリューム |
| **エントリー価格** | ~$15/host/月 | 無料枠あり | ~$2k/年〜 |
| **学習曲線** | 中程度 | 緩やか | 急 |
| **UI/UX** | データ可視化に強い | 優れた統合・デプロイ | 複雑 |

### 選定ガイドライン

- **Datadog**: クラウドセキュリティ、広範なインテグレーション、包括的インフラ監視が必要な場合
- **New Relic**: 使いやすさ、APM、予測可能な価格を重視する場合
- **Splunk**: ログ管理、セキュリティ分析、大量データ処理が主目的の場合

---

## インテグレーション

400以上のビルトインインテグレーション：
- Kubernetes
- MySQL
- Docker
- AWS、GCP、Azure
- その他多数

---

## 注意点・考慮事項

1. **コスト予測の難しさ**: 使用量ベースの課金で費用が変動しやすい
2. **データプライバシー**: データがクラウドに送信されるため、規制のある環境では注意が必要
3. **学習コスト**: 機能が豊富なため、習熟に時間がかかる
4. **価格の複雑さ**: 機能ごとの課金で、総コストの把握が難しい

---

## Sources

- [DataDog徹底ガイド2025 - Data Driven Knowledgebase](https://blog.since2020.jp/glossary/datadog_glossary/)
- [Datadogとは何がすごい？ - Jitera](https://jitera.com/ja/insights/57068)
- [Cloud Monitoring as a Service | Datadog](https://www.datadoghq.com/)
- [Infrastructure & Application Monitoring | Datadog](https://www.datadoghq.com/product/)
- [APM | Datadog Docs](https://docs.datadoghq.com/tracing/)
- [Infrastructure Monitoring | Datadog](https://www.datadoghq.com/product/infrastructure-monitoring/)
- [DASH 2025: Guide to Datadog's newest announcements](https://www.datadoghq.com/blog/dash-2025-new-feature-roundup-keynote/)
- [Agent Architecture | Datadog Docs](https://docs.datadoghq.com/agent/architecture/)
- [Datadog Agent Wiki - GitHub](https://github.com/DataDog/dd-agent/wiki/Agent-Architecture)
- [Pricing | Datadog](https://www.datadoghq.com/pricing/)
- [Datadog Pricing Breakdown 2025 - Finout](https://www.finout.io/blog/datadog-pricing-explained)
- [Datadog Pricing Explained 2025 - CloudZero](https://www.cloudzero.com/blog/datadog-pricing/)
- [The big 3 observability tools - DEV Community](https://dev.to/argonaut/the-big-3-observability-tools-datadog-vs-new-relic-vs-splunk-2gn)
- [Datadog vs New Relic vs Splunk - Graph AI](https://www.graphapp.ai/blog/datadog-vs-new-relic-vs-splunk-comprehensive-comparison-guide)
- [New Relic vs DataDog 2025 - SigNoz](https://signoz.io/blog/datadog-vs-newrelic/)
