---
title: OpenWrt 软路由代理攻略：OpenClash、PassWall2、Nikki 与回滚
description: 深度对比 OpenWrt 四大代理插件（OpenClash / PassWall2 / Nikki / HomeProxy），详述 fw3 iptables 与 fw4 nftables 兼容、架构核对、配置备份与救砖回滚规范。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: OpenWrt 软路由装代理插件前，为什么必须看清 firmware 是 fw3 还是 fw4？
    a: 较早期的 OpenWrt 21.02 及之前版本基于 iptables（fw3），而 OpenWrt 22.03 / 23.05 及新版 ImmortalWrt 全面转向 nftables（fw4）。插件包、内核拦截模式与防火墙脚本必须匹配对应版本，强行混装会直接导致全屋无法联网或插件无法启动。
  - q: OpenClash、PassWall2、Nikki 和 HomeProxy 四款插件应该怎么选？
    a: OpenClash 生态最成熟、规则可视化最丰富，适合 x86/高性能 ARM 路由；PassWall2 轻量高效且多核心直选灵活；Nikki 专为现代 fw4 下的 Mihomo 设计，结构干净；HomeProxy 与 ImmortalWrt / OpenWrt 23.05+ 的 sing-box 原生集成度极高。
  - q: 软路由上为什么不能买“纯专属客户端”机场？
    a: 路由器系统只提供 OpenClash、PassWall2 等标准插件，无法安装 Windows 或安卓专属打包程序；因此必须购买支持开放标准 Clash YAML 或通用订阅的机场（购买前可在 /compatibility/ 提前排查）。
  - q: 家用路由器折腾透明代理时最稳妥的安全备份规范是什么？
    a: 操作前必须在 LuCI「系统 → 备份与升级」下载完整配置备份包（.tar.gz），尽量保留一个应急直连网口或管理静态 IP，且绝不在路由器 SSH 中盲目执行来历不明的远端 curl | sh 一键脚本。
---

# OpenWrt 软路由代理实战全攻略：四大插件选型、fw4 兼容与回滚规范

## Answer-First 核心要点

在主路由或旁路由（OpenWrt / ImmortalWrt）配置网关级透明代理，能够让局域网内的苹果 TV、游戏主机、工作笔记本无需逐台配置即共享代理分流。但软路由一旦配置失误便会引起**全屋断网**，因此在动手之前必须严守三条工程铁律：

1. **先备份后操作：** 任何修改防火墙、DNS 或安装插件前，必须在 LuCI 下载完整配置备份；
2. **先核架构与防火墙后端：** 分清路由器 CPU 架构（`x86_64` / `aarch64` / `mips`）和防火墙体系（`fw3 iptables` vs `fw4 nftables`）；
3. **先确认机场支持通用订阅：** 严禁为软路由购买纯专属客户端机场（例如 [隐形人](/brands/invisible)）。

---

## 一、OpenWrt 四大代理插件全方位对比

| 插件名称 | 底层代理核心 | 防火墙与固件契合度 | 内存占用参考 | 核心优势与适用场景 |
|---|---|---|---|---|
| **[OpenClash](/clients/#openclash)** | Clash / **Mihomo** | 同时支持 `fw3` 与 `fw4`（随版本区分依赖） | 中高（建议 ≥ 256MB–512MB RAM） | 生态极其完善，原汁原味兼容机场下发的 Clash YAML 规则集、覆写与仪表盘面板 |
| **[PassWall2](/clients/#passwall2)** | Xray-core / sing-box | 适配主流 OpenWrt 分支 | 较低 | 结构直观，擅长单节点组与自建/机场订阅混合分流，老旧硬路由友好 |
| **[Nikki](/clients/#nikki)** | **Mihomo** | 专精现代 **OpenWrt fw4 (nftables)** | 中等 | 抛弃陈旧 fw3 历史包袱，配置更轻量纯粹，直接贴合 Mihomo 新版标准 |
| **[HomeProxy](/clients/#homeproxy)** | **sing-box** | 原生适配 **OpenWrt 23.05+ / ImmortalWrt (`fw4`)** | 较低 | 与官方 LuCI 融合紧密，适合熟悉 sing-box 现代路由规范的用户 |

---

## 二、动手前五项硬性核对（含防变砖检查表）

1. **查看 CPU 架构与包管理器格式：** 登录路由器 SSH 运行 `uname -m` 与 `cat /etc/openwrt_release`，确认下载的 `.ipk` 或 `.apk` 插件与芯片架构（如 `aarch64_cortex-a53`、`x86_64`、`mipsel_24kc`）严格一致。
2. **检查剩余 Flash 闪存空间与内存：** 在 LuCI「状态 → 概览」检查 `/overlay` 剩余空间。若硬路由只有 16MB 闪存且无外挂空间，切勿硬塞庞大的 Mihomo/sing-box 内核包，否则配置文件写满直接崩溃无法保存。
3. **导出完整配置备份：** 进入 LuCI「系统 → 备份与升级 → 生成备份」，把 `.tar.gz` 保存在电脑本地；同时记牢路由器应急恢复 IP 与 SSH 账号。
4. **理解 `Fake-IP` 与 `Redir-Host` 局域网表现：**
   - `Fake-IP`（Mihomo/OpenClash 默认常见模式）响应更快、减少 DNS 泄漏，但在部分局域网设备访问特定内网域名或游戏联机 NAT 类型校验时偶有干扰，需要把对应域名放入 Fake-IP Filter 过滤列表；
   - `Redir-Host` 返回真实解析 IP，排错直观，但依赖可靠的无污染上游 DNS 解析配置。
5. **警惕并拒绝未知一键脚本：** 绝对不要随意在具备最高 root 权限的家庭网关路由器 SSH 里运行来源不明的 `wget` / `curl | sh` 安装脚本，只从可信开源官方 Releases 或您自己核对编译的仓库获取包体。

---

## 三、局域网防踩坑铁律：如何避免双层代理与旁路由死循环？

- **关闭局域网终端本机客户端：** 软路由透明代理已生效时，电脑和手机连在同一个路由器 Wi-Fi 下务必关闭 Clash Verge Rev / Shadowrocket，避免流量经历两次加密分流引发高延迟与断流。
- **旁路由网关环路排查：** 若采用旁路由模式（仅把需要代理的设备手动网关指向旁路由），注意主路由 DHCP 下发与旁路由的“只作为客户端/关闭自身 DHCP 服务”隔离，防止全网设备相互指定网关形成局域网广播风暴或断网。

---

## 四、常见问题解答（FAQ）

### Q1. OpenWrt 软路由装代理插件前，为什么必须看清 firmware 是 fw3 还是 fw4？
较早期的 OpenWrt 21.02 及之前版本基于 iptables（fw3），而 OpenWrt 22.03 / 23.05 及新版 ImmortalWrt 全面转向 nftables（fw4）。插件包、内核拦截模式与防火墙脚本必须匹配对应版本，强行混装会直接导致全屋无法联网或插件无法启动。

### Q2. OpenClash、PassWall2、Nikki 和 HomeProxy 四款插件应该怎么选？
OpenClash 生态最成熟、规则可视化最丰富，适合 x86/高性能 ARM 路由；PassWall2 轻量高效且多核心直选灵活；Nikki 专为现代 fw4 下的 Mihomo 设计，结构干净；HomeProxy 与 ImmortalWrt / OpenWrt 23.05+ 的 sing-box 原生集成度极高。

### Q3. 软路由上为什么不能买“纯专属客户端”机场？
路由器系统只提供 OpenClash、PassWall2 等标准插件，无法安装 Windows 或安卓专属打包程序；因此必须购买支持开放标准 Clash YAML 或通用订阅的机场（购买前可在 /compatibility/ 提前排查）。

### Q4. 家用路由器折腾透明代理时最稳妥的安全备份规范是什么？
操作前必须在 LuCI「系统 → 备份与升级」下载完整配置备份包（.tar.gz），尽量保留一个应急直连网口或管理静态 IP，且绝不在路由器 SSH 中盲目执行来历不明的远端 curl | sh 一键脚本。
