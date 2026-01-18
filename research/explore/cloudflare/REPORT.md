---
prompt: "cloudflareについて"
date: 2026-01-18 22:10
skill: research/explore
skill_version: v1.1.0
skill_hash: 9a194eb
model: claude-opus-4-5-20251101
tags:
  - infra/cloudflare
  - infra/cdn
hearing: []
---

# Cloudflare 概要調査レポート

## エグゼクティブサマリー

**Cloudflare**（クラウドフレア）は、Webサイトやアプリケーションの「表示速度」と「セキュリティ」を同時に強化するプラットフォーム。CDN、DNS、DDoS対策、WAF、サーバーレス実行環境など幅広いサービスを提供し、世界330ヵ所以上のデータセンターを持つグローバルネットワークを活用している。

**主要データ**:
- 世界のWebサイトの約21%で使用（2026年1月時点）
- 330+ のグローバルデータセンター
- 世界人口の95%に50ms以内でコンテンツ配信可能
- 無料プランから利用可能

---

## 1. Cloudflare とは

### 1.1 基本概念

Cloudflareは、Webサイトとユーザーの間に入る**リバースプロキシ**として機能する。DNSを切り替えるだけで、URLを変更せずにCDN・セキュリティ機能を利用できる。

```
[ユーザー] → [Cloudflare Edge] → [オリジンサーバー]
                  ↓
            ・キャッシュ配信
            ・DDoS対策
            ・WAF
            ・SSL終端
```

### 1.2 主な特徴

| 特徴 | 説明 |
|------|------|
| グローバルネットワーク | 330+ データセンターで世界中に分散 |
| リバースプロキシ方式 | DNS切り替えだけで導入可能 |
| 無料プランあり | 個人サイトから大規模サービスまで対応 |
| オールインワン | CDN、DNS、セキュリティ、サーバーレスを統合 |

---

## 2. 主要サービス・製品

### 2.1 コア機能

#### CDN (Content Delivery Network)
- ユーザーに最も近いエッジサーバーからコンテンツを配信
- 静的・動的コンテンツの両方を最適化
- データ転送量に追加料金なし（全プラン共通）

#### DNS
- 高速・高信頼なDNSサービス
- 1.1.1.1 パブリックDNSリゾルバを提供
- DNSSEC対応

#### DDoS 対策
- 大量アクセス攻撃をリアルタイムで検知・遮断
- 2025年8月に11.5 Tbps の史上最大DDoS攻撃をブロック
- 全プランで基本的なDDoS対策を提供

#### WAF (Web Application Firewall)
- SQLインジェクション、XSSなどの攻撃を防御
- マネージドルールセットを提供
- Pro プラン以上で利用可能

#### SSL/TLS
- 無料SSL証明書（Universal SSL）
- 自動更新
- フルエンドツーエンド暗号化

### 2.2 開発者向けプラットフォーム

#### Workers
- エッジで動作するサーバーレス実行環境
- JavaScript、Rust、C、C++ に対応
- グローバルに自動デプロイ

#### Pages
- JAMstack / 静的サイトホスティング
- Git連携で自動デプロイ
- プレビュー環境を自動生成

#### R2
- S3互換オブジェクトストレージ
- エグレス料金なし
- Workers と連携可能

#### D1
- サーバーレスSQLデータベース
- SQLite互換
- エッジでのデータアクセス

#### KV
- グローバル分散キーバリューストア
- 低レイテンシ
- Workers と連携

### 2.3 セキュリティ製品

| 製品 | 説明 |
|------|------|
| Zero Trust | ゼロトラストネットワークアクセス |
| Access | アプリケーションへのアクセス制御 |
| Gateway | セキュアWebゲートウェイ |
| Bot Management | ボット検出・管理 |

---

## 3. 料金プラン

### 3.1 アプリケーションサービス

| プラン | 料金 | 主な機能 |
|--------|------|----------|
| **Free** | $0/月 | CDN、基本DDoS対策、Universal SSL |
| **Pro** | $20/月（年払い） | WAF、画像最適化、キャッシュルール詳細設定 |
| **Business** | $200/月（年払い） | カスタムSSL、優先サポート、CNAMEセットアップ |
| **Enterprise** | カスタム | SLA保証、専任マネージャー、24/365サポート |

※月払いの場合: Pro $25/月、Business $250/月

### 3.2 開発者プラットフォーム（Workers & Pages）

| プラン | 料金 | リクエスト | CPU時間 |
|--------|------|-----------|---------|
| Free | $0/月 | 10万/日 | 10ms/リクエスト |
| Paid | $5/月〜 | 1,000万/月（追加: $0.30/100万） | 30s/リクエスト |

### 3.3 主なアドオン

| アドオン | 料金 |
|----------|------|
| Argo Smart Routing | $5/月〜 |
| 負荷分散 | $5/月〜（オリジン2台まで） |
| Cloudflare Images | $5/月（10万画像まで） |

---

## 4. 活用事例・ユースケース

### 4.1 代表的なユースケース

#### 高トラフィックサイト
- ニュースサイト、ECサイト
- 突発的なアクセス増への対応
- オリジンサーバーの負荷軽減

#### グローバル配信
- 海外ユーザー向けSaaS
- 日本から海外展開する場合のコスト削減
- 低レイテンシでのコンテンツ配信

#### セキュリティ強化
- SSL証明書の自動管理
- DDoS攻撃からの保護
- WAFによる脆弱性対策

#### サーバーレスアプリ
- Workers によるAPIバックエンド
- エッジでの動的コンテンツ生成
- A/Bテスト、パーソナライゼーション

### 4.2 導入事例

#### ライオン株式会社
- グループWebサイト全体にCloudflareを導入
- 最大90%のトラフィック削減
- 回線コスト削減とセキュリティガバナンス強化を実現

#### NOT A HOTEL
- アクセス増加に伴う負荷対策として導入
- Freeプランから開始し、プロダクト開発でも活用拡大

---

## 5. 最新動向（2025年〜2026年）

### 2025年

| 時期 | 内容 |
|------|------|
| 3月 | **AI Labyrinth** 発表 - AIスクレイピングボットに偽コンテンツを提供 |
| 3月 | **Cloudforce One** 脅威イベントプラットフォーム発表 |
| 8月 | **11.5 Tbps** の史上最大DDoS攻撃をブロック |
| 11月 | **Replicate** を買収（MLモデル実行プラットフォーム） |

### 2026年

| 時期 | 内容 |
|------|------|
| 1月 | **Human Native** を買収（AIデータマーケットプレイス） |

---

## 6. メリット・デメリット

### メリット

- **導入が簡単**: DNS切り替えだけで利用開始
- **無料プランが充実**: 個人サイトなら無料で十分
- **オールインワン**: CDN、セキュリティ、サーバーレスを統合
- **グローバル対応**: 世界330+拠点で低レイテンシ配信
- **データ転送量無料**: CDNの帯域に追加料金なし

### デメリット

- **中間者となる**: 全トラフィックがCloudflareを経由
- **障害時の影響**: Cloudflare障害時はサイト全体に影響
- **高度な機能は有料**: WAFなどはProプラン以上
- **設定の複雑さ**: 機能が多く、最適化には知識が必要

---

## 7. 始め方

1. [cloudflare.com](https://www.cloudflare.com) でアカウント作成
2. ドメインを追加
3. DNSレコードをインポート
4. ネームサーバーをCloudflareに変更
5. SSL/TLS設定を確認
6. 必要に応じてキャッシュ・セキュリティ設定を調整

---

## Sources

- [Cloudflare 公式サイト](https://www.cloudflare.com/)
- [Cloudflare 料金プラン](https://www.cloudflare.com/ja-jp/plans/)
- [Cloudflare CDN](https://www.cloudflare.com/application-services/products/cdn/)
- [Workers & Pages Pricing](https://www.cloudflare.com/plans/developer-platform/)
- [Cloudflare - Wikipedia](https://en.wikipedia.org/wiki/Cloudflare)
- [Cloudflareとは？機能や料金、導入の注意点 | GMOサイバーセキュリティ](https://gmo-cybersecurity.com/column/security-measures/waf/about-cloudflare/)
- [Cloudflareの料金を徹底解説 | Wise](https://wise.com/jp/blog/cloudflare-pricing)
- [Cloudflareの導入事例](https://www.cloudflare.com/ja-jp/case-studies/)
- [ライオン株式会社 Cloudflare導入事例 | MKI](https://www.mki.co.jp/solution/case/lion_cloudflare.html)
- [なぜCloudflareを選択？12社の選定背景 | Findy Tools](https://findy-tools.io/articles/cloudflare/32)
