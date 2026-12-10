---
title: AI工具大全与知识库（45款工具官方入口、分类、额度与网络条件）
description: 完整导入45款AI工具档案，覆盖八大分类（对话助手、AI编程、AI搜索、绘画、视频、语音、办公与本地AI），明确区分网页订阅、API额度、平台账号政策与网络连接条件。
schemaType: CollectionPage
date: 2026-12-10
updated: 2026-12-10
faqSchema:
  - q: 开通了 ChatGPT Plus 或 Claude Pro 网页版会员，是不是就能直接在终端或第三方软件里免费调用 API？
    a: 不是。绝大多数 AI 厂商将消费者网页版订阅（固定月费）与开发者平台 API（按输入/输出 Token 计量预充值）彻底分开结算。使用 Claude Code、Codex 或第三方客户端调用 API 必须另行在对应开发者后台绑定支付与充值额度。
  - q: 买了支持所谓“AI 解锁”的机场，是否就绝对不会遇到 ChatGPT 或 Claude 封号？
    a: 不能保证。机场仅解决基础跨境网络连接和部分出口地区 IP 条件；AI 平台的账号注册手机号归属、信用卡发卡行地区、浏览器风控指纹以及是否违反使用条款均由平台独立风控判定，机场端绝不承诺购买代理后可绕过账号、年龄或服务地区政策。
  - q: 为什么使用香港节点经常打不开 Gemini 网页或只能用 OpenAI 有限入口？
    a: 主流海外 AI 服务商对服务覆盖地区有明确的合规名单限制，香港地区长期不在部分 AI 产品的官方支持区列表内（如本站 2026-08-19 测试图所反映）。建议在代理客户端分流策略中将 AI 域名优先指向新加坡、日本或美国等支持区节点。
  - q: 本地开源 AI（如 Ollama、LM Studio）和云端大模型有什么不可替代的优势？
    a: 本地部署模型运行在您自己的显卡/统一内存上，数据完全不出局域网，不存在跨境网络延迟与账号地区限制，也不产生按月订阅费用；但在复杂长程推理与顶尖多模态能力上仍需权衡硬件显存开销与参数规模差距。
---

# AI 工具知识中心与实战选型全书（45 款全库）

本知识库是机场端（JichangD）面向开发者、研究人员与内容创作者打造的扩展知识体系。AI 工具能否稳定投入日常生产，取决于**产品形态选择（网页订阅 vs API vs 本地运行）**、**费用额度边界**与**合规的网络及账号环境**三者协同，而不只是随便找一个 AI 网址。

---

## 一、Answer-First 核心治理原则（三大边界绝不越线）

1. **软件、模型、会员与 API 严格分开：** 例如 `Claude` 对话网页、`Claude Code` 终端工具与 `Anthropic API` 分别采用不同计费与限额口径；切勿混为一谈。
2. **网络连接 ≠ 账号与合规资格：** 节点能连通目标官网，仅说明链路可达；是否允许注册、是否触发风控、是否支持特定区域功能仍受平台官方地区/年龄/支付规则约束。
3. **不虚构未核实的额度与测速：** 所有工具均保留源资料中的官方入口与状态说明，不编造“免费无限次调用”等误导词。

---

## 二、八大 AI 分类与核心应用场景导航

| 分类 | 代表收录工具 | 重点研究与选型方向 |
|---|---|---|
| **对话助手** | ChatGPT、Claude、Gemini、Grok、DeepSeek、Kimi | 对比长文档综述、结构化写作与多模态识图；核查支持地区（[助手比较](/ai/assistants-comparison)） |
| **AI 编程开发** | Antigravity、Claude Code、Codex、Cursor、GitHub Copilot | 区分 AI IDE、编辑器扩展与 CLI 代理，配置终端 TUN 代理（[编程专题](/ai/coding-tools)） |
| **AI 搜索与研究** | Perplexity、Consensus、Elicit 等 | 核验引文来源可追溯性，绝不跳过原始论文直接引用生成总结 |
| **AI 绘画与设计** | Midjourney、Canva AI、Ideogram、Flux 等 | 关注免费额度限制、商用版权授权条款与团队协作权限 |
| **AI 视频制作** | Runway、Sora、Kling、Pika 等 | 核查积分消耗速度、生成时长上限与水印去除条件 |
| **AI 语音与音乐** | ElevenLabs、Suno、Udio 等 | 区分非商用体验与商用版权归属（重点核对付费档授权条款） |
| **AI 办公与翻译** | Notion AI、DeepL、Gamma、Otter.ai 等 | 核查文档隐私数据处理政策与团队席位计费方式 |
| **本地 AI 与自动化** | Ollama、LM Studio、Dify、n8n 等 | 适合内网隐私敏感任务与零跨境网络依赖的本地推理和流程编排 |

- 专题深入：[主流对话助手横评](/ai/assistants-comparison) · [AI 编程工具全栈指南](/ai/coding-tools) · [AI 连接报错与额度辨析](/ai/connectivity-and-limits)

---

## 三、交互式 45 款 AI 工具全库检索（含官方入口与 AEO 问答）

<AiToolsHub />

---

## 四、45 款 AI 工具静态全览总表

| 编号 | 工具名称 | 分类 | 提供方 | 官方入口 |
|---|---|---|---|---|
| AI-001 | [ChatGPT](#ai-chatgpt) | 对话助手 | OpenAI | [官方入口](https://chatgpt.com/){target="_blank" rel="noopener noreferrer"} |
| AI-002 | [Claude](#ai-claude) | 对话助手 | Anthropic | [官方入口](https://claude.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-003 | [Gemini](#ai-gemini) | 对话助手 | Google | [官方入口](https://gemini.google.com/){target="_blank" rel="noopener noreferrer"} |
| AI-004 | [Grok](#ai-grok) | 对话助手 | xAI（品牌与主体变化待核验） | [官方入口](https://grok.com/){target="_blank" rel="noopener noreferrer"} |
| AI-005 | [DeepSeek](#ai-deepseek) | 对话助手 | 深度求索 | [官方入口](https://chat.deepseek.com/){target="_blank" rel="noopener noreferrer"} |
| AI-006 | [Kimi](#ai-kimi) | 对话助手 | 月之暗面 | [官方入口](https://www.kimi.com/){target="_blank" rel="noopener noreferrer"} |
| AI-007 | [千问（Qwen）](#ai-qwen) | 对话助手 | 阿里巴巴 | [官方入口](https://www.qianwen.com/){target="_blank" rel="noopener noreferrer"} |
| AI-008 | [豆包](#ai-doubao) | 对话助手 | 字节跳动 | [官方入口](https://www.doubao.com/){target="_blank" rel="noopener noreferrer"} |
| AI-009 | [腾讯元宝](#ai-yuanbao) | 对话助手 | 腾讯 | [官方入口](https://yuanbao.tencent.com/){target="_blank" rel="noopener noreferrer"} |
| AI-010 | [Microsoft Copilot](#ai-microsoft-copilot) | 办公翻译 | Microsoft | [官方入口](https://copilot.microsoft.com/){target="_blank" rel="noopener noreferrer"} |
| AI-011 | [OpenAI Codex](#ai-codex) | 编程开发 | OpenAI | [官方入口](https://github.com/openai/codex){target="_blank" rel="noopener noreferrer"} |
| AI-012 | [Google Antigravity](#ai-antigravity) | 编程开发 | Google | [官方入口](https://antigravity.google/){target="_blank" rel="noopener noreferrer"} |
| AI-013 | [Claude Code](#ai-claude-code) | 编程开发 | Anthropic | [官方入口](https://code.claude.com/docs/en/overview){target="_blank" rel="noopener noreferrer"} |
| AI-014 | [Cursor](#ai-cursor) | 编程开发 | Cursor / Anysphere（主体待核验） | [官方入口](https://cursor.com/){target="_blank" rel="noopener noreferrer"} |
| AI-015 | [GitHub Copilot](#ai-github-copilot) | 编程开发 | GitHub | [官方入口](https://github.com/features/copilot){target="_blank" rel="noopener noreferrer"} |
| AI-016 | [Devin Desktop（原Windsurf）](#ai-devin-desktop) | 编程开发 | Cognition | [官方入口](https://devin.ai/desktop){target="_blank" rel="noopener noreferrer"} |
| AI-017 | [Google AI Studio](#ai-google-ai-studio) | 编程开发 | Google | [官方入口](https://aistudio.google.com/){target="_blank" rel="noopener noreferrer"} |
| AI-018 | [Perplexity](#ai-perplexity) | 搜索研究 | Perplexity | [官方入口](https://www.perplexity.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-019 | [Gemini Notebook（原NotebookLM）](#ai-notebooklm) | 搜索研究 | Google | [官方入口](https://workspace.google.com/products/gemini-notebook/){target="_blank" rel="noopener noreferrer"} |
| AI-020 | [Elicit](#ai-elicit) | 搜索研究 | Elicit | [官方入口](https://elicit.com/){target="_blank" rel="noopener noreferrer"} |
| AI-021 | [Consensus](#ai-consensus) | 搜索研究 | Consensus | [官方入口](https://consensus.app/){target="_blank" rel="noopener noreferrer"} |
| AI-022 | [Midjourney](#ai-midjourney) | 图像设计 | Midjourney | [官方入口](https://www.midjourney.com/){target="_blank" rel="noopener noreferrer"} |
| AI-023 | [ChatGPT Image](#ai-chatgpt-image) | 图像设计 | OpenAI | [官方入口](https://chatgpt.com/){target="_blank" rel="noopener noreferrer"} |
| AI-024 | [Adobe Firefly](#ai-adobe-firefly) | 图像设计 | Adobe | [官方入口](https://firefly.adobe.com/){target="_blank" rel="noopener noreferrer"} |
| AI-025 | [Canva AI](#ai-canva-ai) | 图像设计 | Canva | [官方入口](https://www.canva.com/){target="_blank" rel="noopener noreferrer"} |
| AI-026 | [FLUX](#ai-flux) | 图像设计 | Black Forest Labs | [官方入口](https://bfl.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-027 | [Ideogram](#ai-ideogram) | 图像设计 | Ideogram | [官方入口](https://ideogram.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-028 | [Runway](#ai-runway) | 视频制作 | Runway | [官方入口](https://runway.com/){target="_blank" rel="noopener noreferrer"} |
| AI-029 | [Google Flow](#ai-google-flow) | 视频制作 | Google | [官方入口](https://labs.google/fx/){target="_blank" rel="noopener noreferrer"} |
| AI-030 | [可灵AI](#ai-kling-ai) | 视频制作 | 快手 | [官方入口](https://klingai.com/){target="_blank" rel="noopener noreferrer"} |
| AI-031 | [即梦AI](#ai-jimeng) | 视频制作 | 字节跳动 | [官方入口](https://jimeng.jianying.com/){target="_blank" rel="noopener noreferrer"} |
| AI-032 | [Sora（历史档案）](#ai-sora) | 视频制作 | OpenAI | [官方入口](https://help.openai.com/en/articles/20001152-what-to-know-about-the-sora-discontinuation){target="_blank" rel="noopener noreferrer"} |
| AI-033 | [ElevenLabs](#ai-elevenlabs) | 语音音乐 | ElevenLabs | [官方入口](https://elevenlabs.io/){target="_blank" rel="noopener noreferrer"} |
| AI-034 | [Suno](#ai-suno) | 语音音乐 | Suno | [官方入口](https://suno.com/){target="_blank" rel="noopener noreferrer"} |
| AI-035 | [Udio](#ai-udio) | 语音音乐 | Udio | [官方入口](https://www.udio.com/){target="_blank" rel="noopener noreferrer"} |
| AI-036 | [Notion AI](#ai-notion-ai) | 办公翻译 | Notion | [官方入口](https://www.notion.com/){target="_blank" rel="noopener noreferrer"} |
| AI-037 | [Gamma](#ai-gamma) | 办公翻译 | Gamma | [官方入口](https://gamma.app/){target="_blank" rel="noopener noreferrer"} |
| AI-038 | [DeepL](#ai-deepl) | 办公翻译 | DeepL | [官方入口](https://www.deepl.com/){target="_blank" rel="noopener noreferrer"} |
| AI-039 | [Grammarly](#ai-grammarly) | 办公翻译 | Grammarly（品牌主体待核验） | [官方入口](https://www.grammarly.com/){target="_blank" rel="noopener noreferrer"} |
| AI-040 | [Ollama](#ai-ollama) | 本地与自动化 | Ollama | [官方入口](https://ollama.com/){target="_blank" rel="noopener noreferrer"} |
| AI-041 | [LM Studio](#ai-lm-studio) | 本地与自动化 | LM Studio | [官方入口](https://lmstudio.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-042 | [Hugging Face](#ai-hugging-face) | 本地与自动化 | Hugging Face | [官方入口](https://huggingface.co/){target="_blank" rel="noopener noreferrer"} |
| AI-043 | [OpenRouter](#ai-openrouter) | 本地与自动化 | OpenRouter | [官方入口](https://openrouter.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-044 | [Dify](#ai-dify) | 本地与自动化 | Dify | [官方入口](https://dify.ai/){target="_blank" rel="noopener noreferrer"} |
| AI-045 | [n8n](#ai-n8n) | 本地与自动化 | n8n | [官方入口](https://n8n.io/){target="_blank" rel="noopener noreferrer"} |

---

## 五、常见问题解答（FAQ）

### Q1. 开通了 ChatGPT Plus 或 Claude Pro 网页版会员，是不是就能直接在终端或第三方软件里免费调用 API？
不是。绝大多数 AI 厂商将消费者网页版订阅（固定月费）与开发者平台 API（按输入/输出 Token 计量预充值）彻底分开结算。使用 Claude Code、Codex 或第三方客户端调用 API 必须另行在对应开发者后台绑定支付与充值额度。

### Q2. 买了支持所谓“AI 解锁”的机场，是否就绝对不会遇到 ChatGPT 或 Claude 封号？
不能保证。机场仅解决基础跨境网络连接和部分出口地区 IP 条件；AI 平台的账号注册手机号归属、信用卡发卡行地区、浏览器风控指纹以及是否违反使用条款均由平台独立风控判定，机场端绝不承诺购买代理后可绕过账号、年龄或服务地区政策。

### Q3. 为什么使用香港节点经常打不开 Gemini 网页或只能用 OpenAI 有限入口？
主流海外 AI 服务商对服务覆盖地区有明确的合规名单限制，香港地区长期不在部分 AI 产品的官方支持区列表内（如本站 2026-08-19 测试图所反映）。建议在代理客户端分流策略中将 AI 域名优先指向新加坡、日本或美国等支持区节点。

### Q4. 本地开源 AI（如 Ollama、LM Studio）和云端大模型有什么不可替代的优势？
本地部署模型运行在您自己的显卡/统一内存上，数据完全不出局域网，不存在跨境网络延迟与账号地区限制，也不产生按月订阅费用；但在复杂长程推理与顶尖多模态能力上仍需权衡硬件显存开销与参数规模差距。
