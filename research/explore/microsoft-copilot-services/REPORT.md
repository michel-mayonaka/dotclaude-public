---
prompt: "copilotのサービス群について一通り知りたい"
date: 2026-01-18 22:20
skill: research/explore
skill_version: v1.1.0
skill_hash: 9a194eb
model: claude-opus-4-5-20251101
tags:
  - ai-tools/microsoft-copilot
  - ai-tools/github-copilot
hearing: []
---

# Microsoft Copilot サービス群 概要調査レポート

## エグゼクティブサマリー

**Microsoft Copilot** は、Microsoft の各製品・サービスに組み込まれた生成AIアシスタントのポートフォリオ。開発者向け（GitHub Copilot）、ビジネス向け（Microsoft 365 Copilot）、セキュリティ向け（Security Copilot）など、用途に応じた複数のサービスが提供されている。

**主要データ**:
- Fortune 500 の 90% 以上が Microsoft 365 Copilot を使用
- 2025年12月に GPT-5.2 が Microsoft 365 Copilot に導入
- OpenAI、Anthropic、Google Gemini のマルチモデル構成

---

## 1. Copilot サービス全体像

### 1.1 サービス分類

```
Microsoft Copilot ファミリー
├── 個人向け
│   ├── Microsoft Copilot（無料）
│   ├── Copilot Pro / Microsoft 365 Premium
│   └── GitHub Copilot Free / Pro / Pro+
├── ビジネス向け
│   ├── Microsoft 365 Copilot
│   ├── Copilot Chat（M365付属）
│   ├── GitHub Copilot Business / Enterprise
│   └── Copilot for Service / Sales
└── プラットフォーム
    ├── Copilot Studio（エージェント構築）
    ├── Security Copilot
    └── Windows Copilot
```

### 1.2 各Copilotの位置づけ

| Copilot | 対象 | 主な用途 |
|---------|------|----------|
| Microsoft Copilot | 一般消費者 | Web検索、チャット、画像生成 |
| Copilot Pro | 個人（有料） | M365アプリでのAI機能 |
| Microsoft 365 Copilot | 企業 | Word/Excel/Teams等でのAI支援 |
| GitHub Copilot | 開発者 | コード補完、チャット、エージェント |
| Security Copilot | セキュリティチーム | 脅威分析、インシデント対応 |
| Copilot Studio | ビルダー | カスタムエージェント構築 |

---

## 2. 個人向け Copilot

### 2.1 Microsoft Copilot（無料）

| 項目 | 内容 |
|------|------|
| 料金 | 無料 |
| 機能 | Web検索、チャット、画像生成（15ブースト/日） |
| プラットフォーム | Web、Windows、macOS（2025年2月〜）、モバイル |
| 特徴 | 2025年10月に「Mico」アシスタントキャラクター導入 |

### 2.2 Copilot Pro / Microsoft 365 Premium

| 項目 | Copilot Pro | Microsoft 365 Premium |
|------|-------------|----------------------|
| 料金 | ¥3,200/月 | ¥3,200/月（年払い¥32,000） |
| 位置づけ | 従来プラン | 2025年10月〜の新プラン |
| AI機能 | GPT-4 Turbo優先アクセス | 同左 + Copilot Agents |
| 画像生成 | 100ブースト/日 | 100ブースト/日 |
| Office連携 | M365 Personal/Family必須 | M365アプリ内包 |
| 制限 | AIクレジット無制限 | AIクレジット無制限 |

---

## 3. GitHub Copilot

### 3.1 プラン比較

| プラン | 料金 | 対象 | 主な機能 |
|--------|------|------|----------|
| **Free** | $0 | 個人 | 限定的なコード補完 |
| **Pro** | $10/月 | 個人 | 無制限補完、プレミアムモデル、Coding Agent |
| **Pro+** | 要確認 | 個人 | 全モデルアクセス、追加プレミアムリクエスト |
| **Business** | $19/ユーザー/月 | チーム | 組織管理、監査ログ、IP補償 |
| **Enterprise** | $39/ユーザー/月 | 大企業 | コードベースインデックス、カスタムモデル |

※ 学生・教師・OSSメンテナーは Pro が無料

### 3.2 主要機能

- **コード補完**: エディタ内でリアルタイムに候補を提示
- **Copilot Chat**: 自然言語でコードについて質問
- **Copilot Coding Agent**: 自律的にタスクを実行
- **マルチLLMルーティング**: タスクに応じて最適なモデルを選択

### 3.3 対応環境

- VS Code
- Visual Studio
- JetBrains IDE
- Vim / Neovim
- Azure Data Studio
- Xcode（一部）

---

## 4. Microsoft 365 Copilot（企業向け）

### 4.1 概要

Microsoft 365 アプリ（Word、Excel、PowerPoint、Outlook、Teams）に統合されたAIアシスタント。Microsoft Graph と連携し、組織のデータを活用した支援を提供。

### 4.2 料金

| プラン | 料金 | 備考 |
|--------|------|------|
| Microsoft 365 Copilot | $30/ユーザー/月 | 年間契約必須 |
| Copilot Chat | M365に付属（無料） | 限定機能 |

### 4.3 主な機能

| アプリ | Copilot でできること |
|--------|---------------------|
| **Word** | 文書作成、要約、リライト |
| **Excel** | データ分析、数式生成、グラフ作成 |
| **PowerPoint** | スライド自動生成、デザイン提案 |
| **Outlook** | メール要約、返信下書き |
| **Teams** | 会議要約、アクションアイテム抽出 |

### 4.4 最新アップデート（2025年）

- **GPT-5.2 導入**（2025年12月）: コード生成・多言語能力向上
- **GPT-5 デフォルト化予定**: リアルタイムルーターで最適モデル選択
- **Anthropic モデル追加**: マルチベンダー対応
- **Work IQ メモリ機能**: 会話からの記憶で文脈を保持

---

## 5. Copilot for Service / Sales

### 5.1 Copilot for Service

| 項目 | 内容 |
|------|------|
| 対象 | カスタマーサービス担当者 |
| 連携CRM | Salesforce、ServiceNow、Dynamics 365 |
| 機能 | ワークフロー自動化、ナレッジ検索、回答提案 |

### 5.2 Copilot for Sales

| 項目 | 内容 |
|------|------|
| 対象 | 営業担当者 |
| 連携 | Dynamics 365 Sales、Salesforce |
| 機能 | 商談サマリー、メール下書き、CRM更新 |

---

## 6. Security Copilot

### 6.1 概要

セキュリティチーム向けのAIアシスタント。脅威分析、インシデント対応、セキュリティ運用を支援。

### 6.2 料金・提供形態

| 項目 | 内容 |
|------|------|
| 単体購入 | Security Compute Units (SCU) ベース |
| M365 E5 付属 | 400 SCU/1,000ユーザー（最大10,000 SCU/月） |
| 利用開始 | 2025年11月18日〜順次 |

### 6.3 連携製品

- Microsoft Defender
- Microsoft Entra（ID管理）
- Microsoft Intune（デバイス管理）
- Microsoft Purview（コンプライアンス）

### 6.4 2025年発表の新エージェント

Ignite 2025 で12の新エージェントを発表：
- 脅威検出エージェント
- インシデント対応エージェント
- コンプライアンス監視エージェント など

---

## 7. Copilot Studio

### 7.1 概要

ローコード/ノーコードでカスタムAIエージェントを構築できるプラットフォーム。

### 7.2 主な機能

- **エージェント構築**: ビジュアルエディタでロジック設計
- **データ接続**: 外部データソースとの連携
- **M365統合**: Microsoft 365 Copilot へのカスタムエージェント追加
- **MCP サーバー**: 会議スケジュール、ドキュメント生成、メール送信などを自動化

### 7.3 Agent 365

2025年発表の新機能。エンタープライズエージェントの統合管理プレーン。
- ガバナンス・ポリシー管理の一元化
- 監査・コンプライアンス対応
- Windows 365 for Agents（パブリックプレビュー）

---

## 8. Windows Copilot

### 8.1 概要

Windows に統合されたCopilot。タスクバーから即座にアクセス可能。

### 8.2 機能

- アプリ・ファイル・設定の検索
- 音声/テキストでの操作
- エージェント（Researcher等）の起動・管理
- Microsoft 365 Copilot との連携

---

## 9. 料金まとめ

### 個人向け

| サービス | 料金 |
|----------|------|
| Microsoft Copilot | 無料 |
| Copilot Pro | ¥3,200/月 |
| Microsoft 365 Premium | ¥3,200/月 |
| GitHub Copilot Free | 無料 |
| GitHub Copilot Pro | $10/月 |

### ビジネス向け

| サービス | 料金 |
|----------|------|
| Microsoft 365 Copilot | $30/ユーザー/月 |
| GitHub Copilot Business | $19/ユーザー/月 |
| GitHub Copilot Enterprise | $39/ユーザー/月 |
| Security Copilot | SCUベース or M365 E5付属 |

---

## 10. 選び方ガイド

### 開発者

| ニーズ | 推奨 |
|--------|------|
| 無料で試したい | GitHub Copilot Free |
| 本格的に使いたい（個人） | GitHub Copilot Pro |
| チームで使いたい | GitHub Copilot Business |
| コードベース連携が必要 | GitHub Copilot Enterprise |

### ビジネスユーザー

| ニーズ | 推奨 |
|--------|------|
| 個人で Office + AI | Microsoft 365 Premium |
| 企業で Office + AI | Microsoft 365 Copilot |
| カスタムエージェント | Copilot Studio |
| セキュリティ強化 | Security Copilot |

---

## Sources

- [Microsoft 365 Copilot プラン](https://www.microsoft.com/ja-jp/microsoft-365-copilot/pricing)
- [GitHub Copilot プラン](https://github.com/features/copilot/plans)
- [Microsoft Copilot - Wikipedia](https://en.wikipedia.org/wiki/Microsoft_Copilot)
- [Decide which Copilot is right for you | Microsoft Learn](https://learn.microsoft.com/en-us/copilot/microsoft-365/which-copilot-for-your-organization)
- [All Copilot models available in 2025 | Data Studios](https://www.datastudios.org/post/all-copilot-models-available-in-2025-full-list-for-web-app-microsoft-365-github-studio-and-api)
- [GitHub Copilot vs Microsoft Copilot | DigitalOcean](https://www.digitalocean.com/resources/articles/github-copilot-vs-microsoft-copilot)
- [What's New in Microsoft 365 Copilot | November & December 2025](https://techcommunity.microsoft.com/blog/microsoft365copilotblog/what%E2%80%99s-new-in-microsoft-365-copilot--november--december-2025/4469738)
- [Microsoft Security Copilot](https://www.microsoft.com/en-us/security/business/ai-machine-learning/microsoft-security-copilot)
- [Security Copilot inclusion in Microsoft 365 E5 | Microsoft Learn](https://learn.microsoft.com/en-us/copilot/security/security-copilot-inclusion)
- [What's New in Copilot Studio: November 2025](https://www.microsoft.com/en-us/microsoft-copilot/blog/copilot-studio/whats-new-in-microsoft-copilot-studio-november-2025/)
- [GitHub Copilotの料金プラン一覧 | AI総合研究所](https://www.ai-souken.com/article/what-is-github-copilot-pricing)
- [Copilot Pro徹底解説 2025最新版 | fullfront](https://fullfront.co.jp/blog/generative-ai/copilot/copilot-pro-2025-features-pricing/)
