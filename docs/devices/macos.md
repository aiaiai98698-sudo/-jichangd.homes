---
title: macOS 代理客户端攻略：Apple Silicon 架构、网络扩展与终端排错
description: 全面覆盖 Apple Silicon (M1-M4) 与 Intel Mac 的代理软件选型（Clash Verge Rev、Surge Mac、Stash、FlClash、sing-box），详解 Network Extension 权限放行、终端 zsh 代理环境变量与常见冲突排查。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: MacBook (M1/M2/M3/M4) 应该下载哪一个版本的客户端安装包？
    a: 搭载 Apple Silicon 芯片的 Mac 应优先选择标有 aarch64、arm64 或 Universal（通用二进制）的 .dmg 安装包，确保网络内核原生运行在 ARM64 架构上；老款 Intel Mac 则选用 x64 或 x86_64 构建。
  - q: 为什么在 macOS 打开增强模式（TUN）时系统会弹出拦截提示，之后便没有反应？
    a: macOS 启用增强模式需要向系统注册 Network Extension（网络扩展）。当系统弹出“已阻止系统扩展”时，需进入“系统设置 → 隐私与安全性”，向下滚动点击“仍要允许”，并在“网络 → VPN 与过滤”里启用对应项目。
  - q: Mac 的 Terminal / iTerm2 里的 Homebrew、git、curl 为什么不走系统代理？
    a: macOS 命令行工具和 POSIX 环境程序不会主动读取图形界面的“系统网络代理”设置。要么在客户端开启增强模式（TUN），要么在 Terminal 中导出 http_proxy / https_proxy / all_proxy 环境变量或使用客户端自带的“复制终端代理命令”功能。
  - q: 苹果自带的 iCloud 专用代理（Private Relay）会和机场客户端冲突吗？
    a: 会产生明显路由冲突。当使用机场客户端进行规则分流时，建议暂时关闭系统网络设置中的 iCloud 专用代理（或在 Safari 设置关闭隐藏 IP 地址），防止 DNS 与流量出口互相抢占。
---

# macOS 设备代理实战全攻略：芯片架构、网络扩展权限与终端协同

## Answer-First 核心要点

macOS 环境下搭建稳定代理工作台的核心在于**三项核对**：第一，**Apple Silicon (`arm64`) 与 Intel (`x86_64`) 安装包精确匹配**；第二，**通过「隐私与安全性」正规放行 Network Extension 权限**（绝不要靠关闭 SIP 系统完整性保护解决软件问题）；第三，**解决 Terminal / Homebrew / Git 不走图形系统代理的问题**。

---

## 一、芯片架构与主流客户端选型矩阵

点击屏幕左上角  → **关于本机**：查看“芯片 / 处理器”字段：
- 显示 **Apple M1 / M2 / M3 / M4 系列**：下载 `aarch64` / `arm64` 或 `Universal` 版。
- 显示 **Intel Core ...**：下载 `x64` / `x86_64` 或 `Universal` 版。

| 客户端 | 内核 / 技术栈 | 授权模式 | 适用人群与核心优缺点 |
|---|---|---|---|
| **[Clash Verge Rev](/clients/clash-verge-rev)** | Mihomo | 开源免费 | 跨平台规则与 TUN 支持成熟，配合服务模式/辅助权限可接管开发终端 |
| **[Surge Mac](/clients/#surge-mac)** | 自研高性能网络栈 | 商业买断授权 | macOS 原生体验天花板，抓包、MITM、脚本及多设备调试极强，适合重度工程用户 |
| **[Stash](/clients/#stash)** | Clash 规则兼容 | 商业授权（苹果生态） | 界面原生精致，能直接与 iPhone/iPad 共享 Clash 规则体系 |
| **[FlClash](/clients/#flclash) / [Clash Mi](/clients/#clash-mi)** | Mihomo | 开源免费 | 界面轻量简洁，适合桌面与安卓/手机端共用同一习惯的用户 |
| **[sing-box for macOS](/clients/#sing-box-macos)** | sing-box | 开源免费（独立/App Store） | 原生 Network Extension 集成极规范，适合对接 sing-box JSON 订阅 |
| **[v2rayN](/clients/v2rayn)** | Xray / sing-box / Mihomo | 开源免费 | 多核心并存调试利器，适合需要同时兼容单节点 URI 与多订阅的开发者 |

---

## 二、第一次打开软件遇“已损坏/无法验证开发者”与增强模式权限放行

### 2.1 规范放行未经公证的开源 GitHub 客户端
由于部分开源开发者未每年付费购买 Apple Developer 商业公证证书，初次从 GitHub Releases 下载拖拽进“应用程序（Applications）”后可能会遇到门禁提示。正确的合规排查步骤是：
1. 再次确认安装包下载自 [28 款客户端官方入口](/clients/) 对应的官方 GitHub 仓库且版本完整；
2. 尝试右键点击应用图标选“打开”，若仍被拦截，进入「系统设置 → 隐私与安全性」，拉到底部查看提示并点击 **“仍要打开”**；
3. 切勿从陌生博客或网盘下载他人二次打包的 `.dmg` 安装包。

### 2.2 启用增强模式（TUN / Network Extension）完整流程
1. 在客户端启用“增强模式”或“TUN 模式”；
2. macOS 弹出“某应用想要添加 VPN 配置 / 系统扩展被阻止”时，点击允许并在「隐私与安全性」点击允许放行；
3. 随后可在「系统设置 → 网络」里看到新增的虚拟隧道接口，并可以通过终端命令核对当前系统代理是否被正常接管：
```bash
scutil --proxy
```
当您只开启“系统代理”时，该命令会清晰输出 `HTTPEnable : 1` 与对应监听端口（如 `7890`）；关闭软件后应恢复为 `0`。

---

## 三、Terminal / Homebrew / Git / AI CLI 终端代理配置

即使打开了浏览器系统代理，macOS 终端里的 `brew`、`git`、`curl`、`npm`、`claude`（Claude Code CLI）经常还是会卡死或超时。您有两种干净的解决路径：

- **方案 A（推荐全接管）：** 直接开启客户端的 **TUN / 增强模式**，终端命令行无需额外配置即可直接命中客户端规则分流（记得在规则中放行国内 `127.0.0.0/8` 与局域网段）。
- **方案 B（精确临时注入，不扰乱其他程序）：** 多数客户端（如 Clash Verge Rev、v2rayN）内置了“复制环境变量命令”按钮。您也可以在确认本地端口后，在当前终端窗口运行（关闭终端即失效，干净无残留）：
```bash
export https_proxy=http://127.0.0.1:7890 http_proxy=http://127.0.0.1:7890 all_proxy=socks5://127.0.0.1:7890
```

---

## 四、常见问题解答（FAQ）

### Q1. MacBook (M1/M2/M3/M4) 应该下载哪一个版本的客户端安装包？
搭载 Apple Silicon 芯片的 Mac 应优先选择标有 aarch64、arm64 或 Universal（通用二进制）的 .dmg 安装包，确保网络内核原生运行在 ARM64 架构上；老款 Intel Mac 则选用 x64 或 x86_64 构建。

### Q2. 为什么在 macOS 打开增强模式（TUN）时系统会弹出拦截提示，之后便没有反应？
macOS 启用增强模式需要向系统注册 Network Extension（网络扩展）。当系统弹出“已阻止系统扩展”时，需进入“系统设置 → 隐私与安全性”，向下滚动点击“仍要允许”，并在“网络 → VPN 与过滤”里启用对应项目。

### Q3. Mac 的 Terminal / iTerm2 里的 Homebrew、git、curl 为什么不走系统代理？
macOS 命令行工具和 POSIX 环境程序不会主动读取图形界面的“系统网络代理”设置。要么在客户端开启增强模式（TUN），要么在 Terminal 中导出 http_proxy / https_proxy / all_proxy 环境变量或使用客户端自带的“复制终端代理命令”功能。

### Q4. 苹果自带的 iCloud 专用代理（Private Relay）会和机场客户端冲突吗？
会产生明显路由冲突。当使用机场客户端进行规则分流时，建议暂时关闭系统网络设置中的 iCloud 专用代理（或在 Safari 设置关闭隐藏 IP 地址），防止 DNS 与流量出口互相抢占。
