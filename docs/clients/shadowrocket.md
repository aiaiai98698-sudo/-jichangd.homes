---
title: Shadowrocket（小火箭）官方合规获取、订阅配置与iOS分流实战全指南
description: 详尽解析 iOS/iPadOS 客户端 Shadowrocket 的官方 App Store 购买要求、与 Stash/Quantumult X/sing-box 对比、全局路由三模式区别、节点测速及内存防闪退技巧。
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: Shadowrocket 官方正版在哪里购买和下载，价格是多少？
    a: Shadowrocket 仅通过苹果官方 App Store 分发（支持对应商店地区一次性买断），具体标价以 Apple App Store 商店实时显示为准。请仅使用您个人合法拥有的账户购买，切勿登录任何共享 Apple ID 或下载非商店企业签安装包。
  - q: Shadowrocket 首页“全局路由”里的“配置”“代理”“直连”“场景”四个选项怎么选？
    a: 日常强烈建议始终设为“配置（Config）”，这样软件才会按照分流规则让国内直连、海外走代理；“代理（Proxy）”会让全部国内 App 强行绕道海外并浪费流量；“直连（Direct）”则会暂停所有代理转发。
  - q: Shadowrocket 导入机场订阅后一直转圈或者提示不支持怎么办？
    a: 先核查机场本身是否允许第三方订阅（如隐形人不提供第三方导入，快狸有特定套餐限制）；其次在 Shadowrocket 设置 → 订阅里确认未打开冲突的代理死循环；若是新版机场协议（如 Hysteria 2/AnyTLS），请确保从 App Store 将 Shadowrocket 更新到最新版本。
  - q: Shadowrocket 和 Stash、Quantumult X 相比有什么明显优缺点？
    a: Shadowrocket 价格相对亲民、兼容几乎所有老旧和新版机场格式、内存占用极低；Stash 原生适配 Clash Meta YAML 语法适合桌面 Clash 党无缝同步；Quantumult X 强在重写脚本与颜值策略组定制，但配置学习成本更高。
---

# Shadowrocket（小火箭）官方合规、配置与分流实战指南

## Answer-First 核心结论

**Shadowrocket**（官方入口：[App Store](https://apps.apple.com/us/app/shadowrocket/id932747118){target="_blank" rel="noopener noreferrer"}）长期以来都是 iPhone 与 iPad 上机场兼容率最高、运行最轻省的规则代理客户端之一。它同时支持单节点 URI 链接（VMess / VLESS / Trojan / Shadowsocks / Hysteria 2）、Base64 订阅以及常见规则配置导入。

使用前请牢记两项原则：**第一，只用本人合法 App Store 账户正版买断，绝不碰共享 Apple ID；第二，首页“全局路由”务必保持在「配置（Config）」模式下使用**。

---

## 一、安全获取与版本生态对比

如果您还没决定购买哪款 iOS 客户端，先看这张横向定位表（全部需在个人合法商店环境获取）：

| 客户端 | 授权形态 | 机场通用订阅兼容度 | 学习门槛 | 适合用户 |
|---|---|---|---|---|
| **Shadowrocket** | App Store 一次性买断 | **极高**（URI / 订阅 / 基础规则通吃） | 低 | 90% 常规 iPhone/iPad 机场用户首选 |
| **[Stash](/clients/#stash)** | App Store 买断 / 授权 | 高（专注 Clash YAML 语法） | 中低 | 桌面用 Clash Verge Rev / OpenClash 想统一配置的用户 |
| **[Quantumult X](/clients/#quantumult-x)** | App Store 买断 | 需适配或转换规则格式 | 中高 | 喜欢请求重写（Rewrite）、JS 脚本与复杂 UI 策略组的进阶玩家 |
| **[sing-box for iOS](/clients/#sing-box-ios) / [Streisand](/clients/#streisand)** | App Store 免费上架 | 分别适配 sing-box JSON / 多协议链接 | 中/低 | 希望零软件购置费先试用正版通道的用户 |

> 再次提醒：切勿在任何网站购买“共享美区账号下载小火箭”，对方一旦在后台修改密码或启用锁定模式，整部 iPhone 的个人数据安全都会受威胁。

---

## 二、Shadowrocket 导入订阅与分流四步实操

1. **验证机场订阅权限：** 登录支持第三方订阅的机场官网面板（如 [光速云](/brands/guangsuyun) 资料支持 Shadowrocket 订阅），复制 Shadowrocket / 通用订阅链接。
2. **添加订阅：**
   - 打开 Shadowrocket，点击右上角 `+` 号；
   - 类型选择 **「Subscribe」**；
   - 在 URL 栏粘贴链接，备注填入品牌简称（例如 `GSY`），点击右上角「存储」。
   - 如果机场控制台提供“一键导入 Shadowrocket”按钮，在 Safari 点击后授权跳转导入亦可。
3. **检查「全局路由」模式（极重要）：**
   - **`配置`（推荐默认）：** 严格遵循分流规则文件，国内 App（微信、银行、本地视频）直连，海外目标走节点；
   - **`代理`：** 全手机流量无差别走海外节点（仅用于临时排查分流规则是否漏掉某个海外域名，用完马上切回配置）；
   - **`直连`：** 等效暂停代理，用于确认国内直连连通性。
4. **节点测速与选择：** 点击“连通性测试”，观察实际可用延迟（如 2026-08-11 截图所示，部分节点可能存在临时 `0B`/超时，避开异常节点；使用 ChatGPT/Gemini 选新加坡/日本/美国节点）。

---

## 三、iOS 端内存上限与后台防断连细节

- **避免加载臃肿超大规则集：** 如 [iOS 设备专题](/devices/ios) 所述，苹果系统对网络扩展后台进程施加约 50MB 的严格内存上限。尽量选用机场默认自带规则或轻量精简分流规则（如常见白名单/黑名单基础配置），不要往小火箭里一次性塞入十几万条无用正则。
- **打开订阅自动更新：** 在 Shadowrocket 底部进入「设置 → 订阅」，开启“打开时更新”或“后台自动更新”（注意不要将更新频率设成过于激进的高频轮询）。
- **避免同时开多款同类网络软件：** 如手机里同时装了其他加速器、公司 VPN 描述文件或开启了系统自带 iCloud 专用代理，可能会触发隧道抢占，排查网络故障时应保持单一通道。

---

## 四、常见问题解答（FAQ）

### Q1. Shadowrocket 官方正版在哪里购买和下载，价格是多少？
Shadowrocket 仅通过苹果官方 App Store 分发（支持对应商店地区一次性买断），具体标价以 Apple App Store 商店实时显示为准。请仅使用您个人合法拥有的账户购买，切勿登录任何共享 Apple ID 或下载非商店企业签安装包。

### Q2. Shadowrocket 首页“全局路由”里的“配置”“代理”“直连”“场景”四个选项怎么选？
日常强烈建议始终设为“配置（Config）”，这样软件才会按照分流规则让国内直连、海外走代理；“代理（Proxy）”会让全部国内 App 强行绕道海外并浪费流量；“直连（Direct）”则会暂停所有代理转发。

### Q3. Shadowrocket 导入机场订阅后一直转圈或者提示不支持怎么办？
先核查机场本身是否允许第三方订阅（如隐形人不提供第三方导入，快狸有特定套餐限制）；其次在 Shadowrocket 设置 → 订阅里确认未打开冲突的代理死循环；若是新版机场协议（如 Hysteria 2/AnyTLS），请确保从 App Store 将 Shadowrocket 更新到最新版本。

### Q4. Shadowrocket 和 Stash、Quantumult X 相比有什么明显优缺点？
Shadowrocket 价格相对亲民、兼容几乎所有老旧和新版机场格式、内存占用极低；Stash 原生适配 Clash Meta YAML 语法适合桌面 Clash 党无缝同步；Quantumult X 强在重写脚本与颜值策略组定制，但配置学习成本更高。
