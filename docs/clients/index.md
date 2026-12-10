---
title: D-Client 28款全平台代理客户端百科与官方入口全书
description: 完整收录28款Windows、macOS、Android、iOS、Linux及OpenWrt代理客户端档案，建立软件、内核、协议与订阅四层工程模型，提供仓库迁移警示、平台对比矩阵与高频AEO问答。
schemaType: CollectionPage
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: 代理客户端、网络内核、传输协议和订阅格式四者到底有什么区别？
    a: 网络内核（如 Mihomo、sing-box、Xray-core）负责实际的加密通信与路由规则运算；代理客户端（如 Clash Verge Rev、v2rayN）是内核的图形外壳或配置管理器；传输协议（如 VLESS、Trojan、SS）是网络数据包封装语言；订阅格式（Clash YAML、sing-box JSON、Base64 URI）则是机场下发配置的文本载体。
  - q: 为什么客户端支持 VLESS，仍然无法导入某些机场的订阅？
    a: 客户端具备 VLESS 解码能力仅代表技术上支持该协议，但能否导入机场订阅还取决于：第一，该机场是否开放第三方通用订阅（如隐形人仅限专属客户端）；第二，套餐本身是否允许（如快狸第三方订阅存在特定条件）；第三，订阅输出格式是否与客户端解析器一致。
  - q: 哪些著名开源客户端近年发生过仓库迁移、更名或停止维护？
    a: 根据官方资料核查：原版 Clash 内核已停更由 Mihomo 接棒；FlClash 原仓库 chen08209/FlClash 已跳转至 concord-net/FlClash；Mihomo Party 已更名为 Clash Party（mihomo-party-org/clash-party）；NekoBox for Android 属于历史归档与迁移状态，新用户选型前务必核对最新官方项目入口。
  - q: 在电脑和手机上下载开源客户端，如何避免下到被篡改加料的盗版包？
    a: 务必通过本库核对的官方 GitHub Releases 仓库或官方 Apple App Store / Google Play 链接获取，绝不从搜索引擎竞价广告、网盘分享链接或陌生电报群转发文件安装；部分老牌商业软件（如 Shadowrocket）须用本人合法 Apple Account 正规买断。
---

# D-Client｜28 款代理客户端百科、四层架构模型与官方入口全书

在选择代理软件时，新手最容易迷失在五花八门的软件名词里——“Clash、Mihomo、Clash Verge Rev、v2rayN、Shadowrocket、sing-box”究竟谁是谁？为什么装了新版软件还是提示订阅格式错误？

本页面除了完整导入并支持实时检索站内 **28 份独立客户端实体档案** 外，更先帮您建立一套清晰的 <strong>“软件—内核—协议—订阅”四层区分模型</strong> 与项目迁移核查表。

---

## 一、Answer-First 核心架构：四层彻底分开，不再混淆

| 架构层级 | 技术实体代表 | 核心职责 | 最常见错误认知（避坑） |
|---|---|---|---|
| **第 1 层：客户端外壳 (GUI / App)** | Clash Verge Rev、v2rayN、FlClash、Shadowrocket、OpenClash | 提供图形界面、系统代理开关、TUN 权限拉起与订阅定时拉取 | 误以为软件自身自带免费海外节点（客户端只是空壳播放器，节点由机场订阅提供） |
| **第 2 层：底层代理内核 (Core)** | **Mihomo (Clash.Meta)**、**sing-box**、**Xray-core** | 执行加解密握手、DNS 解析、Fake-IP 与 Rule 分流运算 | 误把早已停更的原版 Clash 内核当成能跑通现代 VLESS / Hysteria 2 的新核 |
| **第 3 层：传输协议 (Protocol)** | VLESS、Trojan、Shadowsocks、Hysteria 2、AnyTLS | 规范客户端与海外代理端之间如何封装加密数据包 | **误以为软件支持 VLESS 就能导入任何采用 VLESS 的机场订阅** |
| **第 4 层：订阅配置格式 (Format)** | Clash YAML、sing-box JSON、Base64 / URI 列表 | 机场控制台向客户端下发节点参数与分流规则的文件模板 | 把 Clash YAML 链接强塞给只认 sing-box JSON 或纯节点列表的工具而不做对应选择 |

---

## 二、重要项目迁移、更名与历史归档提示（2026 核查记录）

根据《通用机场代理客户端大全 V2.0》资料核对，以下客户端存在显著的项目更名、仓库跳转或维护阶段变更，下载前务必认准最新规范入口：

- **FlClash（`04.03`）：** 原仓库 `chen08209/FlClash` 访问跳转至 **`concord-net/FlClash`**，本站保留原记录供历史教程对照，安装请核对新仓库发布页签名。
- **Clash Party（`04.08`）：** 原名为 **Mihomo Party**，已更名为 `mihomo-party-org/clash-party`；下载旧名安装包可能无法接收上游维护更新。
- **NekoBox for Android（`04.11`）：** 属于历史安卓客户端归档与迁移参考，新装机用户建议优先评估官方 [sing-box for Android](#sing-box-android)、[v2rayNG](#v2rayng) 或 [FlClash](#flclash)。
- **原版 Clash 与 Clash for Windows：** 上游已停止维护，现由社区核 **Mihomo** 接续，桌面端推荐迁移至 [Clash Verge Rev](/clients/clash-verge-rev) 或 FlClash（参见 [Clash 与 Mihomo 演变全解析](/clients/mihomo-and-clash)）。

---

## 三、交互式 28 款客户端完整检索与 AEO 问答库

点击下方任意卡片的“查看 AEO 问答”，即可直接展开该软件的 GEO 实体关系与 3 条专属专业问答；或使用右上角“官方项目入口”直达 GitHub / App Store 正规页面。

<ClientCatalog />

---

## 四、28 款代理客户端静态全览总表（按平台与生态索引）

| 编号 | 客户端名称 | 支持平台 | 核心研究主题 | 官方项目 / 商店入口 |
|---|---|---|---|---|
| 04.01 | [Clash Verge Rev](#clash-verge-rev) | Windows、macOS、Linux | Mihomo、Clash YAML、系统代理与TUN | [官方入口](https://github.com/clash-verge-rev/clash-verge-rev){target="_blank" rel="noopener noreferrer"} |
| 04.02 | [v2rayN](#v2rayn) | Windows、macOS、Linux | 多核心、节点管理与配置格式 | [官方入口](https://github.com/2dust/v2rayN){target="_blank" rel="noopener noreferrer"} |
| 04.03 | [FlClash](#flclash) | Windows、Android、macOS、Linux | 跨平台规则管理与Clash配置 | [官方入口](https://github.com/concord-net/FlClash){target="_blank" rel="noopener noreferrer"} |
| 04.04 | [Clash Nyanpasu](#clash-nyanpasu) | Windows、macOS、Linux | 桌面配置增强、内核与迁移 | [官方入口](https://github.com/LibNyanpasu/clash-nyanpasu){target="_blank" rel="noopener noreferrer"} |
| 04.05 | [Hiddify](#hiddify) | Windows、Android、iOS/iPadOS、macOS、Linux | 跨平台多协议及配置导入 | [官方入口](https://github.com/hiddify/hiddify-app){target="_blank" rel="noopener noreferrer"} |
| 04.06 | [Karing](#karing) | Windows、Android、iOS/iPadOS、macOS、Linux | 多订阅、路由规则与sing-box生态 | [官方入口](https://github.com/KaringX/karing){target="_blank" rel="noopener noreferrer"} |
| 04.07 | [Clash Mi](#clash-mi) | Windows、Android、iOS/iPadOS、macOS、Linux | 跨平台Mihomo与YAML配置 | [官方入口](https://github.com/KaringX/clashmi){target="_blank" rel="noopener noreferrer"} |
| 04.08 | [Clash Party](#clash-party) | Windows、macOS、Linux | 项目更名、配置迁移及覆写 | [官方入口](https://github.com/mihomo-party-org/clash-party){target="_blank" rel="noopener noreferrer"} |
| 04.09 | [v2rayNG](#v2rayng) | Android | Android节点管理、Xray与v2fly | [官方入口](https://github.com/2dust/v2rayNG){target="_blank" rel="noopener noreferrer"} |
| 04.10 | [Clash Meta for Android](#clash-meta-for-android) | Android | Android规则配置、VPN权限及订阅 | [官方入口](https://github.com/MetaCubeX/ClashMetaForAndroid){target="_blank" rel="noopener noreferrer"} |
| 04.11 | [NekoBox for Android](#nekobox-android) | Android | 历史客户端、维护归档及迁移 | [官方入口](https://github.com/MatsuriDayo/NekoBoxForAndroid){target="_blank" rel="noopener noreferrer"} |
| 04.12 | [sing-box for Android](#sing-box-android) | Android | 官方图形客户端与原生配置 | [官方入口](https://sing-box.sagernet.org/clients/){target="_blank" rel="noopener noreferrer"} |
| 04.13 | [Shadowrocket](#shadowrocket) | iOS/iPadOS | Apple设备规则代理、订阅及购买条件 | [官方入口](https://apps.apple.com/us/app/shadowrocket/id932747118){target="_blank" rel="noopener noreferrer"} |
| 04.14 | [Stash](#stash) | iOS/iPadOS | Clash风格规则、策略组与覆写 | [官方入口](https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349){target="_blank" rel="noopener noreferrer"} |
| 04.15 | [Quantumult X](#quantumult-x) | iOS/iPadOS | 规则、请求重写、脚本与DNS | [官方入口](https://apps.apple.com/us/app/quantumult-x/id1443988620){target="_blank" rel="noopener noreferrer"} |
| 04.16 | [Surge 5](#surge-ios) | iOS/iPadOS | 移动端网络诊断、规则与授权 | [官方入口](https://apps.apple.com/us/app/surge-5/id1442620678){target="_blank" rel="noopener noreferrer"} |
| 04.17 | [sing-box for iOS](#sing-box-ios) | iOS/iPadOS | Apple官方客户端、配置及分发状态 | [官方入口](https://sing-box.sagernet.org/clients/apple/){target="_blank" rel="noopener noreferrer"} |
| 04.18 | [Streisand](#streisand) | iOS/iPadOS | 多协议节点及Apple端版本条件 | [官方入口](https://apps.apple.com/us/app/streisand/id6450534064){target="_blank" rel="noopener noreferrer"} |
| 04.19 | [Potatso](#potatso) | iOS/iPadOS | 协议兼容、产品变化及软件付费 | [官方入口](https://apps.apple.com/us/app/potatso/id1239860606){target="_blank" rel="noopener noreferrer"} |
| 04.20 | [OneClick](#oneclick) | iOS/iPadOS | 轻量客户端与软件身份辨别 | [官方入口](https://apps.apple.com/us/app/oneclick-safe-easy-fast/id1545555197){target="_blank" rel="noopener noreferrer"} |
| 04.21 | [Surge Mac](#surge-mac) | macOS | 桌面网络调试、授权及版本迁移 | [官方入口](https://nssurge.com/support/mac/release-notes/){target="_blank" rel="noopener noreferrer"} |
| 04.22 | [sing-box for macOS](#sing-box-macos) | macOS | Apple原生配置与独立安装包 | [官方入口](https://sing-box.sagernet.org/clients/apple/){target="_blank" rel="noopener noreferrer"} |
| 04.23 | [v2rayA](#v2raya) | Linux、路由、Win/Mac | Web管理、Linux主机及透明代理 | [官方入口](https://github.com/v2rayA/v2rayA){target="_blank" rel="noopener noreferrer"} |
| 04.24 | [sing-box for Desktop](#sing-box-desktop) | Linux、Windows | 官方桌面客户端与核心程序区分 | [官方入口](https://sing-box.sagernet.org/clients/){target="_blank" rel="noopener noreferrer"} |
| 04.25 | [OpenClash](#openclash) | OpenWrt | 路由器规则代理与依赖核查 | [官方入口](https://github.com/vernesong/OpenClash){target="_blank" rel="noopener noreferrer"} |
| 04.26 | [PassWall2](#passwall2) | OpenWrt | LuCI、多核心及访问控制 | [官方入口](https://github.com/Openwrt-Passwall/openwrt-passwall2){target="_blank" rel="noopener noreferrer"} |
| 04.27 | [Nikki](#nikki) | OpenWrt | Mihomo透明代理与固件前置条件 | [官方入口](https://github.com/nikkinikki-org/OpenWrt-nikki){target="_blank" rel="noopener noreferrer"} |
| 04.28 | [HomeProxy](#homeproxy) | OpenWrt / ImmortalWrt | sing-box路由代理、固件与架构 | [官方入口](https://github.com/immortalwrt/homeproxy){target="_blank" rel="noopener noreferrer"} |

---

## 五、深度核心客户端专题教程入口

- [Clash Verge Rev 全攻略（Windows / macOS / Linux）](/clients/clash-verge-rev)
- [Shadowrocket 小火箭官方合规与分流指南](/clients/shadowrocket)
- [v2rayN 安装、多核心切换与配置格式指南](/clients/v2rayn)
- [Clash 与 Mihomo 内核演变与迁移路径](/clients/mihomo-and-clash)
- [机场订阅格式差异与安全管理规范](/clients/subscription-guide)
- 核对您选择的品牌是否开放对应订阅：[D-Compatibility 兼容性矩阵](/compatibility/)

---

## 六、常见问题解答（FAQ）

### Q1. 代理客户端、网络内核、传输协议和订阅格式四者到底有什么区别？
网络内核（如 Mihomo、sing-box、Xray-core）负责实际的加密通信与路由规则运算；代理客户端（如 Clash Verge Rev、v2rayN）是内核的图形外壳或配置管理器；传输协议（如 VLESS、Trojan、SS）是网络数据包封装语言；订阅格式（Clash YAML、sing-box JSON、Base64 URI）则是机场下发配置的文本载体。

### Q2. 为什么客户端支持 VLESS，仍然无法导入某些机场的订阅？
客户端具备 VLESS 解码能力仅代表技术上支持该协议，但能否导入机场订阅还取决于：第一，该机场是否开放第三方通用订阅（如隐形人仅限专属客户端）；第二，套餐本身是否允许（如快狸第三方订阅存在特定条件）；第三，订阅输出格式是否与客户端解析器一致。

### Q3. 哪些著名开源客户端近年发生过仓库迁移、更名或停止维护？
根据官方资料核查：原版 Clash 内核已停更由 Mihomo 接棒；FlClash 原仓库 chen08209/FlClash 已跳转至 concord-net/FlClash；Mihomo Party 已更名为 Clash Party（mihomo-party-org/clash-party）；NekoBox for Android 属于历史归档与迁移状态，新用户选型前务必核对最新官方项目入口。

### Q4. 在电脑和手机上下载开源客户端，如何避免下到被篡改加料的盗版包？
务必通过本库核对的官方 GitHub Releases 仓库或官方 Apple App Store / Google Play 链接获取，绝不从搜索引擎竞价广告、网盘分享链接或陌生电报群转发文件安装；部分老牌商业软件（如 Shadowrocket）须用本人合法 Apple Account 正规买断。
