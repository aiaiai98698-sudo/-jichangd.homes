---
title: 系统代理与TUN模式区别：解决已连接但终端/应用不走代理
description: 深入解析代理客户端 System Proxy（应用层监听）与 TUN（三层虚拟网卡）的工作原理、Fake-IP vs Redir-Host 机制、浏览器 DoH 冲突及双层代理避坑。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: 浏览器能正常打开 Google 和 YouTube，为什么 Git、npm、Cursor、Claude Code 还是连不上？
    a: 因为 Windows/macOS 的“系统代理（System Proxy）”只对遵循系统 HTTP/SOCKS 设置的程序（主要是浏览器）生效；绝大多数终端 CLI 工具、开发 IDE 插件与后台进程会忽略系统代理直连公网。解决办法是在客户端安装好服务模式/网络扩展后开启 TUN 模式，或在终端显式设置代理环境变量。
  - q: 开 TUN 模式后为什么有些公司内网系统或者本地 localhost 调试连不上了？
    a: TUN 在网络三层强行接管全部 IP 流量，如果订阅规则或本地路由没有把 10.0.0.0/8、172.16.0.0/12、192.168.0.0/16 与 127.0.0.0/8 加入直连/跳过网段，内网包也会被发往代理节点导致失联。应在配置中保留局域网 CIDR 绕过规则，并在访问特定公司内网时暂时关闭 TUN。
  - q: 为什么明明开了 TUN 模式，有的网页依然解析到了错误的国内 IP 打不开？
    a: 常见原因在于现代浏览器（Chrome / Edge / Firefox）默认启用了“安全 DNS（DNS over HTTPS / DoH）”。开启浏览器内置 DoH 后，浏览器自己绕过系统与 TUN 里的 Fake-IP 解析直接去询问加密 DNS，建议排查期间先在浏览器隐私设置关闭“使用安全 DNS”。
---

# 系统代理与 TUN 模式深层原理：彻底解决“连上却不走代理”

## Answer-First 核心结论

用户日常最常遇到的困惑之一是：“我的客户端节点延迟全绿、浏览器打开 Google 和 YouTube 都丝滑流畅，为什么命令行里的 `git`、`npm`、`docker`、Cursor、Claude Code CLI 或者桌面软件一运行就卡死超时？”

根源在于操作系统应用层的 **“系统代理（System Proxy）”** 与网络层的 **“TUN 虚拟网卡模式”** 管辖范围完全不同。只有理解了它们的接管层级、DNS 嗅探机制（`Fake-IP` vs `Redir-Host`）以及同第三方安全 DNS / 路由器的冲突关系，才能根治“局部断网”与“双层代理”。

---

## 一、三大代理接管方式工程全对比

| 维度 | 系统代理 (`System Proxy`) | `TUN` 虚拟网卡模式 | 终端会话变量 (`http_proxy`) |
|---|---|---|---|
| **所在网络层级** | 应用层（在本地设置 `127.0.0.1:7890` / `7897` 代理地址） | **操作系统三层虚拟网卡（Wintun / Network Extension / utun）** | 仅作用于当前 Shell 进程及其派生子进程 |
| **拦截方式** | **被动配合**（程序主动读系统设置才转走，不读就直接走直连） | **强制路由拦截**（修改本机系统默认路由表，接管所有符合规则的三层 IP 包） | 程序读取 `HTTP_PROXY` / `HTTPS_PROXY` 环境变量 |
| **系统权限要求** | 普通用户身份即可一键开启 | Windows 须先安装 **Service Mode 服务模式**；macOS 须允许 **Network Extension 网络扩展**；Linux 须授予 `CAP_NET_ADMIN` | 无需管理员权限 |
| **真实覆盖软件** | Chrome、Edge、Safari、Firefox 等主流桌面浏览器 | **Terminal、PowerShell、Git、Cargo、pip、Docker CLI、Claude Code、Codex、游戏启动器、UWP 应用** | 只在当前终端窗口内生效，关掉终端即失效 |
| **常见副作用与冲突** | 软件未正常退出直接杀进程/断电时，系统设置里可能残留死端口导致电脑完全打不开国内网页 | 容易与**公司 VPN、网游加速器或局域网 OpenWrt 透明代理**冲突；未绕过私网段时公司内网无法访问 | 若未同步写好 `NO_PROXY=localhost,127.0.0.1`，本地服务调用也会报错 |

---

## 二、手把手设置：何时开 TUN？何时只需设终端环境变量？

### 场景 1｜开发者临时只需要让终端/Git/CLI 走代理（不开全局 TUN）
如果您平时公司有办公 VPN 或本地运行了精细 Docker 网络不想动三层路由，可以直接在客户端开启普通“系统代理”，然后向当前命令行窗口注入会话级端口变量（端口按客户端实际混合端口填写，如 Clash Verge Rev 常见为 `7897`，v2rayN 常见为 `10808` / `10809`）：
```bash
# macOS / Linux (zsh / bash)
export https_proxy=http://127.0.0.1:7897 http_proxy=http://127.0.0.1:7897 all_proxy=socks5://127.0.0.1:7897
export no_proxy="localhost,127.0.0.1,::1,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16"
```
```powershell
# Windows PowerShell
$env:HTTP_PROXY="http://127.0.0.1:7897"
$env:HTTPS_PROXY="http://127.0.0.1:7897"
```

### 场景 2｜期望 IDE 插件、游戏客户端或全部桌面软件全自动走分流
必须在代理客户端内启用 **TUN 虚拟网卡**：
1. 在 **Windows** 下打开 Clash Verge Rev 等客户端 → 点击侧边栏或设置里的 **Service Mode（服务模式）→ Install 安装服务** → 再打开 **TUN 模式** 开关；
2. 在 **macOS** 下开启 TUN 时，进入 `系统设置 → 隐私与安全性` 点击允许系统扩展加载，或在 `网络 → VPN 与过滤` 中同意添加虚拟接口；
3. 务必确认配置里开启了 `auto-route` 与 `auto-detect-interface` 且保留了局域网私有 CIDR 网段（`10.0.0.0/8`、`172.16.0.0/12`、`192.168.0.0/16`）与环回地址直连。

---

## 三、彻底消除三类顽固暗坑

1. **浏览器内置“安全 DNS (DoH)”导致规则失灵：** Chrome / Edge 新版常在隐私设置中默认开启“使用安全 DNS”。它会绕开本机系统 DNS 和客户端里的 `Fake-IP` 拦截器，直接向外请求加密解析。遇到明明挂着代理却打不开网页或分流失效，优先关掉浏览器的内置 DoH 再试。
2. **分清 `Fake-IP` (`198.18.0.0/16`) 与 `Redir-Host`：** `Fake-IP` 收到域名请求立即在本地返回假私有 IP 并记录映射，完全屏蔽本地 DNS 污染且首跳响应极快，是日常使用最优解；但极少数依赖真实局域网回环或特殊联机检测的程序认不惯 `198.18.x.x`，可将特定域名放进 `fake-ip-filter` 直连解析名单。
3. **绝对禁止叠加“双层代理”：** 在 OpenWrt 软路由已经开启全局透明代理的 Wi-Fi 下使用电脑时，**请务必关掉电脑本地客户端的系统代理和 TUN**；同理，在 Windows 上也不要同时运行两个代理客户端加上网游加速器，多重虚拟网卡互抢路由表必然造成严重丢包甚至蓝屏。更多单平台详细操作请参阅 [Windows 指南](/devices/windows)、[macOS 指南](/devices/macos) 与 [AI 编程联网攻略](/ai/coding-tools)。

---

## 四、常见问题解答（FAQ）

<details open>
<summary><h3>Q1. 浏览器能正常打开 Google 和 YouTube，为什么 Git、npm、Cursor、Claude Code 还是连不上？</h3></summary>

因为 Windows/macOS 的“系统代理（System Proxy）”只对遵循系统 HTTP/SOCKS 设置的程序（主要是浏览器）生效；绝大多数终端 CLI 工具、开发 IDE 插件与后台进程会忽略系统代理直连公网。解决办法是在客户端安装好服务模式/网络扩展后开启 TUN 模式，或在终端显式设置代理环境变量。

</details>

<details open>
<summary><h3>Q2. 开 TUN 模式后为什么有些公司内网系统或者本地 localhost 调试连不上了？</h3></summary>

TUN 在网络三层强行接管全部 IP 流量，如果订阅规则或本地路由没有把 10.0.0.0/8、172.16.0.0/12、192.168.0.0/16 与 127.0.0.0/8 加入直连/跳过网段，内网包也会被发往代理节点导致失联。应在配置中保留局域网 CIDR 绕过规则，并在访问特定公司内网时暂时关闭 TUN。

</details>

<details open>
<summary><h3>Q3. 为什么明明开了 TUN 模式，有的网页依然解析到了错误的国内 IP 打不开？</h3></summary>

常见原因在于现代浏览器（Chrome / Edge / Firefox）默认启用了“安全 DNS（DNS over HTTPS / DoH）”。开启浏览器内置 DoH 后，浏览器自己绕过系统与 TUN 里的 Fake-IP 解析直接去询问加密 DNS，建议排查期间先在浏览器隐私设置关闭“使用安全 DNS”。

</details>
