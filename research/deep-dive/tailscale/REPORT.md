---
prompt: "Tailscaleについて調査して"
date: 2026-01-17 16:00
skill: dot-research/deep-dive
skill_hash: d64dbe4
tags:
  - infra/tailscale
  - infra/vpn
hearing: []
---

# Tailscale 詳細調査レポート

## エグゼクティブサマリー

TailscaleはWireGuardプロトコルを基盤としたMesh VPNサービス。従来のVPNが中央サーバー経由でトラフィックをルーティングするのに対し、Tailscaleはデバイス間で直接P2P接続を確立する。コントロールプレーンがキー管理とルーティング情報を処理し、データプレーンはWireGuardで暗号化される。NAT越え成功率は90%以上で、失敗時はDERPリレーサーバーがフォールバックとして機能する。開発者向けにはFunnel、Serve、Tailscale SSHなどの機能が提供され、セキュリティはACLベースのゼロトラストアーキテクチャで実現される。

---

## 1. 基本概念

### 1.1 定義と背景

**Tailscale**は、オープンソースのWireGuardプロトコルを使用して暗号化されたポイントツーポイント接続を実現するMesh VPNサービス。2019年に設立され、従来のVPNの複雑さを解消することを目的としている。

従来のVPNとの違い：
- **従来のVPN**: クライアント→中央サーバー→インターネット（ハブ&スポーク型）
- **Tailscale**: デバイス間の直接P2P接続（メッシュ型）

### 1.2 解決する問題

| 課題 | Tailscaleの解決策 |
|------|-------------------|
| 複雑なVPN設定 | ゼロコンフィグ、ポートフォワード不要 |
| 中央サーバーのボトルネック | P2P直接接続で高スループット |
| 鍵管理の煩雑さ | コントロールプレーンによる自動化 |
| NAT/ファイアウォール問題 | 自動NAT越え（90%以上成功率） |
| アクセス制御の難しさ | ACLベースのゼロトラスト |

### 1.3 主要な構成要素

```
┌─────────────────────────────────────────────────────────┐
│                   Tailscale Architecture                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  ┌─────────────┐         ┌─────────────────────────┐    │
│  │ Control     │ ◄─────► │ Coordination Server     │    │
│  │ Plane       │         │ (login.tailscale.com)   │    │
│  └─────────────┘         └─────────────────────────┘    │
│         │                          │                    │
│         │ Key Exchange             │ Netmap Distribution│
│         ▼                          ▼                    │
│  ┌─────────────┐         ┌─────────────────────────┐    │
│  │ Data Plane  │ ◄─────► │ WireGuard Tunnel        │    │
│  │             │         │ (E2E Encrypted)         │    │
│  └─────────────┘         └─────────────────────────┘    │
│         │                          │                    │
│         │ NAT Traversal            │ Fallback           │
│         ▼                          ▼                    │
│  ┌─────────────┐         ┌─────────────────────────┐    │
│  │ STUN/ICE    │         │ DERP Relay Servers      │    │
│  └─────────────┘         └─────────────────────────┘    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 2. アーキテクチャ / 仕組み

### 2.1 全体構造

Tailscaleは**コントロールプレーン**と**データプレーン**の2層アーキテクチャ：

| レイヤー | 役割 | 実装 |
|----------|------|------|
| コントロールプレーン | 認証、キー管理、ルーティング情報配布 | Tailscale Coordination Server |
| データプレーン | 暗号化通信 | WireGuard (wireguard-go) |

### 2.2 主要コンポーネント

#### WireGuard

Tailscaleの基盤となるVPNプロトコル：
- モダンで高速な暗号化
- シンプルなコードベース（約4,000行）
- カーネルレベルの実装（Linux）またはユーザースペース実装

#### Coordination Server

- デバイスの公開鍵を収集・配布
- ACLポリシーをパケットフィルタに変換
- 各デバイスに到達可能なピアの情報（Netmap）を配信

#### DERP (Designated Encrypted Relay for Packets)

DERPサーバーの2つの役割：
1. NAT越え時の接続確立支援（STUN的役割）
2. 直接接続失敗時のフォールバックリレー

```
接続確立フロー:
1. デバイスA → DERP → デバイスB（初期接続）
2. NAT越え試行（ホールパンチング）
3. 成功: 直接P2P接続に切り替え
   失敗: DERPリレー経由を継続
```

### 2.3 データフロー / 処理フロー

#### NAT越えの仕組み

```
1. 両デバイスが複数のDERPサーバーに接続
2. 外向きIP/ポートの組み合わせを取得
3. STUNディスカバリーでNATタイプを判定
4. UDPホールパンチングを試行
5. 成功率: 90%以上（内部メトリクス）
```

**Hard NAT（接続困難なケース）**:
- キャリアグレードNAT
- エンタープライズファイアウォール
- 2重NAT環境

---

## 3. 技術的詳細

### 3.1 内部実装

#### Tailnetの構造

各Tailscaleネットワーク（tailnet）は以下で構成：
- 固有のドメイン名: `tailnetNNNN.ts.net`
- デバイスごとの100.x.x.x IPアドレス
- MagicDNSによる自動名前解決

#### ノードキーとセッションキー

| キータイプ | 用途 | 保存場所 |
|-----------|------|----------|
| Node Key | デバイス認証 | ローカルデバイス |
| Session Key | WireGuard暗号化 | ローカルデバイス |
| Host Key (SSH) | SSH認証 | ローカルデバイス |

**重要**: プライベートキーはデバイス外に出ない（ゼロ知識アーキテクチャ）

### 3.2 主要なAPI / インターフェース

| API/コマンド | 説明 | 使用例 |
|--------------|------|--------|
| `tailscale up` | デバイスをtailnetに接続 | `tailscale up --authkey=XXX` |
| `tailscale status` | 接続状態の確認 | `tailscale status` |
| `tailscale ssh` | Tailscale SSH接続 | `tailscale ssh user@device` |
| `tailscale funnel` | ローカルサービスを公開 | `tailscale funnel 3000` |
| `tailscale serve` | tailnet内で共有 | `tailscale serve 8080` |
| `tailscale file` | Taildropでファイル送信 | `tailscale file cp file.txt device:` |

#### REST API

```bash
# APIキーで認証
curl -X GET "https://api.tailscale.com/api/v2/tailnet/-/devices" \
  -u "tskey-api-xxx:"

# デバイス一覧取得
# アクセストークンは管理コンソールの Keys ページで生成
# 有効期限: 1〜90日
```

### 3.3 設定オプション

#### ACL (Access Control List) 設定例

```json
{
  "acls": [
    // 管理者は全デバイスにアクセス可能
    {"action": "accept", "src": ["autogroup:admin"], "dst": ["*:*"]},

    // 開発者はdevタグのサーバーにSSH可能
    {"action": "accept", "src": ["group:developers"], "dst": ["tag:dev:22"]},

    // prodサーバーは相互通信可能
    {"action": "accept", "src": ["tag:prod"], "dst": ["tag:prod:*"]}
  ],
  "tagOwners": {
    "tag:dev": ["group:developers"],
    "tag:prod": ["autogroup:admin"]
  },
  "groups": {
    "group:developers": ["user@example.com", "dev@example.com"]
  }
}
```

---

## 4. 実践ガイド

### 4.1 導入方法

#### macOS

```bash
# 方法1: スタンドアローン版（推奨）
# https://tailscale.com/download から直接ダウンロード

# 方法2: Homebrew (CLI版)
brew install --formula tailscale
sudo brew services start tailscale
sudo tailscale up
```

**注意**: App Store版とスタンドアローン版を同時にインストールしない

#### Linux

```bash
# 自動インストールスクリプト
curl -fsSL https://tailscale.com/install.sh | sh

# または手動で (Ubuntu/Debian)
curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/jammy.noarchive.gpg | sudo tee /usr/share/keyrings/tailscale-archive-keyring.gpg >/dev/null
curl -fsSL https://pkgs.tailscale.com/stable/ubuntu/jammy.tailscale-keyring.list | sudo tee /etc/apt/sources.list.d/tailscale.list
sudo apt-get update
sudo apt-get install tailscale

# 起動
sudo tailscale up
```

#### iOS

1. App Storeから「Tailscale」をインストール
2. アプリを開きSSOでサインイン
3. VPN設定の許可を承認

### 4.2 基本的な使い方

```bash
# tailnetに接続
tailscale up

# 接続状態確認
tailscale status

# 特定デバイスへping
tailscale ping device-name

# デバイスのIPアドレス確認
tailscale ip -4

# DNS名でアクセス
ssh user@macbook.tailnetXXXX.ts.net
# または短縮形
ssh user@macbook
```

### 4.3 高度な使い方

#### Exit Node（全トラフィックルーティング）

```bash
# Exit Nodeとして設定（サーバー側）
# IP転送を有効化
echo 'net.ipv4.ip_forward = 1' | sudo tee -a /etc/sysctl.d/99-tailscale.conf
echo 'net.ipv6.conf.all.forwarding = 1' | sudo tee -a /etc/sysctl.d/99-tailscale.conf
sudo sysctl -p /etc/sysctl.d/99-tailscale.conf

# Exit Nodeとしてアドバタイズ
sudo tailscale up --advertise-exit-node

# 管理コンソールでExit Nodeを承認

# クライアント側で使用
tailscale up --exit-node=exit-node-name
```

#### Subnet Router

```bash
# サブネットルーターとして設定
# 例: 192.168.1.0/24 ネットワークを公開
sudo tailscale up --advertise-routes=192.168.1.0/24

# 管理コンソールで承認後、他デバイスからアクセス可能
ssh user@192.168.1.100
```

#### Funnel（インターネット公開）

```bash
# ローカルの3000番ポートをインターネットに公開
tailscale funnel 3000

# HTTPS: https://device-name.tailnetXXXX.ts.net/
# 許可ポート: 443, 8443, 10000
```

#### Serve（tailnet内共有）

```bash
# ローカルサービスをtailnet内で共有
tailscale serve 8080

# ファイル/ディレクトリの共有
tailscale serve /path/to/directory
```

### 4.4 ベストプラクティス

1. **MagicDNSを活用**: IPアドレスではなくホスト名でアクセス
2. **ACLを設定**: デフォルトの「全許可」から最小権限に変更
3. **タグでデバイス管理**: 役割（prod, dev, etc.）でグループ化
4. **Tailscale SSHを使用**: 鍵管理不要、ACLで制御
5. **tmuxと併用**: リモート開発時のセッション維持

---

## 5. パターンとアンチパターン

### 5.1 推奨パターン

#### パターン1: リモート開発環境

**状況**: 外出先から自宅/オフィスの開発マシンにアクセス

**実装**:
```bash
# 開発マシン側
tailscale up

# 外出先から
ssh user@dev-machine  # MagicDNSで名前解決
# または
tailscale ssh user@dev-machine  # 鍵不要
```

**利点**: NAT/ファイアウォールを意識せず接続可能

#### パターン2: ローカルサービスのデモ共有

**状況**: 開発中のWebアプリを外部クライアントにデモ

**実装**:
```bash
# ローカルで開発サーバー起動
npm run dev  # http://localhost:3000

# Funnelで公開
tailscale funnel 3000
# https://macbook.tailnetXXXX.ts.net で外部アクセス可能
```

**利点**: ngrokなどの代替ツール不要、Tailscale証明書で自動HTTPS

#### パターン3: IoT/レガシーデバイスの接続

**状況**: Tailscaleをインストールできないデバイスをtailnetに接続

**実装**:
```bash
# Subnet Routerで192.168.1.0/24を公開
tailscale up --advertise-routes=192.168.1.0/24

# ACLでアクセス制御
{
  "acls": [
    {"action": "accept", "src": ["group:iot-admins"], "dst": ["192.168.1.0/24:*"]}
  ]
}
```

### 5.2 アンチパターン

#### アンチパターン1: デフォルトACLの放置

**問題**: 全デバイス間で全ポート通信可能

**代替案**: 最小権限のACLを設定
```json
{
  "acls": []  // 全拒否からスタート
}
```

#### アンチパターン2: Exit Nodeの乱用

**問題**: 全トラフィックをExit Node経由にすることでボトルネック発生

**代替案**: 必要な場合のみExit Nodeを使用、通常はSplit Tunnel

---

## 6. パフォーマンスと最適化

### 6.1 パフォーマンス特性

| 接続タイプ | 遅延 | スループット |
|-----------|------|-------------|
| 直接P2P | 最小（ネットワーク遅延のみ） | WireGuard相当（10Gb/s以上可能） |
| DERPリレー経由 | 追加遅延あり | 最低35.6 Mbps程度 |

### 6.2 最適化テクニック

```bash
# Linux 6.2+ でのUDP最適化
NETDEV=$(ip -o route get 8.8.8.8 | cut -f 5 -d " ")
sudo ethtool -K $NETDEV rx-udp-gro-forwarding on rx-gro-list off

# Exit Node/Subnet Router使用時は必須
```

### 6.3 スケーラビリティ

| プラン | 最大デバイス数 |
|--------|---------------|
| Personal (Free) | 100台 |
| Starter | 100 + 10台/ユーザー |
| Premium | 100 + 20台/ユーザー |
| Enterprise | カスタム |

---

## 7. 制限事項と注意点

### 7.1 既知の制限

| 制限 | 詳細 |
|------|------|
| Funnel許可ポート | 443, 8443, 10000のみ |
| Taildropファイル共有 | 自分のデバイス間のみ（他ユーザーへは不可） |
| macOS App Store版 | Screen Timeフィルタとの競合あり |
| ACL制限（Starter） | autogroup:admin, memberのみ使用可 |

### 7.2 よくある問題と解決策

| 問題 | 原因 | 解決策 |
|------|------|--------|
| 接続できない | DERPブロック | ファイアウォールで443/UDP許可 |
| MagicDNS不動作 | ローカルDNS競合 | システムDNS設定を確認 |
| Exit Nodeが遅い | ルーティング問題 | カーネル版Tailscale使用 |
| Taildrop失敗 | 権限不足 | macOSで共有設定を有効化 |

### 7.3 セキュリティ考慮事項

- **プライベートキー保護**: キーは各デバイスにのみ存在
- **E2E暗号化**: Tailscaleサーバーはトラフィックを復号不可
- **SSO統合**: Okta、Google Workspace等と連携可能
- **MFAサポート**: IdP側で設定
- **監査ログ**: Premium以上で利用可能

---

## 8. エコシステムと関連技術

### 8.1 関連ツール・ライブラリ

| ツール | 説明 | URL |
|--------|------|-----|
| Headscale | Tailscale互換の自己ホスト版 | [github.com/juanfont/headscale](https://github.com/juanfont/headscale) |
| WireGuard | 基盤VPNプロトコル | [wireguard.com](https://www.wireguard.com/) |
| Tailscale GitHub Action | CI/CDでのTailscale利用 | [github.com/tailscale/github-action](https://github.com/tailscale/github-action) |
| Tailscale Kubernetes Operator | K8sでのTailscale管理 | [tailscale.com/kb/1185/kubernetes](https://tailscale.com/kb/1185/kubernetes) |

### 8.2 代替技術との比較

| 項目 | Tailscale | WireGuard直接 | OpenVPN | ZeroTier |
|------|-----------|--------------|---------|----------|
| セットアップ | 簡単 | 複雑 | 複雑 | 簡単 |
| NAT越え | 自動 | 手動設定 | 手動設定 | 自動 |
| パフォーマンス | 高 | 最高 | 中 | 高 |
| アクセス制御 | ACL内蔵 | 外部必要 | 外部必要 | 内蔵 |
| オープンソース | クライアントのみ | 完全 | 完全 | クライアントのみ |

### 8.3 統合・連携

- **IdP連携**: Google、Microsoft、Okta、GitHub、SAML
- **CI/CD**: GitHub Actions、GitLab CI
- **コンテナ**: Docker、Kubernetes
- **クラウド**: AWS、GCP、Azure（Subnet Router経由）
- **NAS**: Synology、QNAP（Taildrop対応）

---

## 9. 今後の展望

### 9.1 ロードマップ

- **Peer Relays**: ユーザーデバイスをリレーとして活用（ベータ）
- **Tailscale SSH機能拡張**: セッション記録、アクセスリクエスト
- **パフォーマンス改善**: UDPセグメンテーション最適化

### 9.2 コミュニティ動向

- **Headscale**: 活発な開発、Tailscale互換の自己ホスト版
- **オープンソースクライアント**: github.com/tailscale/tailscale
- **エンタープライズ採用拡大**: ゼロトラストニーズの高まり

---

## 10. まとめと推奨事項

### 10.1 総評

Tailscaleは「VPNの複雑さ」という長年の課題を解決する優れたソリューション。WireGuardの高性能を活かしつつ、コントロールプレーンで使いやすさを実現。開発者にとってはFunnel、Serve、Tailscale SSHが特に有用。

### 10.2 推奨される使用シーン

| シーン | 推奨機能 |
|--------|----------|
| リモート開発 | Tailscale SSH + MagicDNS |
| 自宅サーバーアクセス | Exit Node + Subnet Router |
| ローカル開発のデモ | Funnel |
| チーム間のサービス共有 | Serve + ACL |
| IoT/スマートホーム | Subnet Router |

### 10.3 次のステップ

1. **インストール**: macOS/Linux/iOSにTailscaleをインストール
2. **初期設定**: `tailscale up` でtailnetに参加
3. **MagicDNS確認**: `tailscale status` でデバイス名確認
4. **ACL設定**: 管理コンソールで最小権限ポリシーに変更
5. **SSH設定**: Tailscale SSHを有効化（鍵管理不要に）
6. **Exit Node設定**（任意）: 外出先からの全トラフィック保護

---

## 参考リソース

### 公式リソース

- [Tailscale Documentation](https://tailscale.com/kb)
- [Tailscale GitHub](https://github.com/tailscale/tailscale)
- [Tailscale Blog](https://tailscale.com/blog)
- [Tailscale API Documentation](https://tailscale.com/api)

### 学習リソース

- [How Tailscale Works (公式ブログ)](https://tailscale.com/blog/how-tailscale-works)
- [How NAT Traversal Works (公式ブログ)](https://tailscale.com/blog/how-nat-traversal-works)
- [Getting Started with ACLs (動画)](https://tailscale.com/blog/getting-started-with-tailscale-acls)

---

## Sources

- [What is Tailscale? - Tailscale Docs](https://tailscale.com/kb/1151/what-is-tailscale)
- [About WireGuard - Tailscale Docs](https://tailscale.com/kb/1035/wireguard)
- [How Tailscale Works](https://tailscale.com/blog/how-tailscale-works)
- [DERP Servers - Tailscale Docs](https://tailscale.com/kb/1232/derp-servers)
- [Connection Types - Tailscale Docs](https://tailscale.com/kb/1257/connection-types)
- [How NAT Traversal Works](https://tailscale.com/blog/how-nat-traversal-works)
- [Manage Permissions Using ACLs - Tailscale Docs](https://tailscale.com/kb/1018/acls)
- [Access Control - Tailscale Docs](https://tailscale.com/kb/1393/access-control)
- [MagicDNS - Tailscale Docs](https://tailscale.com/kb/1081/magicdns)
- [Tailscale Funnel - Tailscale Docs](https://tailscale.com/kb/1223/funnel)
- [Tailscale Serve - Tailscale Docs](https://tailscale.com/kb/1312/serve)
- [Tailscale SSH - Tailscale Docs](https://tailscale.com/kb/1193/tailscale-ssh)
- [Taildrop - Tailscale Docs](https://tailscale.com/kb/1106/taildrop)
- [Install Tailscale on macOS - Tailscale Docs](https://tailscale.com/kb/1016/install-mac)
- [Install Tailscale on Linux - Tailscale Docs](https://tailscale.com/kb/1031/install-linux)
- [Exit Nodes - Tailscale Docs](https://tailscale.com/kb/1103/exit-nodes)
- [Subnet Routers - Tailscale Docs](https://tailscale.com/kb/1019/subnets)
- [Pricing - Tailscale](https://tailscale.com/pricing)
- [Free Plans and Discounts - Tailscale Docs](https://tailscale.com/kb/1154/free-plans-discounts)
- [Tailscale vs WireGuard - Kitecyber](https://www.kitecyber.com/tailscale-vs-wireguard/)
