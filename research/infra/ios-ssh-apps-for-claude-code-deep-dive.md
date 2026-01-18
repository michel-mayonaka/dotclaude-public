---
prompt: "スマホからmacにsshしてclaudecode使うならどのアプリが候補になる？termiusは日本語が打てなくてダメだった"
date: 2026-01-17 15:30
skill: dot-research/deep-dive
skill_hash: d64dbe4
tags:
  - infra/ssh
  - claude-code/mobile
hearing: []
---

# iOS SSH アプリ for Claude Code 詳細調査レポート

## エグゼクティブサマリー

スマホからMacにSSH接続してClaude Codeを使用する場合、**日本語入力の完全対応**が最重要課題となる。Termiusは日本語変換時にspace キーで確定されてしまう既知の問題がある。調査の結果、**NeoServer**、**Blink Shell**、**Prompt 3**、**La Terminal**の4つが有力候補として浮上した。特にNeoServerは日本語入力に最適化されており、Blink ShellはIMEモードとMosh対応で安定した接続を提供する。

---

## 1. 基本概念

### 1.1 定義と背景

Claude CodeをiOSデバイスからリモート利用するには、以下のコンポーネントが必要：

1. **SSH クライアント**: MacへのセキュアなリモートアクセスするためのiOSアプリ
2. **ネットワーク接続**: 直接SSH または Tailscale等のVPN経由
3. **セッション管理**: tmux/screen による永続的セッション
4. **ターミナルエミュレーション**: xterm-256color互換の表示

### 1.2 解決する問題

| 課題 | 説明 |
|------|------|
| 日本語入力 | IME変換が正常に動作しないアプリが多い |
| 接続の安定性 | モバイル回線での切断対策（Mosh対応） |
| ターミナル互換性 | Claude Codeの色・レイアウト表示 |
| 操作性 | スマホでのキーボードショートカット対応 |

### 1.3 主要な構成要素

```
[iPhone/iPad] ──SSH/Mosh──> [Mac]
    │                         │
    ├─ SSHクライアントアプリ      ├─ macOS Remote Login
    ├─ 日本語キーボード           ├─ Claude Code CLI
    └─ Tailscale (任意)         └─ tmux (任意)
```

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

Claude Codeのリモート利用には2つのアプローチがある：

1. **SSH経由でのCLI利用**（本レポートの焦点）
2. **Claude iOS公式アプリ**（2025年10月〜、クラウドベース）

### 2.2 主要コンポーネント

#### SSHクライアント要件

| 要件 | 重要度 | 説明 |
|------|--------|------|
| xterm-256color対応 | 必須 | Claude Codeの色表示に必要 |
| UTF-8完全対応 | 必須 | 日本語の入出力 |
| IMEモード | 必須 | 多段階入力（変換前文字列の表示） |
| Mosh対応 | 推奨 | 不安定なネットワークでの接続維持 |

### 2.3 データフロー / 処理フロー

```
日本語入力フロー:
1. iOSキーボードでローマ字入力
2. iOS IMEが変換候補を表示
3. 確定文字列がSSHクライアントへ
4. クライアントがUTF-8でサーバーへ送信
5. Claude Codeが受信・表示

問題が起きるポイント:
- Step 2-3: IME変換中にspaceで確定される（Termius）
- Step 4: エンコーディング不一致（ロケール設定）
```

---

## 3. 技術的詳細

### 3.1 Termiusの日本語入力問題

Termiusで報告されている問題：
- 変換候補の表示が不安定
- spaceキー押下で未確定文字列が確定される
- 日本語入力後の編集が困難

**原因**: ロケール設定の不一致（UTF-8）

**部分的な解決策**:
```bash
# ~/.bashrc または ~/.zshrc に追加
export LANG=ja_JP.UTF-8
export LC_ALL=ja_JP.UTF-8
```

ただし、IME変換の問題は解決しない。

### 3.2 主要なAPI / インターフェース

| アプリ | ターミナルエミュレーション | 文字コード |
|--------|--------------------------|-----------|
| Blink Shell | hterm (Chromium) | UTF-8完全対応 |
| Prompt 3 | 独自 (高速) | UTF-8対応 |
| NeoServer | 独自 | UTF-8対応 |
| La Terminal | ネイティブ | UTF-8対応 |

### 3.3 設定オプション

#### Blink Shell のIME設定

Blink ShellはIMEモードを搭載：
- 中国語、日本語等の多段階入力をサポート
- Config > Keyboard で詳細設定可能

---

## 4. 実践ガイド

### 4.1 導入方法

#### Mac側の準備

```bash
# 1. Remote Loginを有効化
# システム設定 > 一般 > 共有 > リモートログイン をON

# 2. SSH鍵の設定（オプション）
ssh-keygen -t ed25519

# 3. tmuxのインストール
brew install tmux
```

#### Tailscale（オプション、推奨）

```bash
# Mac
brew install --cask tailscale
# iOSはApp Storeから

# 設定後、Tailscale IPを確認（通常 100.x.x.x）
```

### 4.2 基本的な使い方

```bash
# iOSアプリからMacに接続
ssh username@mac-ip-address

# または Tailscale経由
ssh username@100.x.x.x

# tmuxでセッション開始（切断対策）
tmux new -s claude

# Claude Code起動
claude
```

### 4.3 高度な使い方

```bash
# 既存のtmuxセッションに再接続
tmux attach -t claude

# Mosh接続（Blink Shell推奨）
mosh username@mac-ip-address

# 注意: Mosh経由ではOSC 52（クリップボード共有）が動作しない
```

### 4.4 ベストプラクティス

- **tmuxを必ず使用**: 接続切断時もClaude Codeのセッションを維持
- **Tailscaleを導入**: NAT越え不要、どこからでも接続可能
- **外部キーボード使用時**: Bluetooth/Magic Keyboardで効率UP
- **ロケール設定を統一**: Mac側を `ja_JP.UTF-8` に設定

---

## 5. アプリ別詳細評価

### 5.1 NeoServer（最も日本語入力に最適化）

**概要**: 日本語IME対応を重視したSSH/SFTPクライアント

| 項目 | 評価 |
|------|------|
| 日本語入力 | ⭐⭐⭐⭐⭐ 完璧 |
| ターミナル互換性 | ⭐⭐⭐⭐ |
| Mosh対応 | ❌ なし |
| 価格 | 無料（3サーバーまで）/ $19.99（買い切り）/ $5.99/年 |

**特徴**:
- 平仮名・片仮名・漢字の入力と変換がスムーズ
- Docker/Podman管理機能内蔵
- iCloud同期対応
- macOS/iOS/iPadOS対応

**欠点**:
- Mosh非対応（不安定な回線では要注意）

---

### 5.2 Blink Shell（パワーユーザー向け）

**概要**: プロ向けのターミナルエミュレーター、Mosh対応

| 項目 | 評価 |
|------|------|
| 日本語入力 | ⭐⭐⭐⭐ IMEモード搭載 |
| ターミナル互換性 | ⭐⭐⭐⭐⭐ Chromium hterm |
| Mosh対応 | ⭐⭐⭐⭐⭐ ネイティブ |
| 価格 | $7.99〜 |

**特徴**:
- IMEモードで日本語多段階入力対応
- Moshで不安定なネットワークでも接続維持
- VS Code統合
- 高度にカスタマイズ可能
- Smart Keys（ソフトウェアキーボード拡張）

**キーボードショートカット**:
- `Cmd + T`: 新規シェル
- `Cmd + W`: シェルを閉じる
- `Cmd + Shift + [/]`: シェル切り替え

**制限**:
- OSC 52（クリップボード共有）はSSH経由のみ（Moshでは不可）

---

### 5.3 Prompt 3（バランス型）

**概要**: Panic社の老舗SSHクライアント、Mac版も付属

| 項目 | 評価 |
|------|------|
| 日本語入力 | ⭐⭐⭐⭐ 過去のバグ修正済み |
| ターミナル互換性 | ⭐⭐⭐⭐⭐ 高速 |
| Mosh対応 | ⭐⭐⭐⭐⭐ |
| 価格 | $2.99/月 / $14.99/年 / $29.99（買い切り） |

**特徴**:
- 10年以上の実績
- テキストエンジンが最大10倍高速
- GPU アクセラレーション対応
- Eternal Terminal対応
- Yubikey認証対応

**日本語関連の修正履歴**:
- Prompt 2: 日本語キーボード問題を修正
- Prompt 3: 非ASCII文字入力問題を修正
- Ctrl+Space で入力言語切り替え可能

---

### 5.4 La Terminal（ネイティブ体験）

**概要**: iOSネイティブのタッチ操作に最適化

| 項目 | 評価 |
|------|------|
| 日本語入力 | ⭐⭐⭐⭐ 国際化キーボード対応 |
| ターミナル互換性 | ⭐⭐⭐⭐ |
| Mosh対応 | 不明 |
| 価格 | 有料（要確認） |

**特徴**:
- ネイティブiOS体験
- 音声入力対応
- iCloud同期（iPhone/iPad/Vision Pro）
- iOS Shortcuts対応
- Nerd Font内蔵

---

### 5.5 Shelly（軽量・買い切り）

**概要**: PuTTYベースの軽量クライアント

| 項目 | 評価 |
|------|------|
| 日本語入力 | ⭐⭐⭐ 基本対応 |
| ターミナル互換性 | ⭐⭐⭐⭐ PuTTYエンジン |
| Mosh対応 | ❌ なし |
| 価格 | 無料（Pro版 480円買い切り） |

**特徴**:
- 軽量・シンプル
- カスタムジェスチャー対応
- screen/irssiに最適化
- Face ID/Touch ID対応（Pro版）

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| アプリ | 起動速度 | 描画速度 | メモリ使用 |
|--------|----------|----------|-----------|
| Blink Shell | 普通 | 高速 | 中 |
| Prompt 3 | 高速 | 最高速 | 中 |
| NeoServer | 高速 | 普通 | 中 |
| La Terminal | 高速 | 普通 | 低 |

### 6.2 最適化テクニック

1. **tmux/screenを使用**: セッション永続化
2. **Mosh接続**: パケットロス耐性
3. **Tailscale**: 低レイテンシVPN
4. **外部キーボード**: 効率的な入力

### 6.3 スケーラビリティ

複数サーバー管理:
- **NeoServer**: Docker/Podman管理、複数サーバースクリプト実行
- **Blink Shell**: 複数シェルタブ
- **Prompt 3**: タブ/セッション管理

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| アプリ | 制限 |
|--------|------|
| Termius | 日本語IME変換不可（spaceで確定） |
| Blink Shell | Mosh経由でOSC 52不可 |
| NeoServer | Mosh非対応 |
| Shelly | Mosh非対応 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| 日本語が文字化け | ロケール不一致 | `LANG=ja_JP.UTF-8` 設定 |
| 接続が頻繁に切れる | モバイル回線 | Mosh対応アプリ + tmux |
| 色がおかしい | TERM設定 | `TERM=xterm-256color` |
| 入力がもたつく | ネットワーク遅延 | Tailscale導入 |

### 7.3 セキュリティ考慮事項

- SSH鍵認証を推奨（パスワード認証より安全）
- Tailscaleでエンドツーエンド暗号化
- アプリ内でFace ID/Touch IDロックを設定

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| Tailscale | Mesh VPN | [tailscale.com](https://tailscale.com/) |
| tmux | ターミナルマルチプレクサ | [github.com/tmux](https://github.com/tmux/tmux) |
| Mosh | Mobile Shell | [mosh.org](https://mosh.org/) |
| Eternal Terminal | 再接続可能ターミナル | [eternalterminal.dev](https://eternalterminal.dev/) |

### 8.2 代替技術との比較

#### Claude iOS公式アプリ vs SSH接続

| 項目 | 公式アプリ | SSH接続 |
|------|-----------|---------|
| セットアップ | 簡単 | 要設定 |
| ローカルファイルアクセス | ❌ | ⭐⭐⭐⭐⭐ |
| オフライン作業 | ❌ | ❌ |
| カスタマイズ性 | 低 | 高 |
| 日本語入力 | 完璧 | アプリ依存 |

#### 専用PWAアプリ

- [claude-code-mobile-ssh](https://github.com/aiya000/claude-code-mobile-ssh): SSH経由でClaude Codeを操作するPWA

### 8.3 統合・連携

- **iOS Shortcuts**: La Terminal、NeoServerがサポート
- **Siri**: La Terminalで音声コマンド実行可能

---

## 9. 今後の展望

### 9.1 ロードマップ

- **Claude iOS公式アプリ**: 継続的な機能拡張が予想される
- **SSH アプリ各社**: 日本語入力対応の改善が進行中

### 9.2 コミュニティ動向

- Termiusの日本語問題は長期間未解決
- NeoServerが日本語ユーザーから注目を集めている
- Blink Shellのオープンソース版も活発に開発中

---

## 10. まとめと推奨事項

### 10.1 総評

| 用途 | 推奨アプリ |
|------|-----------|
| 日本語入力最優先 | **NeoServer** |
| 不安定なネットワーク | **Blink Shell** + Mosh |
| バランス重視 | **Prompt 3** |
| 予算重視 | **Shelly** (480円) |

### 10.2 推奨される使用シーン

1. **NeoServer**: Wi-Fi環境でのClaude Code利用、Docker管理も行う場合
2. **Blink Shell**: 移動中・モバイル回線での利用、パワーユーザー
3. **Prompt 3**: Mac版も使いたい、信頼性重視
4. **La Terminal**: iOSネイティブ体験、Shortcuts連携

### 10.3 次のステップ

1. **NeoServer** または **Blink Shell** をインストール
2. Mac側でRemote Loginを有効化
3. （推奨）Tailscaleをセットアップ
4. tmuxでセッション管理
5. Claude Codeを起動してテスト

---

## 参考リソース

### 公式リソース

- [Blink Shell 公式](https://blink.sh/)
- [Prompt 3 公式](https://panic.com/prompt/)
- [La Terminal 公式](https://la-terminal.net/)
- [NeoServer - App Store](https://apps.apple.com/us/app/neoserver-ssh-client-terminal/id6448362669)

### 学習リソース

- [The Definitive Guide to Using Claude Code on Your Phone](https://sealos.io/blog/claude-code-on-phone)
- [How I Use Claude Code on My Phone with Termux and Tailscale](https://www.skeptrune.com/posts/claude-code-on-mobile-termux-tailscale/)
- [Using Claude-Code on the go](https://blog.esc.sh/using-claude-code-on-the-go/)

---

## Sources

- [日本語入力に対応したSSH iOSアプリ - PlayShare](https://www.playshare.cc/ja/doc/ios-ssh-app-jp-ime.html)
- [Best iPad/iPhone SSH Client/Terminal Apps of 2025 - PlayShare](https://www.playshare.cc/en/doc/best-iphone-ipad-ssh-client-terminal.html)
- [9 Best Terminals/SSH Apps for iPad and iPhone [2025] - Geekflare](https://geekflare.com/dev/best-terminals-ssh-apps/)
- [Blink Shell - GitHub](https://github.com/blinksh/blink)
- [Blink Shell Documentation](https://docs.blink.sh/)
- [Prompt 3 Release Notes](https://help.panic.com/releasenotes/prompt3/)
- [Prompt 3 - Panic](https://panic.com/prompt/)
- [La Terminal 公式](https://la-terminal.net/)
- [NeoServer - App Store](https://apps.apple.com/us/app/neoserver-ssh-client-terminal/id6448362669)
- [Shelly - App Store](https://apps.apple.com/us/app/shelly-ssh-client/id989642999)
- [The Definitive Guide to Using Claude Code on Your Phone - Sealos](https://sealos.io/blog/claude-code-on-phone)
- [3 Ways to Use Claude Code on Mobile - Apidog](https://apidog.com/blog/claude-code-mobile/)
- [How to Use Claude Code on Your Phone - Arsturn](https://www.arsturn.com/blog/how-to-use-claude-code-on-your-phone)
- [claude-code-mobile-ssh - GitHub](https://github.com/aiya000/claude-code-mobile-ssh)
