---
title: 六大设备平台代理与客户端使用全书（Win/Mac/iOS/Android/OpenWrt）
description: 机场端 D-Device 一级支柱总览：详解六大操作系统 CPU 架构识别、网络接管机制、全站 28 款客户端按平台映射表、多设备并发避坑与安全合规分发原则。
schemaType: CollectionPage
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: 同一家机场账号买回来后，能不能同时在电脑、手机和家里路由器上一起用？
    a: 取决于具体套餐的“同时在线设备数”与“IP 并发风控”策略。部分套餐标注不限设备（如光速云极速版/轻量版），也有套餐明确限定人数（如 Roxi VIP 限 3 台、SVIP 限 5 台）；软路由转发通常计为 1 个接入出口，但仍应遵守服务商合理使用条款，不可公开转租或共享他人。
  - q: 为什么在手机上买完机场导入一切正常，换到 OpenWrt 软路由或电脑终端却用不了？
    a: 常见原因有两个：第一，某些品牌仅提供 Windows/Android 专属客户端而不开放通用订阅（如隐形人），导致无法在软路由 OpenClash 导入；第二，电脑桌面软件默认只开了系统代理而未开启 TUN 模式，导致命令行工具绕过了代理端口。
  - q: 不同设备平台下载客户端最安全的渠道原则是什么？
    a: Windows / macOS / Linux / Android 开源客户端只认项目官方 GitHub Releases 或 Google Play 官方页面；iPhone / iPad 只认个人合法拥有的 Apple Account 登录官方 App Store 获取，严禁登录来历不明的共享 Apple ID 或运行未核验远端一键脚本。
  - q: 如果手头同时有 Windows 笔记本、MacBook、iPhone 和 Android 手机，有没有一套配置语法全平台通用的方案？
    a: 可以优先考虑以 Mihomo (Clash.Meta) YAML 或 sing-box JSON 作为统一规则底座，并挑选支持相应开放订阅的机场（如光速云、可信云、梯子云资料均记载支持通用第三方订阅）。桌面与安卓用 Clash Verge Rev / FlClash / Karing，苹果端用 Stash 或 sing-box，配置维护成本最低。
---

# D-Device｜六大设备平台代理工程与客户端选型总书

在购买任何机场套餐之前，先确定**您手中到底有哪些终端设备、什么芯片架构、以及操作系统允许哪种网络接管模式**，可以一次性避开 90% “买完发现装不上、连上但终端不走代理、或者全家被踢下线”的折腾。

本支柱总览将 Windows、macOS、Android、iPhone/iPad、Linux 与 OpenWrt 六大平台的系统底层权限、CPU 架构、客户端矩阵与多终端并发协同准则全部拉齐在一张技术地图上。

---

## 一、Answer-First 核心结论：六大平台底层限制全景对照

| 设备平台 | 必须核对的 CPU / 固件架构 | 系统级网络接管机制 | 官方合规获取渠道 | 最常见系统级卡点 | 专题入口 |
|---|---|---|---|---|---|
| **Windows** | `x64` (`amd64`) / `ARM64` | WinINET 系统代理 + **TUN 服务模式** | GitHub 官方 Releases | 未安装 Service Mode 导致 TUN 灰掉、360/火绒拦截虚拟网卡驱动 | [Windows 专题](/devices/windows) |
| **macOS** | **Apple Silicon (`arm64`)** / Intel / Universal | 系统代理 + **Network Extension** | GitHub Releases / App Store / 官网 | 未在「隐私与安全性」放行网络扩展、Terminal 默认不走系统代理 | [macOS 专题](/devices/macos) |
| **Android** | `arm64-v8a` / `armeabi-v7a` | 系统级 **`VpnService`**（单槽位互斥） | GitHub Releases / Google Play | 国产系统后台杀进程息屏断连、与其他 VPN/抓包工具槽位打架 | [Android 专题](/devices/android) |
| **iPhone / iPad** | Apple Silicon (`arm64`) | **`NEPacketTunnelProvider`** | **仅限官方 App Store** | 误信危险共享 Apple ID、分不清 Shadowrocket 与 Stash/QX 授权 | [iOS 专题](/devices/ios) |
| **Linux** | `x86_64` / `aarch64` | 环境变量 + **TUN (`CAP_NET_ADMIN`)** | `.deb` / `.rpm` / `.AppImage` / 包管理 | `systemd-resolved` 53 端口冲突、缺少 `libfuse2` 打不开 AppImage | [Linux 专题](/devices/linux) |
| **OpenWrt** | `x86_64` / `aarch64` / `mips` + **`fw3/fw4`** | 透明代理（`TProxy` / `Redirect` / `TUN`） | 官方 LuCI / 开源 Releases IPK/APK | 没备份直接刷入造成全屋断网、固件 `iptables` 与 `nftables` 混装报错 | [OpenWrt 专题](/devices/openwrt) |

---

## 二、28 款全站客户端按操作系统完整映射（基于 `data/clients.json`）

为了方便多设备家庭与开发者在各终端之间统一体验，下表按照操作系统列出本站收录的全部 **28 款正规代理客户端** 与底层内核归属：

### 2.1 桌面主力（Windows / macOS / Linux）
- **Mihomo (Clash.Meta) 生态：** [Clash Verge Rev](/clients/clash-verge-rev)（Win/Mac/Linux）、[FlClash](/clients/#flclash)（Win/Android/Mac/Linux）、[Clash Nyanpasu](/clients/#clash-nyanpasu)（Win/Mac/Linux）、[Clash Mi](/clients/#clash-mi)（全五端）、[Clash Party](/clients/#clash-party)（Win 主力，Mac/Linux 核对发布包）。
- **多核心 / Xray / sing-box 生态：** [v2rayN](/clients/v2rayn)（Win/Mac/Linux 多核心）、[Hiddify](/clients/#hiddify)（全五端，sing-box）、[Karing](/clients/#karing)（全五端，sing-box）、[sing-box for Desktop](/clients/#sing-box-desktop)（Linux/Win）、[sing-box for macOS](/clients/#sing-box-macos)、[v2rayA](/clients/#v2raya)（Linux WebUI/网关为主）。
- **苹果桌面原生商业旗舰：** [Surge Mac](/clients/#surge-mac)（macOS）。

### 2.2 移动端主力（Android 与 iPhone / iPad）
- **Android 开源阵营：** [v2rayNG](/clients/#v2rayng)（Xray/v2fly）、[Clash Meta for Android](/clients/#clash-meta-for-android)、[FlClash](/clients/#flclash)、[Clash Mi](/clients/#clash-mi)、[Hiddify](/clients/#hiddify)、[Karing](/clients/#karing)、[sing-box for Android](/clients/#sing-box-android)、[NekoBox for Android](/clients/#nekobox-android)（历史归档迁移参考）。
- **iOS / iPadOS 正版商店阵营：** [Shadowrocket](/clients/shadowrocket)（买断、生态最广）、[Stash](/clients/#stash)（买断、Clash 规则）、[Quantumult X](/clients/#quantumult-x)（买断、脚本重写）、[Surge 5](/clients/#surge-ios)（专业调试）、[sing-box for iOS](/clients/#sing-box-ios)（官方免费）、[Streisand](/clients/#streisand)（免费多协议）、[Potatso](/clients/#potatso)、[OneClick](/clients/#oneclick)。

### 2.3 路由器网关（OpenWrt / ImmortalWrt）
- **四大网关插件：** [OpenClash](/clients/#openclash)（Clash/Mihomo 生态最全）、[PassWall2](/clients/#passwall2)（多核心轻量化）、[Nikki](/clients/#nikki)（适配现代 `fw4` nftables + Mihomo）、[HomeProxy](/clients/#homeproxy)（适配官方 `fw4` + sing-box）。

---

## 三、多设备协同实战规范：如何防止“买了全平台却相互冲突”？

1. **避免“软路由 + 终端本机”双重代理：**
   当您家的 OpenWrt 软路由已经开启了透明代理接管全屋流量时，同一局域网下的 Windows 电脑与 iPhone **应当关闭本机代理客户端**。如果两端同时开启代理，数据包会被加密两次并在不同规则之间互相丢包，速度暴跌且极易触发机场并发上限。外出离开家庭 Wi-Fi 时再一键开启手机端即可。
2. **统一使用“不限设备 vs 有限设备”的机场核对口径：**
   例如 [Roxi](/brands/roxi) 在资料中明确写了 VIP 限 `3 台`、SVIP 限 `5 台`、免费限 `1 台` 同时在线；而 [光速云](/brands/guangsuyun) 极速版/轻量版/147/定制版资料注明 `不限设备`。无论是否限制设备数，都应仅限本人或直系家庭自用，切勿把订阅链接外传多人共用。
3. **跨平台规则统一思路：**
   如果您希望所有设备不用分别维护分流列表，尽量挑选支持 **Clash YAML（Mihomo）** 或 **sing-box** 通用订阅的机场，并注意用 [D-Compatibility 兼容性矩阵](/compatibility/) 事先排除仅提供单一闭源客户端的品牌。

---

## 四、按设备进入详细安装与排错手册

- [Windows 代理专题：x64/ARM64、Clash Verge Rev、v2rayN 与 TUN 服务模式](/devices/windows)
- [macOS 代理专题：Apple Silicon/Intel、网络扩展权限与终端代理变量](/devices/macos)
- [Android 代理专题：官方包名核验、VpnService 互斥与国产 ROM 后台保活](/devices/android)
- [iPhone / iPad 代理专题：App Store 合规购软、Shadowrocket/Stash/QX 选型](/devices/ios)
- [Linux 代理专题：DEB/RPM/AppImage、v2rayA 与 systemd-resolved 排查](/devices/linux)
- [OpenWrt 软路由专题：fw3/fw4 防火墙、四大插件对照与配置备份回滚](/devices/openwrt)

---

## 五、常见问题解答（FAQ）

### Q1. 同一家机场账号买回来后，能不能同时在电脑、手机和家里路由器上一起用？
取决于具体套餐的“同时在线设备数”与“IP 并发风控”策略。部分套餐标注不限设备（如光速云极速版/轻量版），也有套餐明确限定人数（如 Roxi VIP 限 3 台、SVIP 限 5 台）；软路由转发通常计为 1 个接入出口，但仍应遵守服务商合理使用条款，不可公开转租或共享他人。

### Q2. 为什么在手机上买完机场导入一切正常，换到 OpenWrt 软路由或电脑终端却用不了？
常见原因有两个：第一，某些品牌仅提供 Windows/Android 专属客户端而不开放通用订阅（如隐形人），导致无法在软路由 OpenClash 导入；第二，电脑桌面软件默认只开了系统代理而未开启 TUN 模式，导致命令行工具绕过了代理端口。

### Q3. 不同设备平台下载客户端最安全的渠道原则是什么？
Windows / macOS / Linux / Android 开源客户端只认项目官方 GitHub Releases 或 Google Play 官方页面；iPhone / iPad 只认个人合法拥有的 Apple Account 登录官方 App Store 获取，严禁登录来历不明的共享 Apple ID 或运行未核验远端一键脚本。

### Q4. 如果手头同时有 Windows 笔记本、MacBook、iPhone 和 Android 手机，有没有一套配置语法全平台通用的方案？
可以优先考虑以 Mihomo (Clash.Meta) YAML 或 sing-box JSON 作为统一规则底座，并挑选支持相应开放订阅的机场（如光速云、可信云、梯子云资料均记载支持通用第三方订阅）。桌面与安卓用 Clash Verge Rev / FlClash / Karing，苹果端用 Stash 或 sing-box，配置维护成本最低。
