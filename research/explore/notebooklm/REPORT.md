---
prompt: "notebook-lmについて概要調査して"
date: 2026-01-18
skill: research/explore
skill_version: v1.1.0
skill_hash: 9a194eb
model: claude-opus-4-5-20251101
tags:
  - ai-tools/notebooklm
  - knowledge/ai-assistant
hearing: []
---

# NotebookLM 概要調査レポート

## エグゼクティブサマリー

**NotebookLM**（ノートブックエルエム）は、Googleが開発したAIリサーチアシスタント。アップロードしたドキュメントを理解し、質問応答・要約・構造化整理を行う「バーチャル研究アシスタント」として設計されている。2023年にリリースされ、2025年〜2026年にかけて大幅な機能強化が行われた。

**特徴的なポイント**:
- ソースベースの回答（ハルシネーションが起きにくい）
- 音声概要（ポッドキャスト形式）生成
- 80言語以上対応
- 無料で利用可能（Pro版は月額2,900円）

---

## 1. NotebookLM とは

### 1.1 基本概念

GoogleがGeminiモデルを活用して開発した「パーソナルナレッジアシスタント」。自分がアップロードした資料のみを情報源として、AIが要約・質問応答・構造化整理を行う。

**一般的なAIチャットボットとの違い**:

| 項目 | NotebookLM | 一般的なAIチャット |
|------|------------|-------------------|
| 情報源 | アップロードした資料のみ | インターネット全体 |
| ハルシネーション | 起きにくい（資料にない情報は回答しない） | 起きやすい |
| 引用 | 必ず元データへのリンク付き | なし/曖昧 |
| 用途 | リサーチ・学習・資料整理 | 汎用的な質問応答 |

### 1.2 対応フォーマット

- **ドキュメント**: PDF、Word、Google Docs、Google Slides
- **メディア**: YouTube動画、音声ファイル
- **Web**: ウェブサイトURL
- **データ**: Google Sheets

### 1.3 料金プラン

| プラン | 料金 | ノートブック数 | ソース数 | 日次クエリ | 音声生成 |
|--------|------|---------------|----------|-----------|----------|
| 無料版 | 0円 | 100 | 50/ノートブック | 50回 | 3回 |
| Pro版 (Google AI Pro) | 2,900円/月 | 500 | 300/ノートブック | 500回 | 20回 |
| Enterprise | $9/ライセンス/月 | カスタム | カスタム | カスタム | カスタム |

---

## 2. 主要機能

### 2.1 ソースベースAIチャット

アップロードした資料に基づいて質問に回答。全ての回答に**引用リンク**が付くため、情報の出典を確認できる。

```
ユーザー: この契約書の解約条件を教えて
NotebookLM: 契約書によると、解約は30日前の書面通知が必要です。[1]
            [1] 契約書.pdf 第5条
```

### 2.2 Audio Overview（音声概要）

**2025年4月に日本語対応**。資料の内容を2人のAIホストによるポッドキャスト形式の会話に変換。

**形式オプション**:
- **Standard**: 標準的な会話形式
- **Brief**: 単一ホストによる短い要約
- **Debate**: 異なる視点からの議論形式

**ユースケース**: 通勤中の学習、スキマ時間の活用

### 2.3 Video Overviews（動画解説）

**2025年8月に80言語対応**。ノートブックの内容を動画プレゼンテーション形式で提供。

### 2.4 コンテンツ生成

| 生成物 | 説明 |
|--------|------|
| Study Guide | 学習ガイド |
| Briefing Doc | ブリーフィング資料 |
| FAQ | よくある質問 |
| Timeline | タイムライン |
| Mind Map | マインドマップ |
| Flashcards | フラッシュカード |
| Quiz | クイズ |
| Infographics | インフォグラフィック（2025年11月〜） |
| Slide Deck | スライドデッキ（2025年11月〜） |

### 2.5 Deep Research

**2025年11月に追加**。複雑なオンライン調査を自動化し、AIが専門の研究者のように詳細なレポートを作成。

---

## 3. 活用事例

### 3.1 ビジネス活用

#### 議事録・会議管理
- 長時間の会議録をアップロード
- 決定事項・担当者・期限・未決タスクを自動整理
- 過去の会議内容を横断検索

#### 企業調査・市場分析
- IR資料・Webサイトをアップロードして企業分析
- 競合他社の比較レポート作成
- 市場調査の資料整理

#### 社内ナレッジ管理
- マニュアル・規定集を統合
- 必要な情報を瞬時に検索
- FAQ自動生成

### 3.2 学習活用

#### 資格試験対策
- 学習資料をアップロード
- 学習ガイド・フラッシュカード自動生成
- 弱点を特定して重点学習

#### 論文・文献調査
- 英語論文を日本語で要約
- 複数論文の横断分析
- 引用付きレポート作成

#### YouTube動画学習
- 2時間の講演動画を30分で要約確認
- 重要ポイントの抽出
- 動画内容への質問応答

### 3.3 コンテンツ制作

- 取材メモから記事構成案を作成
- ブログ記事の骨子生成
- ポッドキャスト台本の作成

---

## 4. 最新アップデート（2025年〜2026年）

| 時期 | アップデート内容 |
|------|------------------|
| 2025年1月 | Google Workspace コアサービスに追加 |
| 2025年2月 | Google Workspace で利用可能に |
| 2025年3月 | Mind Map、出力言語選択機能 |
| 2025年4月 | Audio Overview 日本語対応（50言語） |
| 2025年8月 | Video Overviews 80言語対応 |
| 2025年11月 | Deep Research、Infographics、Slide Deck |
| 2025年12月 | Gemini 3 モデル、データテーブル機能、Geminiアプリ連携 |
| 2025年12月 | チャット履歴機能（モバイル/Web） |
| 2026年（予定） | モバイル版 Gemini連携 |

---

## 5. 制限事項・注意点

### 5.1 機能的制限

| 制限項目 | 無料版 | Pro版 |
|----------|--------|-------|
| ソース当たり文字数 | 50万語 | 50万語 |
| ファイルサイズ | 200MB | 200MB |
| 1日のクエリ数 | 50回 | 500回 |

### 5.2 セキュリティ・プライバシー

- **プライバシー**: アップロードしたソースは共有しない限りプライベート
- **学習**: Googleはアップロードデータでモデルを訓練しない
- **注意**: 機密情報・個人情報のアップロードは社内規定を確認

### 5.3 できないこと

- リアルタイムのWeb検索（ソースベースのみ）
- アップロードした資料外の情報への回答
- 自動同期（Google Driveファイルも手動同期が必要）

---

## 6. 始め方

1. [notebooklm.google.com](https://notebooklm.google.com) にアクセス
2. Googleアカウントでログイン
3. 「新しいノートブック」をクリック
4. PDF・Word・URLなどをドラッグ&ドロップ
5. AIに質問開始

**対応ブラウザ**: Chrome、Firefox、Safari、Edge
**対応地域**: 180以上の国・地域（Geminiアプリ提供地域）

---

## 7. 関連リソース

### 公式リンク
- [NotebookLM 公式サイト](https://notebooklm.google.com)
- [NotebookLM ヘルプセンター](https://support.google.com/notebooklm/)
- [Google Workspace NotebookLM](https://workspace.google.com/products/notebooklm/)

### 関連調査
- [NotebookLM × Git リポジトリ同期 詳細調査](/research/deep-dive/notebooklm-git-sync/REPORT.md) - 本リポジトリ内の詳細調査

---

## Sources

- [NotebookLM 公式サイト](https://notebooklm.google.com)
- [Google Workspace NotebookLM](https://workspace.google.com/products/notebooklm/)
- [NotebookLM ヘルプセンター](https://support.google.com/notebooklm/answer/16164461)
- [NotebookLM完全ガイド | AI総合研究所](https://www.ai-souken.com/article/what-is-notebooklm)
- [NotebookLMとは？Google新AIノートの全貌を解説 | 侍エンジニア](https://generative-ai.sejuku.net/blog/17224/)
- [NotebookLM完全マニュアル 2025年版 | Zenn](https://zenn.dev/you_dev_zenn/articles/notebooklm-beginners-guide-2025)
- [NotebookLM 2026 Guide | Geeky Gadgets](https://www.geeky-gadgets.com/notebooklm-complete-guide-2026/)
- [NotebookLM Evolution 2023-2026 | Medium](https://medium.com/@jimmisound/the-cognitive-engine-a-comprehensive-analysis-of-notebooklms-evolution-2023-2026-90b7a7c2df36)
- [NotebookLMの活用事例20選 | MoMo](https://momo-gpt.com/column/use-cases-of-notebooklm/)
- [NotebookLMで驚くほど生産性UPした実例 | SPENDA](https://spendacorp.com/media/notebooklm-case/)
