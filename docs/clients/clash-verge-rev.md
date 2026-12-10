---
title: Clash Verge Rev 下载、配置、TUN模式与覆写脚本完整指南
description: 全面讲解 Clash Verge Rev 官方开源入口、Windows/macOS/Linux 架构选择、Mihomo 内核订阅导入、Service Mode TUN 排错、全局覆写脚本实战及常见故障修复。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: Clash Verge Rev 和早已停更的 Clash for Windows、旧版 Clash Verge 有什么关系？
    a: Clash for Windows 与初代 Clash Verge 均已停止官方维护。Clash Verge Rev 是社区接续开发并持续活跃的分支，内置开源 Mihomo (Clash.Meta) 内核，原生支持 VLESS、Hysteria 2 与现代规则集。
  - q: 为什么在 Clash Verge Rev 里导入订阅后显示空白，或者提示 YAML 解析失败？
    a: 常见原因包括：第一，复制的是 Base64 节点列表或 sing-box JSON 链接，而不是机场后台提供的 Clash 专用订阅；第二，正挂着已失效的全局代理拉取订阅导致连接死锁；第三，该机场并不开放第三方通用订阅（如隐形人）。
  - q: Clash Verge Rev 如何做到每次更新订阅后不丢失自定义的 AI 分流规则？
    a: 不要直接修改导入后生成的订阅文件，而应使用“全局扩展配置（Merge）”或“全局扩展脚本（Script）”功能，以覆写形式把 OpenAI / Gemini / Claude 规则追加到规则列表顶部。
  - q: 开启 TUN 模式前提示未安装服务模式怎么办？
    a: 进入左侧“设置 → Clash 设置 → 服务模式（Service Mode）”，点击右侧安装按钮并通过系统管理员/密码授权安装系统服务，待服务状态图标变绿后再开启 TUN 开关。
---

# Clash Verge Rev 客户端完整实战指南：安装、TUN 模式与覆写脚本

## Answer-First 核心结论

**Clash Verge Rev**（官方开源仓库：[github.com/clash-verge-rev/clash-verge-rev](https://github.com/clash-verge-rev/clash-verge-rev){target="_blank" rel="noopener noreferrer"}）是目前 Windows、macOS 与 Linux 桌面端综合维护活跃度最高的开源代理图形前端。它基于 Tauri/Rust 构建，体积轻巧，内置可切换的 **Mihomo（原 Clash.Meta）** 内核，完整支持 VLESS、Trojan、Shadowsocks、Hysteria 2 等现代协议以及系统级 TUN 虚拟网卡。

---

## 一、全平台架构与官方安装包对照表

下载前先核对您的电脑芯片架构与系统环境（仅认准上方官方 GitHub Releases 页面）：

| 操作系统 | 架构与文件名标识 | 安装与系统放行要点 |
|---|---|---|
| **Windows 10/11** | 常规 PC 选 `x64-setup.exe`；骁龙 ARM 选 `arm64-setup.exe` | 安装时如遇 Defender/杀软拦截内核或 Wintun 组件，确认 SHA-256 与官方来源一致后放行；开启 TUN 需管理员安装 Service Mode |
| **macOS** | M 系列芯片选 `aarch64.dmg`；Intel 选 `x64.dmg` | 拖拽到 Applications；首次开启增强模式需前往「系统设置 → 隐私与安全性」点击允许网络扩展 |
| **Linux** | Ubuntu/Debian 选 `.deb`；Fedora 选 `.rpm`；通用 `.AppImage` | 若 `.AppImage` 提示缺乏 FUSE，安装官方源 `libfuse2`；注意桌面环境与 Wayland/X11 兼容性 |

---

## 二、标准订阅导入与分流使用四步走

1. **确认机场支持 Clash 订阅：** 进入 [D-Compatibility 兼容性矩阵](/compatibility/) 确认所购套餐开放 Clash YAML（例如 [光速云](/brands/guangsuyun) 资料支持自研端与 Clash；[隐形人](/brands/invisible) 不提供第三方订阅）。
2. **粘贴订阅链接并更新：** 打开 Clash Verge Rev → 左侧 **「订阅（Profiles）」** → 在顶部输入框粘贴 Clash 订阅 URL → 点击「导入」。如机场提供了专用一键导入链接，点击后会自动拉起软件。
3. **选择规则模式并核对节点：**
   - 切入 **「代理（Proxies）」** 页签，确保顶部运行模式处于 **`规则（Rule）`**（切忌长期停在“全局 Global”消耗国内流量）。
   - 先点击节点测速按钮排查掉临时超时或 `0B` 节点，再根据用途选区（例如用 ChatGPT / Claude / Gemini 优先选新加坡、日本或美国节点，不要硬连受限香港节点）。
4. **开启网络接管：**
   - 仅浏览网页：打开 **「设置」→「系统代理（System Proxy）」**；
   - 需接管 Terminal、Git、Docker、Cursor 或 Claude Code：先点 **「服务模式」** 安装服务并待指示灯变绿，再开启 **「TUN 模式」**。

---

## 三、进阶实战：用“全局扩展脚本（Script）”持久化自定义 AI 与内网分流规则

新手最常踩的一个坑是：在本地手动改了订阅 YAML 文件把 ChatGPT 规则固定到美国节点，结果第二天订阅自动更新，自己写的规则全被机场服务器覆盖清空！

**正确解法：** 在 Clash Verge Rev「订阅」页面中右键全局扩展脚本（**Global Extension Script**），利用 JavaScript 钩子在每次更新订阅后自动把关键规则插入最前方：

```javascript
// Clash Verge Rev 全局扩展脚本示例：优先保证内网直连与 AI 工具固定非香港分组
function main(config) {
  if (!Array.isArray(config.rules)) config.rules = [];
  const customRules = [
    // 示例：将局域网与公司内网后缀强制直连
    "IP-CIDR,192.168.0.0/16,DIRECT,no-resolve",
    "DOMAIN-SUFFIX,local,DIRECT"
  ];
  config.rules = [...customRules, ...config.rules];
  return config;
}
```

> 提醒：如您还需要指定特定 AI 域名走特定节点组，策略组名称必须与您当前机场订阅中实际存在的组名完全一致（可以在「代理」页面查看准确名称）。

---

## 四、常见报错与快速修复对照

- **订阅更新报错 `403 / timeout`：** 首先关闭“系统代理”与“TUN 模式”，确认不是挂着失效节点在拉订阅；若官网域名变更请登录最新备用入口复制新链接（见 [订阅失败排查](/diagnostics/subscription-failed)）。
- **开启 TUN 后部分本地网页反而缓慢：** 检查设置 → Clash 设置 → DNS 配置，若与浏览器自带加密 DNS (DoH) 冲突，尝试在浏览器暂时关闭 DoH 测试。
- **混合端口被占用启动失败：** 若同时装有 v2rayN 或其他代理工具，请彻底退出另一款软件或在设置中将默认的 `7890` 端口修改为其他闲置端口。

---

## 五、常见问题解答（FAQ）

### Q1. Clash Verge Rev 和早已停更的 Clash for Windows、旧版 Clash Verge 有什么关系？
Clash for Windows 与初代 Clash Verge 均已停止官方维护。Clash Verge Rev 是社区接续开发并持续活跃的分支，内置开源 Mihomo (Clash.Meta) 内核，原生支持 VLESS、Hysteria 2 与现代规则集。

### Q2. 为什么在 Clash Verge Rev 里导入订阅后显示空白，或者提示 YAML 解析失败？
常见原因包括：第一，复制的是 Base64 节点列表或 sing-box JSON 链接，而不是机场后台提供的 Clash 专用订阅；第二，正挂着已失效的全局代理拉取订阅导致连接死锁；第三，该机场并不开放第三方通用订阅（如隐形人）。

### Q3. Clash Verge Rev 如何做到每次更新订阅后不丢失自定义的 AI 分流规则？
不要直接修改导入后生成的订阅文件，而应使用“全局扩展配置（Merge）”或“全局扩展脚本（Script）”功能，以覆写形式把 OpenAI / Gemini / Claude 规则追加到规则列表顶部。

### Q4. 开启 TUN 模式前提示未安装服务模式怎么办？
进入左侧“设置 → Clash 设置 → 服务模式（Service Mode）”，点击右侧安装按钮并通过系统管理员/密码授权安装系统服务，待服务状态图标变绿后再开启 TUN 开关。
