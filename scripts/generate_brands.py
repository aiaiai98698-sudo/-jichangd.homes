#!/usr/bin/env python3
"""
Generate original, archetype-differentiated, evidence-grounded Markdown review pages
for the 33 non-primary brands in data/brands.json (preserving docs/brands/guangsuyun.md).
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
BRANDS_DIR = os.path.join(ROOT, "docs", "brands")


def yaml_escape(s: str) -> str:
    s = s.replace("\n", " ").strip()
    s = s.replace('"', '\\"')
    return f'"{s}"'


def clamp_desc(desc: str, limit: int = 152) -> str:
    desc = " ".join(desc.split())
    if len(desc) <= limit:
        return desc
    cut = desc[:limit]
    for sep in ("。", "；", "，", " "):
        idx = cut.rfind(sep)
        if idx >= 80:
            return cut[: idx + (1 if sep == "。" else 0)].rstrip("，； ") + ("。" if sep != "。" else "")
    return cut.rstrip("，； ") + "。"


def compute_nominal_note(p: dict) -> str:
    price = p.get("priceCny")
    gb = p.get("trafficGb")
    cyc = p.get("billingCycle")
    if price is None or not gb or gb <= 0:
        return "缺少完整总价或额度，不计算"
    if cyc == "monthly":
        return f"约 ¥{price / gb:.3f}/GB"
    if cyc == "quarterly":
        tot = gb * 3 if "月" in p.get("resetCycle", "") else gb
        return f"约 ¥{price / tot:.3f}/GB（季内名义总额 {tot}GB）"
    if cyc == "semiannual":
        tot = gb * 6 if "月" in p.get("resetCycle", "") else gb
        return f"约 ¥{price / tot:.3f}/GB（半年名义总额 {tot}GB）"
    if cyc == "yearly":
        tot = gb * 12 if "月" in p.get("resetCycle", "") else gb
        return f"折合 ¥{price / 12:.2f}/月 · 名义 ¥{price / tot:.3f}/GB"
    if cyc == "one_time":
        return f"约 ¥{price / gb:.3f}/GB（一次性总额）"
    return "见原表条件"


def get_archetype(b: dict, compat: dict, ev_list: list) -> str:
    slug = b["id"]
    if b.get("isHistorical"):
        return "historical"
    if compat.get("clash") == "not_supported" or compat.get("selfClient") == "exclusive_only" or slug in {"invisible", "flycat", "globalcloud", "sogoyun", "tiziyun", "worryfree", "flashleap"}:
        return "proprietary"
    if ev_list and ("IEPL" in (b.get("networkSummary") or "") or "IPLC" in (b.get("networkSummary") or "") or slug in {"breezenet", "xingdaomeng", "u1s1", "weitu", "ermaoyun", "yifanyun", "xiaoming-cloud"}):
        return "measured_iepl"
    if slug in {"roxi", "kuaili", "twilight", "jilianyun", "guangnianti", "speedworld", "dalaoyun"}:
        return "device_conditional"
    return "standard_catalog"


def get_section_headings(b: dict, arch: str, has_ev: bool) -> dict:
    name = b["name"]
    if arch == "historical":
        return {
            "h1_sec": f"{name} 历史快照核心结论与风险提示",
            "h2_sec": "历史套餐价目表与折算参考",
            "h3_sec": "历史线路标注、协议档案与订阅限制",
            "h4_sec": "历史快照与未核验性能说明",
            "h5_sec": "设备兼容性边界与当前替代对照要点",
            "h6_sec": f"关于 {name} 历史记录的常见问题",
            "h7_sec": "原始档案溯源与延伸对比入口",
        }
    if arch == "proprietary":
        return {
            "h1_sec": f"{name} 客户端策略与选型核心结论",
            "h2_sec": "计费周期、实际付款与单位流量成本",
            "h3_sec": "专属客户端限制与多终端兼容后果",
            "h4_sec": "节点实测原图拆解与样本局限" if has_ev else "实测样本缺失说明与官方宣传边界",
            "h5_sec": "六大设备平台适配评估与购前核查清单",
            "h6_sec": f"{name} 专属客户端与资费常见疑问（FAQ）",
            "h7_sec": "资料依据、优惠入口与同生态对照",
        }
    if arch == "measured_iepl":
        return {
            "h1_sec": f"{name} 专线资料、实测表现与购买判断",
            "h2_sec": "全周期报价表与名义每 GB 成本核算",
            "h3_sec": "传输架构、核心协议与订阅导入条件",
            "h4_sec": "08-11 实测截图读取指南与单日样本限制",
            "h5_sec": "多端环境适配矩阵与下单前自检项",
            "h6_sec": f"{name} 实测、流量与客户端 FAQ",
            "h7_sec": "数据来源、邀请码及同梯队横向入口",
        }
    if arch == "device_conditional":
        return {
            "h1_sec": f"{name} 核心定位、条件约束与首屏结论",
            "h2_sec": "各档位价格明细与周期现金流对比",
            "h3_sec": "并发设备数、第三方订阅门槛与协议核实",
            "h4_sec": "证据归档解读与未测字段边界" if has_ev else "公开资料依据与晚高峰待核实项目",
            "h5_sec": "分平台实操适配分析（桌面 / 移动 / 软路由）",
            "h6_sec": f"{name} 计费规则与兼容条件解答（FAQ）",
            "h7_sec": "官方入口、优惠说明与可比品牌索引",
        }
    # standard_catalog (diversified wording)
    return {
        "h1_sec": f"{name} 品牌资料摘要与实操建议",
        "h2_sec": "套餐定价明细与计费口径对照",
        "h3_sec": "线路协议记录、软件支持与适用场景",
        "h4_sec": "关联实测截图与数据置信度" if has_ev else "性能测试空白说明与购前验证方法",
        "h5_sec": "分操作系统适应性及买前风险核查",
        "h6_sec": f"{name} 资费、线路与售后疑问汇总（FAQ）",
        "h7_sec": "档案出处与全站关联检索",
    }


def build_brand_specific_angle(b: dict, compat: dict) -> str:
    bid = b["id"]
    custom_angles = {
        "twilight": "暮光加速在资料中呈现出明显的多周期与不限时跨度（9 档记录），且重点提及 BGP 智能调度与大流量选择。阅读本档案时，建议重点核对周期套餐每月流量是否结转，以及不限时档位的实际总价与单 GB 成本差异。",
        "flycat": "飞猫云资料突出“专属客户端”与“84 元学生版”入门定位。需要注意的是，第三方通用客户端（如 Clash / Shadowrocket）兼容性在现有资料中仍属未知；如果您依赖软路由或第三方开源客户端，购买前必须先向官方确认是否开放订阅链接。",
        "breezenet": "微风网络拥有相对完整的价目表记录（6 档）与“清风年付”定位，线路与协议资料标注 VLESS。消费者应重点核对其不同版本之间的设备与速率差异，并结合站内 2026-08-11 实测截图观察实际延迟与异常节点分布。",
        "dalaoyun": "大佬云仅在基础资料中给出“年付折合约 5.6 元/月、60GB/月”及优惠码 `dly888`（季付及以上 7 折），缺少完整总价表与客户端细节。因此在本站成本计算器中，对其未提供真实年付总额的记录拒绝反推假单价，购前须实查结账总价。",
        "xingdaomeng": "星岛梦的资料核心围绕 9 档产品、全节点 1 倍率与多设备支持展开，同时站内附有 2026-08-11 测速截图证据。对比同类多档位品牌时，应重点核查低价档与高价档的峰值带宽、地区覆盖是否完全一致。",
        "jilianyun": "极连云在资料中以“18 元 100GB”月付作为主要切入点，线路资料列有 IEPL。尽管与光年梯同处 18 元入门价格带，但两者的客户端兼容条件与节点表现均需独立核对，不能因为同价位或同标注线路直接等价。",
        "speedworld": "速界重点定位在 25 元/月 150GB 与 VLESS 协议及 AI 办公需求。由于任何机场的 AI 可用性均受出口 IP 类型与目标平台账号地区风控双重影响，建议结合其地区覆盖资料谨慎评估。",
        "invisible": "隐形人是清单中极少数明确标明仅提供专属客户端、不提供第三方订阅导入的品牌。虽然其资料列有 IPLC 线路与 24 元 144GB 方案，但如果您计划在 OpenWrt 软路由、Shadowrocket 或 Clash Verge Rev 上使用，则本品牌与您的设备条件存在直接兼容冲突。",
        "u1s1": "U1S1 重点聚焦 IPLC 专线、20 元 120GB 入门与最高 1500GB 大流量方案，同时配备 2026-08-11 节点测速截图。大流量重度用户需同时核算流量倍率规则与夜间并发表现。",
        "weitu": "唯兔云采用 Trojan 协议为主的架构资料，价格包含 19.9 元常规档与限量年付活动（10 档记录），并附有 2026-08-11 测速截图。留意限量或活动套餐的续费价格是否与首购价一致。",
        "guangnianti": "光年梯以 18 元 110GB、IEPL 与 VLESS 为主要资料标签，与极连云价格相近。购买前仍需独立核实其客户端兼容列表与实际可用节点数量。",
        "kuaili": "快狸虽然有 15 元起的五档月付方案，但原始资料明确提示第三方客户端存在一次性订阅等特定条件，因此绝对不能默认全部月付套餐均可直接导入 Clash 或 Shadowrocket。此外，原始文本中曾出现重复协议头笔误，本站已规范为单协议头并保留记录。",
        "ermaoyun": "二猫云包含 20 元 130GB 月付、89 元年付以及定制客户端资料，并附有 2026-08-11 实测截图。年付低单价吸引预算型用户，但仍建议先通过月付验证本地宽带延迟表现。",
        "roxi": "Roxi 的显著特征在于清晰的设备并发阶梯与免费体验档：资料明确写出免费档 1 台（5Mbps）、VIP 3 台（300GB/月，500M IEPL）与 SVIP 5 台（800GB/月，1000M 及住宅家宽权益），并提及 48 小时退款与邀请码 `leon`。但具体支持客户端名称与协议类型尚未给出，购买前务必核实。",
    }
    if bid in custom_angles:
        return custom_angles[bid]
    if b.get("isHistorical"):
        return f"{b['name']}在本次资料审计中被归类为含历史档案品牌（{b['archiveStatus']}）。文中展示的多周期价格与产品名称均源自历史快照或旧版记录，不代表当前仍在正常销售或运营，仅供历史对照与风险研究参考。"
    return f"{b['name']}属于本站收录的 19 家扩展机场品牌之一，核心研究线索为「{b['researchFocus']}」。由于部分字段尚处于品牌资料或待核实阶段（{compat.get('note', '客户端待核实')}），阅读时请重点区分已记录价格与尚待核查的使用条件。"


def build_pricing_cost_insight(b: dict) -> str:
    name = b["name"]
    plans = b.get("plans", [])
    if not plans:
        return f"当前原始资料尚未收录 {name} 的完整多档数字价格表，仅存在文字性定价描述。购买前务必登录官网结算页核实真实月付、年付应付总额、重置周期与手续费，避免将文字简介中的折算单价误当成可按月购买的实际账单。"

    monthly = [p for p in plans if p.get("billingCycle") == "monthly" and p.get("priceCny") is not None]
    yearly = [p for p in plans if p.get("billingCycle") == "yearly" and p.get("priceCny") is not None]
    one_time = [p for p in plans if p.get("billingCycle") == "one_time" and p.get("priceCny") is not None]

    parts = [f"{name} 当前档案共提取 {len(plans)} 条规范化套餐记录。"]
    if monthly:
        m_min = min(monthly, key=lambda x: x["priceCny"])
        m_max = max(monthly, key=lambda x: x["priceCny"])
        if m_min["id"] == m_max["id"]:
            parts.append(f"在已知月付档中，主力入口为「{m_min['name']}」（实付 {m_min['priceDisplay']}，流量 {m_min['trafficDisplay']}），{compute_nominal_note(m_min)}。")
        else:
            parts.append(f"在已知月付档中，价格跨度从入门「{m_min['name']}」（{m_min['priceDisplay']} / {m_min['trafficDisplay']}）至高配「{m_max['name']}」（{m_max['priceDisplay']} / {m_max['trafficDisplay']}）。")
    if yearly:
        y_min = min(yearly, key=lambda x: x["priceCny"])
        parts.append(f"年付序列最低实付为「{y_min['name']}」（{y_min['priceDisplay']}，{compute_nominal_note(y_min)}）；请注意年付需一次性支付全年现金且月内流量通常按月重置，切勿把折算月价混同于可随时停付的月付成本。")
    if one_time:
        o_min = min(one_time, key=lambda x: x["priceCny"])
        parts.append(f"一次性不限时档位以「{o_min['name']}」（{o_min['priceDisplay']} / {o_min['trafficDisplay']}）为代表，其核心价值在于低频备用不浪费，但仍依赖服务商持续运营而非永久承诺。")
    parts.append("如果官网存在多倍率节点（如 2x、3x 或 5x IPLC 专线），实际可用 GB 额度应按名义流量除以对应倍率计算。")
    return "".join(parts)


def build_platform_matrix(b: dict, compat: dict) -> str:
    name = b["name"]
    clash = compat.get("clash", "unknown")
    sr = compat.get("shadowrocket", "unknown")
    self_cli = compat.get("selfClient", "unknown")
    note = compat.get("note", "") or b.get("clientSummary", "待核实")

    is_exclusive = clash == "not_supported" or self_cli == "exclusive_only"
    is_conditional = clash == "conditional" or sr == "conditional" or b["id"] == "kuaili"

    if is_exclusive:
        win_mac = "仅依赖品牌专属客户端运行，需确认官方是否提供当前系统架构（ARM64/Apple Silicon）安装包与卸载清理机制"
        mobile = "移动端通常受限于企业证书分发或 TestFlight/专属客户端，iOS 端易受系统签名与后台断流约束"
        linux_router = "不兼容 OpenWrt 软路由（OpenClash/PassWall2/HomeProxy）及 Linux 无头终端，无法导出标准通用订阅"
    elif is_conditional:
        win_mac = f"第三方订阅存在前置条件（{note}）；未满足条件前建议先按专属端或单设备前提测试"
        mobile = f"Shadowrocket / Clash Meta 导入需对照官网最新套餐权限；部分低价月付档可能未开放通用订阅"
        linux_router = "软路由与 Linux 终端仅建议在确认当前所购套餐明确包含标准 Clash/Mihomo 订阅后再部署"
    elif clash in ("vendor_reported", "verified") or sr in ("vendor_reported", "verified"):
        win_mac = "资料提及第三方客户端导入或兼容能力，建议使用 Clash Verge Rev / v2rayN 并开启规范订阅解析核对节点"
        mobile = "Android（FlClash / v2rayNG）与 iOS（Shadowrocket / Stash）可优先对照官方教程核对节点协议支持度"
        linux_router = "Linux 桌面与 OpenWrt 插件支持取决于机场下发的实际配置文件格式（Clash Meta YAML / sing-box）及内核匹配"
    else:
        win_mac = f"当前客户端支持明细处于「{note}」状态，建议先看官网下载中心列表再决定"
        mobile = "iOS（需正版外区 Apple ID 购置 Shadowrocket 等工具）与 Android 设备兼容性须下单前联系客服核实"
        linux_router = "在未确认提供标准 YAML/Base64 订阅链接之前，不应预设可用于 OpenWrt 或服务器 CLI 环境"

    return f"""| 使用平台 | 典型软件代表 | 结合 {name} 资料的适配判断与实操提醒 |
|---|---|---|
| Windows / macOS | Clash Verge Rev / v2rayN / 自研客户端 | {win_mac} |
| Android / iPhone (iOS) | v2rayNG / FlClash / Shadowrocket / 自研 App | {mobile} |
| Linux / OpenWrt 软路由 | v2rayA / OpenClash / PassWall2 / Nikki | {linux_router} |"""


def build_checklist(b: dict, ev_list: list, compat: dict) -> str:
    name = b["name"]
    missing = ", ".join(b.get("missingFields", [])) or "部分细项待动态核实"
    coupon = f"`{b['couponCode']}`（{b.get('couponNote') or '按结账页说明'}）" if b.get("couponCode") else "当前档案无可用公开优惠码"
    ev_tip = f"本站已归档 {len(ev_list)} 份关联截图证据，购前建议重点比对晚高峰时间段与低速节点数量。" if ev_list else "目前缺少针对该品牌的实测截图档案，强烈建议先按最小周期（如月付或按次测试）验证本地宽带兼容性。"
    return f"""1. **核实实时在售与价表变化**：原始清单价格反映档案录入时点快照，请点击注册入口核对最新币种、汇率折算与支付手续费。
2. **明确客户端兼容阈值**：本品牌当前兼容记录为「{compat.get('note') or b.get('clientSummary') or '待核实'}」。若您的主力设备为 iOS 或路由器，下单前务必确认无需折腾企业签名且支持目标客户端。
3. **核对优惠适用边界**：{coupon}。注意长周期折扣（年付/两年付）通常不可与新手一次性优惠码叠加。
4. **审视缺失字段与盲区**：当前档案标注待确认或缺失维度包括：{missing}；切勿假定缺失参数等同于无限设备或原生住宅解锁。
5. **证据与风险止损**：{ev_tip}（详见 [风险情报中心](/intel/) 与 [购前评测方法论](/methodology/)）。"""


def diversify_qa(b: dict, qa_list: list) -> list:
    """Replace repetitive Q4-Q6 templates with brand-specific natural questions while preserving exact verified answers."""
    name = b["name"]
    arch = b.get("_arch", "standard_catalog")
    out = []
    for idx, qa in enumerate(qa_list, 1):
        q = qa["question"]
        a = qa["answer"]
        if idx == 4:
            if arch == "historical":
                q = f"{name} 这份历史档案适合哪类读者用于对照研究？"
            elif arch == "proprietary":
                q = f"对于注重免配置客户端体验的用户，评估 {name} 前需要先确认哪些使用边界？"
            elif arch == "measured_iepl":
                q = f"结合专线标注与实测档案，{name} 主要对应哪些网络使用场景？"
            elif arch == "device_conditional":
                q = f"在购买 {name} 前，不同设备规模的用户该如何判断自身是否匹配？"
            else:
                q = f"当前资料条件下，{name} 的套餐定位与门槛主要面向哪类需求？"
        elif idx == 5:
            if arch == "historical":
                q = f"{name} 历史资料中记录的线路技术、协议及客户端限制有哪些值得留意？"
            elif arch == "proprietary":
                q = f"{name} 对第三方软件（Clash / Shadowrocket）和传输线路的明确态度是什么？"
            elif arch == "measured_iepl":
                q = f"{name} 公开资料里标注了什么传输架构、协议与软件兼容状态？"
            elif arch == "device_conditional":
                q = f"{name} 的传输线路声明与设备并发/订阅导入规则具体是如何记载的？"
            else:
                q = f"从协议标注、线路背景与软件接入角度看，{name} 已知哪些关键信息？"
        elif idx == 6:
            if arch == "historical":
                q = f"若想找与 {name} 同价格带或相近客户端策略的现行参考品牌，建议看哪几家？"
            elif arch == "proprietary":
                q = f"评估专属客户端或相近资费梯队时，建议把 {name} 和哪几个品牌放在一起比价？"
            elif arch == "measured_iepl":
                q = f"在同档位专线与实测品牌矩阵中，{name} 常见对比对象有哪些？"
            elif arch == "device_conditional":
                q = f"横向对照流量额度与并发权益时，建议优先将 {name} 与哪些机场比较？"
            else:
                q = f"消费者在做多品牌交叉核验时，可以把 {name} 和哪几家品牌列为对照？"
        out.append({"question": q, "answer": a})
    return out


def main():
    with open(os.path.join(DATA_DIR, "brands.json"), encoding="utf-8") as f:
        brands = json.load(f)
    with open(os.path.join(DATA_DIR, "evidence.json"), encoding="utf-8") as f:
        evidence = json.load(f)
    with open(os.path.join(DATA_DIR, "compatibility.json"), encoding="utf-8") as f:
        compat_list = json.load(f)

    compat_map = {c["brandId"]: c for c in compat_list}
    ev_map = {}
    for e in evidence:
        ev_map.setdefault(e["brandId"], []).append(e)

    generated = 0
    for b in brands:
        slug = b["id"]
        if slug == "guangsuyun":
            continue

        compat = compat_map.get(slug, {})
        ev_list = ev_map.get(slug, [])
        arch = get_archetype(b, compat, ev_list)
        b["_arch"] = arch
        headings = get_section_headings(b, arch, bool(ev_list))

        title = b["seo"]["title"] or f"{b['name']}机场评测与套餐价格"
        title = title.replace("｜机场端 JichangD", "").strip()
        if len(title) > 47:
            title = title[:47].rstrip("：、， ")
        raw_desc = b["seo"]["description"] or f"{b['name']}机场档案评测：{b['researchFocus']}。"
        desc = clamp_desc(raw_desc, 152)
        h1 = b["seo"]["h1"] or f"{b['name']}机场品牌档案与购买核查：{b['researchFocus']}"

        qa_items = diversify_qa(b, b.get("qa", []))
        faq_yaml_lines = []
        for qa in qa_items:
            faq_yaml_lines.append(f"  - q: {yaml_escape(qa['question'])}")
            faq_yaml_lines.append(f"    a: {yaml_escape(qa['answer'])}")
        faq_yaml = "\n".join(faq_yaml_lines)

        plan_rows = []
        for p in b.get("plans", []):
            plan_rows.append(
                f"| {p['name']} | {p['billingCycleLabel']} | {p['priceDisplay']} | {p['trafficDisplay']} | {p['resetCycle']} | {compute_nominal_note(p)} | {'历史记录' if p['isHistorical'] else '待核验在售'} |"
            )
        plans_table = (
            "| 套餐名称 | 计费周期 | 实际价格 | 名义流量 | 重置说明 | 成本参考 | 状态 |\n|---|---|---:|---|---|---|---|\n"
            + "\n".join(plan_rows)
            if plan_rows
            else "当前源资料未提供完整套餐价目表，暂不虚构补全价格。"
        )

        fact_rows = [
            f"| `{gf['factId']}` | {gf['relation']} | {gf['value'].replace('**', '')} | {gf['status']} |"
            for gf in b.get("geoFacts", [])
        ]
        facts_table = (
            "| 事实 ID | 实体关系 / 属性 | 资料值与适用范围 | 核验状态 |\n|---|---|---|---|\n"
            + "\n".join(fact_rows)
        )

        if ev_list:
            ev_blocks = []
            for ev in ev_list:
                lims = "\n".join([f"- {x}" for x in ev.get("limitations", [])])
                ev_blocks.append(
                    f"""### {ev['title']}

- **测试时间：** `{ev['testedAt'].replace('T', ' ').replace('+08:00', '')} (CST)`
- **工具与协议：** {ev['toolFamily']} · {ev['protocolDisplayed']}
- **数据属性：** `{ev['dataStatus']}` / `{ev['reviewStatus']}`（{ev['attributionConfidence']}）

<img src="{ev['imagePath']}" alt="{ev['alt']}" width="560" height="700" loading="lazy" style="border-radius: 10px; border: 1px solid var(--jd-border); max-width: 100%; height: auto;" />

{ev['caption']}

**局限声明：**
{lims}
"""
                )
            evidence_sec = "\n".join(ev_blocks)
        else:
            evidence_sec = f"当前资料状态：`{b.get('performanceSummary') or '尚未实测'}`。机场端未对 {b['name']} 执行独立实时节点测速，也不使用其他品牌或模拟数据填充性能图表。缺乏多时段实测原图时，切勿以品牌宣传词（如“零卡顿”“千兆跑满”）作为长期稳态性能担保。"

        faq_visible = "\n\n".join(
            [
                f"""<details open>
<summary><h3>Q{idx}. {qa['question']}</h3></summary>

{qa['answer']}

</details>"""
                for idx, qa in enumerate(qa_items, 1)
            ]
        )

        if b.get("affiliateUrl"):
            aff_block = f"[{b['name']} 官方注册入口（含推广代码）]({b['affiliateUrl']}){{target=\"_blank\" rel=\"nofollow sponsored noopener\"}}"
        else:
            aff_block = "当前档案未记录有效推广注册入口。"

        angle_para = build_brand_specific_angle(b, compat)
        cost_insight = build_pricing_cost_insight(b)
        platform_matrix = build_platform_matrix(b, compat)
        checklist_md = build_checklist(b, ev_list, compat)

        hist_banner = (
            "\n> [!WARNING]\n> 本品牌在原始资料中包含历史快照或停运/旧版记录，下列价格与条件仅供历史归档参考，**不代表当前仍在售或正常运营**。\n"
            if b.get("isHistorical")
            else ""
        )

        md = f"""---
title: {yaml_escape(title)}
description: {yaml_escape(desc)}
schemaType: TechArticle
date: 2026-12-10
updated: 2026-12-10
faqSchema:
{faq_yaml}
---

# {h1}

<BrandDetailHeader brandId="{slug}" />
{hist_banner}
## {headings['h1_sec']}

{b['answerFirst']}

**深度研究重点：** {angle_para}

---

## {headings['h2_sec']}

下表汇总自《推广机场品牌清单 V2.2》审计结果。年付折算价仅作数学参照，不代表支持按月付款；未知字段拒绝强行折算。

{plans_table}

### 资费结构与单位成本精算观察

{cost_insight}

---

## {headings['h3_sec']}

- **线路与协议资料：** {b['networkSummary'] or '未提供完整线路与协议说明'}
- **客户端与订阅政策：** {compat.get('note') or b['clientSummary'] or '待核实'}
- **典型使用场景分析：** {b['scenarioSummary'] or '需结合实际需求与客户端条件评估'}
- **AI 与流媒体资料边界：** {b['availabilitySummary'] or '缺少统一独立解锁测试，标记为未核验'}

建议在下单前使用 [D-Compatibility 兼容性矩阵](/compatibility/) 核对您的设备平台，并在 [D-Compare 对比与成本计算器](/compare/) 核算实际月均消耗。

---

## {headings['h4_sec']} {{#evidence}}

{evidence_sec}

---

## {headings['h5_sec']}

### 分设备平台适配速查

{platform_matrix}

### 购前 5 步实操核查清单

{checklist_md}

**关键限制与待核实项：** {b['limitsSummary'] or '以官网最新条款为准'}

**横向对比建议：** {b['compareSummary'] or '可结合同周期、同额度品牌对照比较'}

<details>
<summary>展开 {b['name']} 全部 GEO 实体事实台账（{len(b.get('geoFacts', []))} 项）</summary>

{facts_table}

</details>

---

## {headings['h6_sec']} {{#faq}}

{faq_visible}

---

## {headings['h7_sec']}

- **原始档案位置：** {b['rawSourceRef'] or '推广机场品牌清单 V2.2'}
- **档案更新日期：** 2026-12-10
- **优惠 / 邀请码：** {f"`{b['couponCode']}`" if b.get('couponCode') else "暂未提供"}{f"（{b['couponNote']}）" if b.get('couponNote') else ""}
- **注册链接：** {aff_block}
- **相关推荐与工具：** [34 家机场品牌全库](/brands/) · [综合机场推荐](/recommend/) · [套餐价格数据库](/plans/) · [光速云第一主推评测](/brands/guangsuyun)
"""
        out_path = os.path.join(BRANDS_DIR, f"{slug}.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(md)
        generated += 1

    print(f"Generated {generated} differentiated brand pages (+1 guangsuyun = {generated + 1} total).")


if __name__ == "__main__":
    main()
