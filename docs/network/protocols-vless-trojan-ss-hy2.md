---
title: VLESS、Trojan、Shadowsocks 与 Hysteria 2 代理协议深度解析
description: 全面解析现代代理协议 VLESS、Trojan、Shadowsocks、Hysteria 2 与 AnyTLS 的加解密特点、UDP NAT 类型（FullCone vs Unknown）及客户端内核支持条件。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: 机场用 Shadowsocks 协议是不是就一定比 VLESS 落后或慢？
    a: 不是。如果传输段本身跑在内网 IEPL/IPLC 专线中（本地加密只连接到国内入口机房），Shadowsocks AEAD / 2022 凭借极低的 CPU 加解密开销，在高速吞吐下表现往往非常优秀；而 VLESS + TLS / Reality 则在直连与公网抗探测场景下更具优势。
  - q: 为什么有些测速图最右侧一栏标着 UDP 类型为 FullCone 或 Unknown？
    a: UDP NAT 类型（FullCone / RestrictedCone / Unknown）反映代理节点转发 UDP 流量时能否保持完整地址端口映射。语音通话（Discord/Telegram Call）、部分实时联机游戏和 QUIC (HTTP/3) 高度依赖节点启用 FullCone UDP 转发；标为 Unknown 仅代表该协议或该节点当次未测出或未开启 UDP 穿透。
  - q: 机场切换了 Hysteria 2 或 AnyTLS 协议后，为什么老版本客户端连不上？
    a: 因为 Hysteria 2 基于 QUIC (UDP) 拥塞控制，AnyTLS 则是较新的 TLS 复用协议，老旧停更客户端（如原版 Clash for Windows、旧版 Clash for Android）根本没有对应解析代码。升级至新版 Mihomo (Clash Verge Rev) 或 sing-box 核心客户端即可支持。
---

# VLESS、Trojan、Shadowsocks 与 Hysteria 2 代理协议深度解析

## Answer-First 核心结论

代理协议是客户端与代理服务器之间的**加密封装与握手验证规则**。选择协议不存在“某一种协议永远最快”的神话，核心取决于**传输层环境（专线内网 vs 跨境公网）**与**客户端内核版本**：在专线内网架构下，轻量 **Shadowsocks** 具备极低的 CPU 开销；在通用公网与多中转下，**VLESS** 与 **Trojan** 是主力；在跨洲高丢包弱网下，**Hysteria 2** 基于 QUIC 的主动拥塞控制能够压榨出更高吞吐。

---

## 一、五大主流代理协议横向工程对比

| 协议 | 底层传输与特征 | 加解密 / 握手开销 | 核心优势 | 常见局限与核查点 |
|---|---|---|---|---|
| **Shadowsocks (AEAD / 2022)** | TCP/UDP 轻量流式/对称加密 | **极低**（无完整 TLS 握手负担） | 软路由与千兆内网专线吞吐王者，极省路由器 CPU | 不宜裸跑在恶劣直连公网上；旧版 RC4/CFB 早已淘汰，现应认准 AEAD 或 SS-2022 |
| **VLESS** | Xray / sing-box 无状态轻量协议（常配 TLS / Reality） | 低（取消冗余头部，支持 XTLS/Vision） | 无额外对称密码重复加解密、抗主动探测能力极强 | **旧版原版 Clash（Premium）不支持**，必须使用 Mihomo、Xray 或 sing-box 内核客户端 |
| **Trojan** | 伪装标准 TLS 1.3 HTTPS 会话 | 中等（每次新连接需 TLS 握手） | 握手特征高度贴近正常网页 HTTPS 浏览，生态广泛 | 对服务器时间同步及 TLS 证书完整性极其敏感；设备时钟偏差 >30s 即断连 |
| **Hysteria 2** | **基于 QUIC (UDP)** 主动 Brutal 拥塞控制 | 中高（QUIC 状态维护） | 在 10%–20% 高丢包远端跨洲弱网上带宽利用率远超 TCP | **高度依赖 UDP 通道**，极易遇到校园网、酒店、企业防火墙或晚高峰运营商 **UDP QoS 限速** |
| **AnyTLS** | 新兴 TLS 会话复用与时序抗识别协议 | 低–中 | 改善嵌套 TLS 的指纹与长连接复用效率 | 仅最新版 Mihomo / sing-box 支持，大量旧端导入后节点直接失踪或报错 |

---

## 二、重要警示：协议兼容 ≠ 机场允许第三方订阅！

很多新手看到某家机场介绍页写了 `支持 VLESS / Trojan`，就默认自己手机上的 `Shadowrocket` 或电脑上的 `Clash Verge Rev` 必然能用。这是极其危险的逻辑跳跃：
1. **面板限制大于协议本身：** [隐形人](/brands/invisible) 与 [全球云](/brands/globalcloud) 虽然文档或资料提到协议能力，但明文坚持专属客户端方案、**不释放通用订阅链接**；[快狸](/brands/kuaili) 虽然跑 VLESS，但原档案记录**第三方客户端存在一次性订阅前置条件**。
2. **订阅格式转换误区：** 同一批 `VLESS + Reality` 节点，若机场后端仅提供了 `v2rayN Base64` 格式而没有针对 Clash Meta (`Mihomo`) 的 YAML 字段适配，导入不识别的客户端同样会报错，必须通过客户端内置解析器或核对官方推荐格式导入。

---

## 三、测速截图里的 `UDP 类型`（FullCone vs Unknown）意味着什么？

在 [D-Lab 数据实验室](/lab/) `2026-08-11` 与 `08-19` 测试截图中，最右侧都会有一栏显示 `UDP 类型`：
- **FullCone / RestrictedCone：** 代表该测试工具在该节点协议栈下检测到了可对外穿透的 UDP NAT 映射（常见于 `07-18` 无忧链接及 `08-19` Vless 70 节点图中的大量 `FullCone` 绿字）。这对于 **Telegram / Discord 语音通话、Zoom / Teams 音视频会议、HTTP/3 (QUIC) 加速以及主机联机游戏** 至关重要。
- **Unknown：** 在 08-11 多家 `Shadowsocks` 测试图中普遍可见。它仅说明**当次测速通道未配置或未探测到完整 UDP 转发能力**，绝不意味着浏览器 HTTP/HTTPS 网页浏览、Git 拉取或 4K 视频播放受阻；如果您确实有低延迟实时 UDP 语音需求，应提前向服务商确认目标协议与节点组是否开启 UDP 转发。

---

## 四、常见问题解答（FAQ）

<details open>
<summary><h3>Q1. 机场用 Shadowsocks 协议是不是就一定比 VLESS 落后或慢？</h3></summary>

不是。如果传输段本身跑在内网 IEPL/IPLC 专线中（本地加密只连接到国内入口机房），Shadowsocks AEAD / 2022 凭借极低的 CPU 加解密开销，在高速吞吐下表现往往非常优秀；而 VLESS + TLS / Reality 则在直连与公网抗探测场景下更具优势。

</details>

<details open>
<summary><h3>Q2. 为什么有些测速图最右侧一栏标着 UDP 类型为 FullCone 或 Unknown？</h3></summary>

UDP NAT 类型（FullCone / RestrictedCone / Unknown）反映代理节点转发 UDP 流量时能否保持完整地址端口映射。语音通话（Discord/Telegram Call）、部分实时联机游戏和 QUIC (HTTP/3) 高度依赖节点启用 FullCone UDP 转发；标为 Unknown 仅代表该协议或该节点当次未测出或未开启 UDP 穿透。

</details>

<details open>
<summary><h3>Q3. 机场切换了 Hysteria 2 或 AnyTLS 协议后，为什么老版本客户端连不上？</h3></summary>

因为 Hysteria 2 基于 QUIC (UDP) 拥塞控制，AnyTLS 则是较新的 TLS 复用协议，老旧停更客户端（如原版 Clash for Windows、旧版 Clash for Android）根本没有对应解析代码。升级至新版 Mihomo (Clash Verge Rev) 或 sing-box 核心客户端即可支持。

</details>
