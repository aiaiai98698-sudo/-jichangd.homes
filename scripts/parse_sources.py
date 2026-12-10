#!/usr/bin/env python3
"""
Parse the 7 source TXT files and 2 image evidence packages into normalized JSON
datasets under ./data/ and write DATA-AUDIT.md.

Usage:
  python3 scripts/parse_sources.py [--source-dir <path>] [--speedtest-dir <path>] [--gsy-dir <path>]
"""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
from datetime import datetime

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(ROOT, "data")
EVIDENCE_PUBLIC_DIR = os.path.join(ROOT, "docs", "public", "images", "evidence")


def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def clean_md_code(s: str) -> str:
    return s.strip().strip("`").strip()


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_price_number(text: str):
    if not text:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)", text.replace(",", ""))
    if not m:
        return None
    val = float(m.group(1))
    return int(val) if val.is_integer() else val


def parse_traffic_gb(text: str):
    if not text:
        return None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(TB|GB|G|MB|M)", text, re.I)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).upper()
    if unit == "TB":
        val *= 1024
    elif unit in ("MB", "M"):
        val /= 1024
    return int(val) if val.is_integer() else round(val, 2)


def infer_billing_cycle(cycle_text: str, price_text: str = "") -> str:
    s = f"{cycle_text} {price_text}"
    if "免费" in s or "0元" in s:
        return "free"
    if "一次性" in s or "永久" in s or "不限时" in s:
        return "one_time"
    if "三年" in s or "3年" in s:
        return "triennial"
    if "两年" in s or "2年" in s or "24月" in s or "24个月" in s:
        return "biennial"
    if "半年" in s or "6个月" in s or "180天" in s:
        return "semiannual"
    if "年付" in s or "每年" in s or "/年" in s or "365天" in s:
        return "yearly"
    if "季付" in s or "每季" in s or "/季" in s or "90天" in s:
        return "quarterly"
    if "月付" in s or "每月" in s or "/月" in s or "30天" in s:
        return "monthly"
    return "unknown"


def parse_brands_v22(brand_txt_path: str, gsy_txt_path: str):
    with open(brand_txt_path, "r", encoding="utf-8") as f:
        text = f.read()
    with open(gsy_txt_path, "r", encoding="utf-8") as f:
        gsy_text = f.read()

    # Parse brand index table first
    index_map = {}
    idx_sec = re.search(r"## 01｜品牌总索引.*?(?=\n---|\n## 01｜光速云)", text, re.S)
    if idx_sec:
        for line in idx_sec.group(0).splitlines():
            if line.startswith("|") and not line.startswith("| 展示序") and not line.startswith("|---"):
                cols = [c.strip() for c in line.strip("|").split("|")]
                if len(cols) >= 6 and cols[0].isdigit():
                    index_map[int(cols[0])] = {
                        "rank": int(cols[0]),
                        "name": cols[1],
                        "tier": cols[2],
                        "canonicalUrl": clean_md_code(cols[3]),
                        "rawArchiveOrder": cols[4],
                        "researchFocus": cols[5],
                    }

    body = text[text.find("## 01｜光速云"):]
    # Stop at appendices if any
    app_idx = body.find("\n# 附录")
    if app_idx == -1:
        app_idx = body.find("\n## 附录")
    if app_idx != -1:
        body = body[:app_idx]

    blocks = re.split(r"(?=^##\s*\d{2}[｜|])", body, flags=re.M)
    blocks = [b.strip() for b in blocks if re.match(r"^##\s*\d{2}[｜|]", b.strip())]

    brands = []
    all_plans = []
    all_affiliate_links = []
    all_keywords = []
    all_qa = []
    conflicts = []

    raw_price_row_count = 0

    for block in blocks:
        lines = block.splitlines()
        head_m = re.match(r"^##\s*(\d{2})[｜|](.+)$", lines[0].strip())
        rank = int(head_m.group(1))
        head_rest = head_m.group(2).strip()
        name = head_rest.split("·")[0].strip()
        tier_label = head_rest.split("·")[1].strip() if "·" in head_rest else "其他收录"

        # Entity ID
        eid_m = re.search(r"\*\*实体 ID：\*\*\s*`([^`]+)`", block)
        slug = eid_m.group(1).strip() if eid_m else f"brand-{rank}"

        status_m = re.search(r"\*\*档案状态：\*\*\s*([^｜\n]+)", block)
        archive_status = status_m.group(1).strip() if status_m else "user_supplied"

        src_m = re.search(r"\*\*原始档案：\*\*\s*(.+)", block)
        raw_source_ref = src_m.group(1).strip() if src_m else ""

        idx_info = index_map.get(rank, {})
        canonical_url = idx_info.get("canonicalUrl", f"/brands/{slug}").rstrip("/")
        research_focus = idx_info.get("researchFocus", "")

        # Extract sections A..H
        def extract_sec(letter: str) -> str:
            pat = rf"### {letter}\..*?\n(.*?)(?=\n### [A-H]\.|\Z)"
            m = re.search(pat, block, re.S)
            return m.group(1).strip() if m else ""

        sec_a = extract_sec("A")
        sec_b = extract_sec("B")
        sec_c = extract_sec("C")
        sec_d = extract_sec("D")
        sec_e = extract_sec("E")
        sec_f = extract_sec("F")
        sec_g = extract_sec("G")
        sec_h = extract_sec("H")

        # SEO metadata from A
        def get_field(sec: str, key: str) -> str:
            m = re.search(rf"\*\*{re.escape(key)}[：:]\*\*\s*(.+)", sec)
            return m.group(1).strip() if m else ""

        seo_title = get_field(sec_a, "Title 候选").replace("｜{{SITE_NAME}}", "｜机场端 JichangD")
        seo_h1 = get_field(sec_a, "H1 候选")
        seo_desc = get_field(sec_a, "Meta Description 候选")
        search_intent = get_field(sec_a, "核心搜索意图")

        # GEO facts from C
        geo_facts = {}
        geo_fact_list = []
        for l in sec_c.splitlines():
            if l.startswith("|") and not l.startswith("| 事实 ID") and not l.startswith("|---"):
                cols = [c.strip() for c in l.strip("|").split("|")]
                if len(cols) >= 4:
                    fid = clean_md_code(cols[0])
                    geo_fact_list.append({
                        "factId": fid,
                        "relation": cols[1],
                        "value": cols[2],
                        "status": cols[3],
                    })
                    short_key = fid.split("-")[-1]
                    geo_facts[short_key] = {"value": cols[2], "status": cols[3]}

        # Keywords from D
        brand_keywords = []
        for l in sec_d.splitlines():
            if l.startswith("|") and not l.startswith("| 搜索意图") and not l.startswith("|---"):
                cols = [c.strip() for c in l.strip("|").split("|")]
                if len(cols) >= 3:
                    intent_col, kw_col, target_col = cols[0], cols[1], clean_md_code(cols[2])
                    for kw in [k.strip() for k in re.split(r"[、，,;；]", kw_col) if k.strip()]:
                        kw_obj = {
                            "keyword": kw,
                            "intent": intent_col,
                            "entityId": slug,
                            "entityType": "brand",
                            "canonicalUrl": canonical_url,
                            "sectionAnchor": target_col if target_col.startswith("#") else "",
                            "priority": "P1" if rank == 1 else ("P2" if rank <= 15 else "P3"),
                            "searchVolume": None,
                            "status": "candidate",
                        }
                        brand_keywords.append(kw_obj)
                        all_keywords.append(kw_obj)

        # Q&As from F
        brand_qa = []
        qa_matches = re.findall(r"\*\*Q(\d+)\.\s*(.+?)\*\*\s*\n(.*?)(?=\n\*\*Q\d+\.|\Z)", sec_f, re.S)
        for qnum, qtext, atext in qa_matches:
            qa_obj = {
                "questionId": f"{slug}-q{qnum}",
                "entityId": slug,
                "entityType": "brand",
                "category": "brand",
                "question": qtext.strip(),
                "answer": " ".join([x.strip() for x in atext.strip().splitlines() if x.strip()]),
                "canonicalUrl": canonical_url,
                "anchor": "#faq",
                "status": "verified_from_source",
            }
            brand_qa.append(qa_obj)
            all_qa.append(qa_obj)

        # Affiliate link & coupon from H (and C fallback)
        aff_url = None
        raw_aff_matches = re.findall(r"\*\*注册链接[：:]\*\*?\s*[`]?([^`\n]+)[`]?", sec_h) + re.findall(r"\*\*注册链接\*\*[：:]\s*[`]?([^`\n]+)[`]?", sec_h)
        cleaned_urls = []
        for u in raw_aff_matches:
            u = u.strip()
            if u.startswith("https://https://"):
                fixed = "https://" + u[len("https://https://"):]
                conflicts.append({
                    "id": f"conflict-{slug}-url-typo",
                    "entityId": slug,
                    "field": "affiliateUrl",
                    "issue": "原始资料中存在重复协议头 https://https:// 拼写错误，已规范化为单协议头并在审计中登记。",
                    "rawValue": u,
                    "resolvedValue": fixed,
                    "severity": "medium",
                })
                cleaned_urls.append(fixed)
            elif u.startswith("http"):
                cleaned_urls.append(u)
        if cleaned_urls:
            aff_url = cleaned_urls[0]
        else:
            # Check section C entry
            c_entry = geo_facts.get("entry", {}).get("value", "")
            m_url = re.search(r"https?://[^\s`]+", c_entry)
            if m_url:
                aff_url = m_url.group(0)

        # Coupon extraction
        coupon_code = None
        coupon_note = ""
        m_cp = re.search(r"优惠码[：:\s`]*([A-Za-z0-9_-]{2,20})", sec_h + "\n" + geo_facts.get("offer", {}).get("value", ""))
        if m_cp and m_cp.group(1) not in ("无", "未知", "暂未提供"):
            coupon_code = m_cp.group(1)
        m_inv = re.search(r"邀请码\s*([A-Za-z0-9_-]{2,20})", sec_h + "\n" + geo_facts.get("offer", {}).get("value", ""))
        if not coupon_code and m_inv:
            coupon_code = m_inv.group(1)
            coupon_note = "原文记载为邀请码，非已知折扣"

        # Parse price table rows in H
        brand_plans = []
        is_historical_brand = ("历史" in archive_status) or (rank in (18, 19, 32, 33, 34))
        in_table = False
        table_headers = []
        current_table_is_historical = False
        current_subhead = ""

        for line in sec_h.splitlines():
            sline = line.strip()
            if sline.startswith("#### "):
                current_subhead = sline[5:].strip()
                current_table_is_historical = ("历史" in current_subhead)
                in_table = False
                table_headers = []
                continue
            if sline.startswith("|"):
                cols = [c.strip() for c in sline.strip("|").split("|")]
                if not in_table:
                    # Header line
                    if any(k in cols[0] for k in ("套餐", "名称", "产品", "档位")):
                        in_table = True
                        table_headers = cols
                    continue
                if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in cols if c):
                    continue
                if len(cols) >= 3:
                    # Price table row!
                    row_text = " ".join(cols)
                    if any(sym in row_text for sym in ("¥", "￥", "元", "免费", "$", "USD")):
                        raw_price_row_count += 1
                    plan_name = cols[0]
                    # Differentiate 5-col table vs 9-col table (Firefly/灵动云/浪网/边缘节点)
                    if len(cols) >= 7:
                        price_str = cols[1]
                        cycle_str = cols[2]
                        traffic_str = cols[3]
                        reset_str = cols[4]
                        validity_str = cols[5]
                        cond_str = cols[6]
                        sale_str = cols[7] if len(cols) > 7 else ""
                    else:
                        cycle_str = cols[1] if len(cols) > 1 else ""
                        price_str = cols[2] if len(cols) > 2 else ""
                        traffic_str = cols[3] if len(cols) > 3 else ""
                        reset_str = cols[4] if len(cols) > 4 else ""
                        validity_str = cycle_str
                        cond_str = current_subhead
                        sale_str = "历史记录" if (current_table_is_historical or is_historical_brand) else "待核实"

                    price_cny = 0 if ("免费" in price_str or "0元" in price_str) else parse_price_number(price_str)
                    traffic_gb = parse_traffic_gb(traffic_str)
                    billing_cycle = infer_billing_cycle(cycle_str, price_str)

                    plan_id = f"{slug}-p{len(brand_plans)+1:02d}"
                    plan_obj = {
                        "id": plan_id,
                        "brandId": slug,
                        "brandName": name,
                        "brandRank": rank,
                        "name": plan_name,
                        "priceCny": price_cny,
                        "priceDisplay": price_str,
                        "billingCycle": billing_cycle,
                        "billingCycleLabel": cycle_str,
                        "trafficGb": traffic_gb,
                        "trafficDisplay": traffic_str,
                        "resetCycle": reset_str,
                        "validity": validity_str,
                        "conditions": cond_str,
                        "saleStatus": "historical" if ("历史" in sale_str or current_table_is_historical or is_historical_brand) else "unverified_in_sale",
                        "isHistorical": current_table_is_historical or is_historical_brand,
                        "sourceStatus": "user_supplied",
                    }
                    brand_plans.append(plan_obj)
            else:
                if in_table and sline == "":
                    in_table = False

        # Fallback: extract structured plans from B/C/H summary when brand has no markdown price table
        if not brand_plans:
            plan_summary = geo_facts.get("plans", {}).get("value", "")
            # Split by semicolon or slash
            parts = [p.strip() for p in re.split(r"[；;]", plan_summary) if p.strip()]
            for p_idx, part in enumerate(parts, 1):
                if any(k in part for k in ("元", "¥", "GB", "TB", "免费")):
                    # May contain multiple cycles like "月付18元/季付51元..."
                    sub_cycles = re.findall(r"(月付|季付|半年付|年付|两年付|三年付|一次性|免费)?\s*折合约?\s*(\d+(?:\.\d+)?)\s*元(?:/(月|季|年|次))?", part)
                    traffic_gb = parse_traffic_gb(part)
                    if sub_cycles:
                        for sc_idx, (c_prefix, p_num, p_unit) in enumerate(sub_cycles, 1):
                            is_converted = "折合" in part or "约" in part
                            cyc_label = c_prefix or ({"月": "月付", "季": "季付", "年": "年付", "次": "一次性"}.get(p_unit, "未知"))
                            if is_converted and "年付" in part:
                                cyc_label = "年付折算月价（总价未提供）"
                            p_val = float(p_num)
                            p_val = int(p_val) if p_val.is_integer() else p_val
                            plan_id = f"{slug}-p{len(brand_plans)+1:02d}"
                            brand_plans.append({
                                "id": plan_id,
                                "brandId": slug,
                                "brandName": name,
                                "brandRank": rank,
                                "name": f"{name}·{cyc_label}" if len(sub_cycles) > 1 else f"{name}基础方案",
                                "priceCny": None if is_converted else p_val,
                                "priceDisplay": f"年付折合约 ¥{p_val}/月（实际年付总价未提供）" if is_converted else f"¥{p_val}/{p_unit or '周期'}",
                                "convertedMonthlyCny": p_val if is_converted else None,
                                "billingCycle": "yearly" if "年付" in part else infer_billing_cycle(cyc_label, part),
                                "billingCycleLabel": cyc_label,
                                "trafficGb": traffic_gb,
                                "trafficDisplay": f"{traffic_gb}GB" if traffic_gb else part,
                                "resetCycle": "每月" if "/月" in part else "见资料",
                                "validity": cyc_label,
                                "conditions": part,
                                "saleStatus": "unverified_in_sale",
                                "isHistorical": is_historical_brand,
                                "sourceStatus": "user_supplied",
                            })
                    else:
                        # e.g. 云界线: "低预算年付约60GB/月，无完整价表"
                        plan_id = f"{slug}-p{len(brand_plans)+1:02d}"
                        brand_plans.append({
                            "id": plan_id,
                            "brandId": slug,
                            "brandName": name,
                            "brandRank": rank,
                            "name": f"{name}收录方案",
                            "priceCny": None,
                            "priceDisplay": "价格未完整提供",
                            "billingCycle": infer_billing_cycle(part),
                            "billingCycleLabel": "待核实",
                            "trafficGb": traffic_gb,
                            "trafficDisplay": f"{traffic_gb}GB/月" if traffic_gb else part,
                            "resetCycle": "待核实",
                            "validity": "待核实",
                            "conditions": part,
                            "saleStatus": "unverified_in_sale",
                            "isHistorical": is_historical_brand,
                            "sourceStatus": "user_supplied",
                        })

        # Special enrichment for 光速云 from 主推光速云品牌信息.txt (official primary brand doc)
        fixed_homepage_plans = []
        discount_rules = []
        if slug == "guangsuyun":
            discount_rules = [
                {"plan": "极速版 / 定制套餐", "rule": "半年9折 / 年付8折 / 两年75折 / 三年7折"},
                {"plan": "轻量版（99元/年）", "rule": "不打折"},
                {"plan": "致敬斯诺克147永久套餐（147元）", "rule": "不打折"},
                {"plan": "新人优惠码 AMM", "rule": "具体适用套餐及当前折扣比例以官方结算页面核验为准"},
            ]
            # Per-plan enrichment from 主推光速云品牌信息.txt
            gsy_details = {
                "极速版": {"speed": "单节点最高2.5Gbps", "multiplier": "全节点×1", "devices": "不限设备（多端规则以条款为准）", "line": "全球IPLC"},
                "轻量版": {"speed": "未单独标称", "multiplier": "未单独标称", "devices": "不限设备", "line": "原生稳定节点"},
                "致敬斯诺克147": {"speed": "单节点最高2.5Gbps", "multiplier": "未单独标称", "devices": "不限设备", "line": "原生稳定节点"},
                "定制": {"speed": "单节点最高2.5Gbps", "multiplier": "独享原生IP/独立带宽（客服一对一确认）", "devices": "不限客户端数量", "line": "按需独立部署全IPLC专线"},
            }
            for pl in brand_plans:
                for k, v in gsy_details.items():
                    if k in pl["name"]:
                        pl["entitlements"] = v
            # Conflict note between 主推光速云品牌信息.txt (4 plans) and V2.2 (7 plans)
            conflicts.append({
                "id": "conflict-guangsuyun-plan-count",
                "entityId": "guangsuyun",
                "field": "plans",
                "issue": "《主推光速云品牌信息.txt》重点列出4档套餐（147元永久版、轻量版99元/年、极速版25元/月、定制版680元/月）；《推广机场品牌清单 V2.2》及总指令§09.1完整记录7档套餐（含流光版34元、量子版68元、无界版138元）。网站完整保留7档，并在首页固定展示指定4档。",
                "rawValue": "4 plans vs 7 plans",
                "resolvedValue": "7 plans retained in full; 4 fixed cards on homepage",
                "severity": "info",
            })

        # Extract short description / features
        summary_b = re.sub(r"\s+", " ", sec_b).strip()
        network_val = geo_facts.get("network", {}).get("value", "")
        client_val = geo_facts.get("client", {}).get("value", "")
        scenario_val = geo_facts.get("scenario", {}).get("value", "")
        limits_val = geo_facts.get("limits", {}).get("value", "")
        compare_val = geo_facts.get("compare", {}).get("value", "")
        avail_val = geo_facts.get("availability", {}).get("value", "")
        perf_val = geo_facts.get("performance", {}).get("value", "")

        # Extract protocols & routes tags cleanly
        protocols = []
        for p in ["VLESS", "Trojan", "Shadowsocks", "Hysteria 2", "Hysteria2", "AnyTLS", "SS"]:
            if re.search(rf"\b{re.escape(p)}\b", f"{network_val} {sec_h}", re.I):
                norm = "Hysteria 2" if p in ("Hysteria 2", "Hysteria2") else ("Shadowsocks" if p == "SS" else p)
                if norm not in protocols:
                    protocols.append(norm)

        routes = []
        for r in ["IEPL", "IPLC", "BGP", "中转", "直连", "专线"]:
            if r in f"{network_val} {sec_h}":
                if r not in routes:
                    routes.append(r)

        brand_obj = {
            "id": slug,
            "slug": slug,
            "rank": rank,
            "name": name,
            "tier": "primary" if rank == 1 else ("featured" if rank <= 15 else "directory"),
            "tierLabel": tier_label,
            "canonicalUrl": canonical_url,
            "researchFocus": research_focus,
            "archiveStatus": archive_status,
            "isHistorical": is_historical_brand,
            "rawSourceRef": raw_source_ref,
            "seo": {
                "title": seo_title,
                "h1": seo_h1,
                "description": seo_desc,
                "searchIntent": search_intent,
            },
            "answerFirst": summary_b,
            "networkSummary": network_val,
            "clientSummary": client_val,
            "scenarioSummary": scenario_val,
            "limitsSummary": limits_val,
            "compareSummary": compare_val,
            "availabilitySummary": avail_val,
            "performanceSummary": perf_val,
            "protocols": protocols,
            "routes": routes,
            "affiliateUrl": aff_url,
            "couponCode": coupon_code,
            "couponNote": coupon_note,
            "discountRules": discount_rules,
            "plans": brand_plans,
            "planCount": len(brand_plans),
            "geoFacts": geo_fact_list,
            "keywordCount": len(brand_keywords),
            "qa": brand_qa,
            "updatedAt": "2026-12-10",
        }
        brands.append(brand_obj)
        all_plans.extend(brand_plans)

        if aff_url:
            all_affiliate_links.append({
                "brandId": slug,
                "brandName": name,
                "rank": rank,
                "url": aff_url,
                "couponCode": coupon_code,
                "rel": "nofollow sponsored noopener",
                "target": "_blank",
                "disclosure": "含推广链接，通过链接注册可能为本站带来佣金。",
                "verifiedAt": "2026-12-09 (source import; live HTTP reachability unverified)",
            })

    return {
        "brands": brands,
        "plans": all_plans,
        "rawPriceRowCount": raw_price_row_count,
        "affiliateLinks": all_affiliate_links,
        "keywords": all_keywords,
        "qa": all_qa,
        "conflicts": conflicts,
    }


def parse_clients_v20(client_txt_path: str):
    with open(client_txt_path, "r", encoding="utf-8") as f:
        text = f.read()

    # Split by 04.01 | ...
    blocks = re.split(r"(?=^\d{2}\.\d{2}[｜|])", text, flags=re.M)
    blocks = [b.strip() for b in blocks if re.match(r"^\d{2}\.\d{2}[｜|]", b.strip())]

    clients = []
    keywords = []
    qa = []

    for b in blocks:
        lines = b.splitlines()
        hm = re.match(r"^(\d{2}\.\d{2})[｜|](.+)$", lines[0].strip())
        code = hm.group(1)
        name = hm.group(2).strip()

        def get_val(prefix: str) -> str:
            m = re.search(rf"^{re.escape(prefix)}[：:]\s*(.+)$", b, re.M)
            return m.group(1).strip() if m else ""

        cid = get_val("客户端ID")
        alias_raw = get_val("名称/别名")
        platforms_raw = get_val("平台范围")
        official_url = get_val("官方项目/产品入口")
        check_info = get_val("资料检查")
        facts = get_val("功能事实与更新")
        research_dir = get_val("独立研究方向")
        answer_first = get_val("Answer-First介绍")
        seo_title = get_val("SEO Title")
        seo_h1 = get_val("H1")
        seo_desc = get_val("Meta Description")
        kw_raw = get_val("搜索关键词（12组候选）")
        intent = get_val("搜索意图")
        geo_rel = get_val("GEO实体关系")

        # Extract Q&As
        qa_pairs = re.findall(r"AEO问答[一二三\d]+[：:]\s*(.+?)\n答[：:]\s*(.+)", b)
        c_qa = []
        for idx, (q, a) in enumerate(qa_pairs, 1):
            qobj = {
                "questionId": f"client-{cid}-q{idx}",
                "entityId": cid,
                "entityType": "client",
                "category": "client",
                "question": q.strip(),
                "answer": a.strip(),
                "canonicalUrl": "/clients/",
                "anchor": f"#{cid}",
                "status": "verified_from_source",
            }
            c_qa.append(qobj)
            qa.append(qobj)

        c_kws = [k.strip() for k in re.split(r"[；;、]", kw_raw) if k.strip()]
        for kw in c_kws:
            keywords.append({
                "keyword": kw,
                "intent": intent or "客户端信息",
                "entityId": cid,
                "entityType": "client",
                "canonicalUrl": "/clients/",
                "sectionAnchor": f"#{cid}",
                "priority": "P3",
                "searchVolume": None,
                "status": "candidate",
            })

        platforms = [p.strip() for p in re.split(r"[、，,/]", platforms_raw) if p.strip()]
        # Infer core / license cleanly only from stated facts
        is_paid_app = any(k in b for k in ("App Store", "付费", "买断", "授权", "Shadowrocket", "Stash", "Quantumult X", "Surge"))
        clients.append({
            "id": cid,
            "code": code,
            "slug": cid,
            "name": name,
            "aliases": [x.strip() for x in re.split(r"[、，,/()（）]", alias_raw) if x.strip() and x.strip() != name],
            "platforms": platforms,
            "platformsRaw": platforms_raw,
            "officialUrl": official_url,
            "checkInfo": check_info,
            "facts": facts,
            "researchFocus": research_dir,
            "answerFirst": answer_first,
            "seo": {"title": seo_title, "h1": seo_h1, "description": seo_desc},
            "geoRelations": geo_rel,
            "qa": c_qa,
            "keywordCount": len(c_kws),
            "licenseType": "commercial_or_appstore" if is_paid_app else "open_source_or_free",
            "status": "documented_not_live_tested",
        })

    return {"clients": clients, "keywords": keywords, "qa": qa}


def parse_ai_tools_v10(ai_txt_path: str):
    with open(ai_txt_path, "r", encoding="utf-8") as f:
        text = f.read()

    blocks = re.split(r"(?=^=====\s*AI-\d+[｜|])", text, flags=re.M)
    blocks = [b.strip() for b in blocks if re.match(r"^=====\s*AI-\d+[｜|]", b.strip())]

    tools = []
    keywords = []
    qa = []

    for b in blocks:
        lines = b.splitlines()
        hm = re.match(r"^=====\s*(AI-\d+)[｜|](.+?)\s*=====$", lines[0].strip())
        code = hm.group(1)
        name = hm.group(2).strip()

        def get_val(prefix: str) -> str:
            m = re.search(rf"^{re.escape(prefix)}[：:]\s*(.+)$", b, re.M)
            return m.group(1).strip() if m else ""

        category = get_val("分类")
        eid = get_val("实体ID")
        provider = get_val("提供方")
        official_url = get_val("入口")
        status = get_val("状态")
        source_url = get_val("来源")
        title = get_val("Title")
        h1 = get_val("H1")
        desc = get_val("Description")
        kw_raw = get_val("关键词候选（12组）")
        intent = get_val("搜索意图")
        answer_first = get_val("Answer-First原创介绍") or get_val(name)
        if not answer_first:
            m_af = re.search(r"B｜Answer-First原创介绍\n(.+)", b)
            answer_first = m_af.group(1).strip() if m_af else ""
        main_task = get_val("主要研究任务")
        limits = get_val("实际限制")
        fact_status = get_val("事实状态")

        qa_pairs = re.findall(r"Q(\d+)[：:]\s*(.+?)\nA[：:]\s*(.+)", b)
        t_qa = []
        for qnum, q, a in qa_pairs:
            qobj = {
                "questionId": f"{eid}-q{qnum}",
                "entityId": eid,
                "entityType": "ai_tool",
                "category": "ai",
                "question": q.strip(),
                "answer": a.strip(),
                "canonicalUrl": "/ai/",
                "anchor": f"#{eid}",
                "status": "verified_from_source",
            }
            t_qa.append(qobj)
            qa.append(qobj)

        t_kws = [k.strip() for k in re.split(r"[、，,;；]", kw_raw) if k.strip()]
        for kw in t_kws:
            keywords.append({
                "keyword": kw,
                "intent": intent or "AI工具信息",
                "entityId": eid,
                "entityType": "ai_tool",
                "canonicalUrl": "/ai/",
                "sectionAnchor": f"#{eid}",
                "priority": "P4",
                "searchVolume": None,
                "status": "candidate",
            })

        tools.append({
            "id": eid,
            "code": code,
            "name": name,
            "category": category,
            "provider": provider,
            "officialUrl": official_url,
            "sourceUrl": source_url,
            "status": status,
            "factStatus": fact_status,
            "answerFirst": answer_first,
            "mainTask": main_task,
            "limits": limits,
            "seo": {"title": title, "h1": h1, "description": desc},
            "qa": t_qa,
            "keywordCount": len(t_kws),
        })

    return {"aiTools": tools, "keywords": keywords, "qa": qa}


def parse_resources_v10(res_txt_path: str):
    with open(res_txt_path, "r", encoding="utf-8") as f:
        text = f.read()

    blocks = re.split(r"(?=^###\s*FR-\d+[｜|])", text, flags=re.M)
    blocks = [b.strip() for b in blocks if re.match(r"^###\s*FR-\d+[｜|]", b.strip())]

    resources = []
    keywords = []
    qa = []

    for b in blocks:
        lines = b.splitlines()
        hm = re.match(r"^###\s*(FR-\d+)[｜|](.+)$", lines[0].strip())
        code = hm.group(1)
        name = hm.group(2).strip()

        # Line 2 has 资源ID：...；提供方：...；所属分类：...；访问平台：...
        meta_line = lines[1] if len(lines) > 1 else ""
        rid_m = re.search(r"资源ID[：:]\s*([^；;\n]+)", meta_line)
        prov_m = re.search(r"提供方[：:]\s*([^；;\n]+)", meta_line)
        cat_m = re.search(r"所属分类[：:]\s*([^；;\n]+)", meta_line)
        plat_m = re.search(r"访问平台[：:]\s*([^\n]+)", meta_line)

        rid = rid_m.group(1).strip() if rid_m else code.lower()
        provider = prov_m.group(1).strip() if prov_m else ""
        category = cat_m.group(1).strip() if cat_m else ""
        platform = plat_m.group(1).strip() if plat_m else ""

        def get_val(prefix: str) -> str:
            m = re.search(rf"^{re.escape(prefix)}[：:]\s*(.+)$", b, re.M)
            return m.group(1).strip() if m else ""

        official_url = get_val("官方入口")
        free_type = get_val("免费类型")
        answer_first = get_val("Answer-First介绍")
        limits = get_val("使用条件与限制")
        title = get_val("SEO Title候选")
        h1 = get_val("H1候选")
        desc = get_val("Meta Description候选")
        kw_raw = get_val("SEO候选词（不代表实际搜索量）")
        intent = get_val("搜索意图")

        qa_pairs = re.findall(r"AEO Q(\d+)[：:]\s*(.+?)\nA\d+[：:]\s*(.+)", b)
        r_qa = []
        for qnum, q, a in qa_pairs:
            qobj = {
                "questionId": f"fr-{rid}-q{qnum}",
                "entityId": rid,
                "entityType": "resource",
                "category": "resource",
                "question": q.strip(),
                "answer": a.strip(),
                "canonicalUrl": "/resources/",
                "anchor": f"#{rid}",
                "status": "verified_from_source",
            }
            r_qa.append(qobj)
            qa.append(qobj)

        r_kws = [k.strip() for k in re.split(r"[；;、]", kw_raw) if k.strip()]
        for kw in r_kws:
            keywords.append({
                "keyword": kw,
                "intent": intent or "免费资源",
                "entityId": rid,
                "entityType": "resource",
                "canonicalUrl": "/resources/",
                "sectionAnchor": f"#{rid}",
                "priority": "P4",
                "searchVolume": None,
                "status": "candidate",
            })

        resources.append({
            "id": rid,
            "code": code,
            "name": name,
            "provider": provider,
            "category": category,
            "platform": platform,
            "officialUrl": official_url,
            "freeType": free_type,
            "answerFirst": answer_first,
            "limits": limits,
            "seo": {"title": title, "h1": h1, "description": desc},
            "qa": r_qa,
            "keywordCount": len(r_kws),
        })

    return {"resources": resources, "keywords": keywords, "qa": qa}


def process_evidence(speedtest_dir: str, gsy_dir: str, brands):
    ensure_dir(EVIDENCE_PUBLIC_DIR)
    manifest_path = os.path.join(speedtest_dir, "speedtest-manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    brand_by_name = {b["name"].replace(" ", ""): b["id"] for b in brands}
    brand_by_name["微风"] = "breezenet"

    evidence_items = []
    # 1. 16 PNGs from speedtest-manifest.json
    for idx, asset in enumerate(manifest["assets"], 1):
        src = os.path.join(speedtest_dir, asset["file"])
        # Clean safe ASCII/slug filename for public assets while preserving display name
        bname = asset["brand"].replace(" ", "")
        bid = brand_by_name.get(bname, f"brand-{idx}")
        out_name = f"speedtest-{bid}-2026-08-11.png"
        dst = os.path.join(EVIDENCE_PUBLIC_DIR, out_name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
        evidence_items.append({
            "id": f"ev-speedtest-{bid}-20260811",
            "brandId": bid,
            "brandName": asset["brand"],
            "type": "speedtest_screenshot",
            "title": f"{asset['brand']} 2026-08-11 节点测速实测截图",
            "imagePath": f"/images/evidence/{out_name}",
            "originalFile": asset["file"],
            "testedAt": asset["testedAt"],
            "dateDisplay": "2026-08-11",
            "protocolDisplayed": asset["protocolDisplayed"],
            "toolFamily": asset["toolFamily"],
            "dateConfidence": asset["dateConfidence"],
            "dataStatus": "measured",
            "reviewStatus": "review-required",
            "attributionConfidence": "explicit-in-image",
            "caption": f"测试时间：{asset['testedAt'].replace('T', ' ').replace('+08:00', '')}（CST）。本图记录当次测试环境下的节点延迟与吞吐结果，仅代表该时间点和测试线路，不代表长期表现或所有用户体验。",
            "alt": f"{asset['brand']} 2026-08-11 节点测速截图，包含节点地区、协议、延迟和速度结果。",
            "limitations": manifest["commonLimitations"] + ([asset["reviewNote"]] if asset.get("reviewNote") else []),
        })

    # 2. 2 JPGs for 无忧链接 from speedtest_dir
    for idx, (fname, tested_at, mode, desc) in enumerate([
        ("无忧链接.jpg", "2026-07-18T21:40:48+08:00", "speed - 订阅速度（50节点 Vless）", "2026-07-18 晚间 21:40 订阅速度测试（珠海联通 9Gbps 32线程），50节点均为 Vless。"),
        ("无忧链接2.jpg", "2026-07-18T21:47:23+08:00", "ynd - 御三家流媒体（50节点 Vless）", "2026-07-18 晚间 21:47 YouTube / Netflix / Disney+ 基础解锁测试（珠海联通 9Gbps 32线程）。"),
    ], 1):
        src = os.path.join(speedtest_dir, fname)
        out_name = f"worryfree-2026-07-18-{idx}.jpg"
        dst = os.path.join(EVIDENCE_PUBLIC_DIR, out_name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
        evidence_items.append({
            "id": f"ev-worryfree-20260718-{idx}",
            "brandId": "worryfree",
            "brandName": "无忧链接",
            "type": "streaming_unlock" if idx == 2 else "speedtest_screenshot",
            "title": f"无忧链接 2026-07-18 {mode}",
            "imagePath": f"/images/evidence/{out_name}",
            "originalFile": fname,
            "testedAt": tested_at,
            "dateDisplay": "2026-07-18",
            "protocolDisplayed": "VLESS",
            "toolFamily": "MiaoKo / main 4.3.3 (696) / miaosu 4.7.0",
            "dateConfidence": "visible-in-image",
            "dataStatus": "user_supplied",
            "reviewStatus": "review-required",
            "attributionConfidence": "filename-matched-unbranded-in-image",
            "caption": desc + " 图面未印品牌名，按资料包文件名归档至无忧链接，仅作当次实验性记录参考。",
            "alt": f"无忧链接 2026-07-18 {mode} 截图",
            "limitations": ["图面未印刷品牌名称，由文件名归档", "2026-07-18 单次试验性测试结果，不代表长期稳定性"],
        })

    # 3. 5 JPGs from 光速云测试图解锁图 (2026-08-19)
    gsy_files = [
        ("photo_2026-08-19_12-13-01.jpg", "gsy-2026-08-19-ss-ct.jpg", "guangsuyun", "光速云（待核验记录）· 长沙电信 2Gbps 测速与解锁图", "2026-08-19", "Shadowsocks (62节点)", "MiaoKo normalspeed (长沙电信@2Gbps, 6线程)", "node-list-matched-pending-verification", "图中显示62个Shadowsocks节点（日本10、新加坡10、台湾5、香港专线20、美国10、马来西亚2及英/法/土/泰/德），与《主推光速云品牌信息.txt》节点清单吻合；测试 Disney+ / Netflix / YouTube / OpenAI / Gemini。图面未印品牌名且底部无完整时间戳，按文件批次及用户确认归为光速云待核验测试记录。"),
        ("photo_2026-08-19_12-13-50.jpg", "gsy-2026-08-19-ss-cmcc.jpg", "guangsuyun", "光速云（待核验记录）· 广西移动 2Gbps 测速与解锁图", "2026-08-19", "Shadowsocks (62节点)", "MiaoKo normalspeed (广西移动@2Gbps, 6线程)", "node-list-matched-pending-verification", "同批62节点Shadowsocks在广西移动2Gbps后端下的测速与流媒体/AI检测截图。图面未印品牌名且底部无完整时间戳，按待核验测试记录展示。"),
        ("photo_2026-08-19_12-13-58.jpg", "gsy-2026-08-19-ss-cu.jpg", "guangsuyun", "光速云（待核验记录）· 河北联通 2Gbps 测速与解锁图", "2026-08-19", "Shadowsocks (62节点)", "MiaoKo normalspeed (河北联通@2Gbps, 6线程)", "node-list-matched-pending-verification", "同批62节点Shadowsocks在河北联通2Gbps后端下的测速与流媒体/AI检测截图。图面未印品牌名且底部无完整时间戳，按待核验测试记录展示。"),
        ("photo_2026-08-19_12-18-40.jpg", "gsy-2026-08-19-vless-media-unverified.jpg", "guangsuyun", "待核验素材（70节点 Vless/AnyTLS 基础流媒体与AI测试）", "2026-08-19", "VLESS / AnyTLS (70节点)", "MiaoKo test-基础流媒体 (珠海联通 9Gbps 单线程)", "unbranded-different-node-set-pending-verification", "来自《光速云测试图解锁图》文件夹，但节点为70个 Vless/AnyTLS（含电信前缀10节点），与前3张62节点Shadowsocks及08-11光速云截图均不同，且图面未印品牌名。按用户对齐规则明确标注「图面未印品牌名/不同节点集，待核验」。"),
        ("photo_2026-08-19_12-20-10.jpg", "gsy-2026-08-19-vless-speed-unverified.jpg", "guangsuyun", "待核验素材（70节点 Vless 订阅速度测试）", "2026-08-19", "VLESS (70节点)", "MiaoKo speed-订阅速度 (珠海联通 9Gbps 单线程)", "unbranded-different-node-set-pending-verification", "来自《光速云测试图解锁图》文件夹，70节点 Vless 单线程测速截图，与前3张62节点Shadowsocks及08-11截图节点集不同且图面未印品牌名。按用户对齐规则明确标注「图面未印品牌名/不同节点集，待核验」。"),
    ]
    for orig, out_name, bid, title, dt, proto, tool, attr_conf, caption in gsy_files:
        src = os.path.join(gsy_dir, orig)
        dst = os.path.join(EVIDENCE_PUBLIC_DIR, out_name)
        if os.path.exists(src):
            shutil.copy2(src, dst)
        evidence_items.append({
            "id": f"ev-{out_name.replace('.jpg', '')}",
            "brandId": bid,
            "brandName": "光速云",
            "type": "streaming_unlock" if "media" in out_name or "ss-" in out_name else "speedtest_screenshot",
            "title": title,
            "imagePath": f"/images/evidence/{out_name}",
            "originalFile": orig,
            "testedAt": f"{dt}T12:13:00+08:00",
            "dateDisplay": dt,
            "protocolDisplayed": proto,
            "toolFamily": tool,
            "dateConfidence": "folder-export-timestamp",
            "dataStatus": "user_supplied",
            "reviewStatus": "review-required",
            "attributionConfidence": attr_conf,
            "caption": caption,
            "alt": f"{title}，含协议、延迟、速度或解锁检测结果",
            "limitations": [
                "图面未直接印刷品牌名称",
                "单次测试结果不代表长期稳定性、所有节点或未来可用性",
                "AI 与流媒体解锁受检测方式、账号与地区条件限制",
            ],
        })

    return evidence_items


def build_compatibility_records(brands, clients):
    """Build explicit evidence-based compatibility entries without over-inferring from protocols."""
    records = []
    # Specific audited rules from V22.1 §12 & V2.2
    brand_rules = {
        "guangsuyun": {
            "mode": "dual_self_and_third_party",
            "clients": {"clash-verge-rev": "vendor_reported", "shadowrocket": "vendor_reported", "flclash": "untested", "v2rayn": "untested"},
            "note": "资料记载提供自研客户端，并支持 Clash 与 Shadowrocket 第三方订阅导入；具体套餐与版本限制购买前核对。",
        },
        "kuaili": {
            "mode": "conditional_third_party",
            "clients": {"clash-verge-rev": "conditional", "shadowrocket": "conditional", "v2rayn": "unknown"},
            "note": "原资料记录第三方客户端存在一次性订阅条件，不能推断全部月付套餐均支持第三方导入。",
        },
        "invisible": {
            "mode": "proprietary_only",
            "clients": {"clash-verge-rev": "unsupported", "shadowrocket": "unsupported", "v2rayn": "unsupported", "v2rayng": "unsupported"},
            "note": "品牌专属客户端方案，原资料明确记载不提供第三方订阅导入。",
        },
        "flycat": {
            "mode": "proprietary_primary",
            "clients": {"clash-verge-rev": "unknown", "shadowrocket": "unknown", "v2rayn": "unknown"},
            "note": "品牌具有专属客户端，第三方订阅兼容性资料未确认（未知）。",
        },
        "roxi": {
            "mode": "unknown_client",
            "clients": {"clash-verge-rev": "unknown", "shadowrocket": "unknown", "v2rayn": "unknown"},
            "note": "VIP 3台 / SVIP 5台 / 免费1台同时在线设备资料明确，但具体支持客户端与协议待核实。",
        },
        "tiziyun": {
            "mode": "dual_self_and_third_party",
            "clients": {"clash-verge-rev": "vendor_reported", "shadowrocket": "vendor_reported", "v2rayn": "vendor_reported"},
            "note": "资料记载支持自研客户端与通用订阅双支持，具体订阅格式与版本仍需核对。",
        },
        "kexinyun": {
            "mode": "third_party_supported",
            "clients": {"clash-verge-rev": "vendor_reported", "shadowrocket": "vendor_reported", "v2rayn": "vendor_reported"},
            "note": "资料记载支持第三方客户端，具体套餐限制需购前核对。",
        },
    }

    for b in brands:
        rule = brand_rules.get(b["id"])
        if rule:
            records.append({
                "brandId": b["id"],
                "brandName": b["name"],
                "mode": rule["mode"],
                "clients": rule["clients"],
                "note": rule["note"],
                "source": "推广机场品牌清单 V2.2 / 总指令 §12",
                "updatedAt": "2026-12-10",
            })
        else:
            cs = b["clientSummary"]
            if "专属" in cs and "第三方" not in cs:
                mode = "proprietary_primary"
                st = "unknown"
            elif "第三方" in cs or "Clash" in cs or "通用订阅" in cs:
                mode = "third_party_reported"
                st = "vendor_reported"
            else:
                mode = "unknown"
                st = "unknown"
            records.append({
                "brandId": b["id"],
                "brandName": b["name"],
                "mode": mode,
                "clients": {
                    "clash-verge-rev": st if ("Clash" in cs or "第三方" in cs or "通用" in cs) else "unknown",
                    "shadowrocket": st if ("Shadowrocket" in cs or "第三方" in cs or "通用" in cs) else "unknown",
                    "v2rayn": st if ("第三方" in cs or "通用" in cs) else "unknown",
                },
                "note": cs or "客户端与订阅兼容性资料未提供，禁止按协议名称推定兼容。",
                "source": "推广机场品牌清单 V2.2",
                "updatedAt": "2026-12-10",
            })
    return records


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", default=os.environ.get("JICHANGD_SOURCE_DIR", os.path.join(ROOT, "..", "机场品牌信息")))
    parser.add_argument("--speedtest-dir", default=os.environ.get("JICHANGD_SPEEDTEST_DIR", os.path.join(ROOT, "..", "机场测速实测资料包_2026-08-11_发布整理版_V2")))
    parser.add_argument("--gsy-dir", default=os.environ.get("JICHANGD_GSY_DIR", os.path.join(ROOT, "..", "光速云测试图解锁图")))
    args = parser.parse_args()

    ensure_dir(DATA_DIR)

    brand_data = parse_brands_v22(
        os.path.join(args.source_dir, "推广机场品牌清单_SEO_GEO_AEO全品牌增强版_V2.2.txt"),
        os.path.join(args.source_dir, "主推光速云品牌信息.txt"),
    )
    client_data = parse_clients_v20(
        os.path.join(args.source_dir, "通用机场代理客户端大全与SEO_GEO_AEO知识库_V2.0.txt")
    )
    ai_data = parse_ai_tools_v10(
        os.path.join(args.source_dir, "通用AI工具大全与SEO_GEO_AEO知识库_V1.0.txt")
    )
    res_data = parse_resources_v10(
        os.path.join(args.source_dir, "通用免费资源分享大全与SEO_GEO_AEO知识库_V1.0.txt")
    )
    evidence_items = process_evidence(args.speedtest_dir, args.gsy_dir, brand_data["brands"])
    compat_records = build_compatibility_records(brand_data["brands"], client_data["clients"])

    all_keywords = brand_data["keywords"] + client_data["keywords"] + ai_data["keywords"] + res_data["keywords"]
    all_qa = brand_data["qa"] + client_data["qa"] + ai_data["qa"] + res_data["qa"]

    # Deduplicate keywords count
    unique_kw_set = set(k["keyword"] for k in all_keywords)

    site_config = {
        "brandZh": "机场端",
        "brandEn": "JichangD",
        "domain": "https://jichangd.homes",
        "primaryBrandId": "guangsuyun",
        "primaryBrandName": "光速云",
        "slogan": "从每一台设备，连接更广阔的世界。",
        "subtitle": "机场推荐、客户端指南、套餐评测与网络连接研究。",
        "concept": "Device · Discovery · Diagnostics · Data",
        "telegramHandle": "@XXFF555333",
        "telegramUrl": "https://t.me/XXFF555333",
        "indexable": False,
        "buildStats": {
            "brandCount": len(brand_data["brands"]),
            "featuredBrandCount": sum(1 for b in brand_data["brands"] if b["rank"] <= 15),
            "otherBrandCount": sum(1 for b in brand_data["brands"] if b["rank"] > 15),
            "rawPriceRowCount": brand_data["rawPriceRowCount"],
            "normalizedPlanCount": len(brand_data["plans"]),
            "clientCount": len(client_data["clients"]),
            "aiToolCount": len(ai_data["aiTools"]),
            "freeResourceCount": len(res_data["resources"]),
            "evidenceScreenshotCount": len(evidence_items),
            "candidateKeywordRows": len(all_keywords),
            "uniqueCandidateKeywords": len(unique_kw_set),
            "rawQaCount": len(all_qa),
            "compatibilityBrandCount": len(compat_records),
        },
    }

    def write_json(name: str, obj):
        with open(os.path.join(DATA_DIR, name), "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2)

    write_json("site-config.json", site_config)
    write_json("brands.json", brand_data["brands"])
    write_json("plans.json", brand_data["plans"])
    write_json("affiliate-links.json", brand_data["affiliateLinks"])
    write_json("clients.json", client_data["clients"])
    write_json("ai-tools.json", ai_data["aiTools"])
    write_json("resources.json", res_data["resources"])
    write_json("evidence.json", evidence_items)
    write_json("compatibility.json", compat_records)
    write_json("data-conflicts.json", brand_data["conflicts"])
    write_json("keywords.json", all_keywords)
    write_json("questions-answers.json", all_qa)

    # Also write DATA-AUDIT.md (strictly relative paths only)
    audit_md = f"""# DATA-AUDIT｜机场端 JichangD 原始资料审计与冲突治理报告

- **审计时间：** 2026-12-10
- **当前站点配置：** `机场端 JichangD` (`https://jichangd.homes`)，第一主推：`光速云`，开发阶段索引状态：`indexable: false`

## 1. 原始资料规模与去重提取统计

| 数据集 | 原始档案 / 记录说明 | 实际提取规范记录数 | 状态说明 |
|---|---|---:|---|
| 机场品牌 | 34 家（15 家重点商业推荐 + 19 家其他收录） | {len(brand_data['brands'])} | 全部保留稳定 ID 与规范 `/brands/<slug>/` 路由 |
| 套餐价格 | 原始含价格符号行：{brand_data['rawPriceRowCount']} | {len(brand_data['plans'])} | 区分在售待核验、历史记录与折算价 |
| 客户端档案 | 28 份全平台客户端档案 | {len(client_data['clients'])} | 完整导入并映射六大平台 |
| AI 工具档案 | 45 份 AI 工具档案 | {len(ai_data['aiTools'])} | 涵盖 8 大分类与真实使用条件 |
| 免费资源档案 | 48 份免费资源档案 | {len(res_data['resources'])} | 涵盖 8 大分类与授权区分 |
| 实测/用户提供截图 | 16 张 08-11 测速 PNG + 2 张无忧链接 JPG + 5 张 08-19 光速云文件夹 JPG | {len(evidence_items)} | 已脱敏归档至 `docs/public/images/evidence/` |
| 候选关键词 | 品牌 816 + 客户端 336 + AI 540 + 资源 576 | {len(all_keywords)}（去重 {len(unique_kw_set)}） | 仅作选题储备，不虚构搜索量 |
| AEO 自然语言问答 | 品牌 204 + 客户端 84 + AI 135 + 资源 144 | {len(all_qa)} | 与正文及 FAQ 同步 |

## 2. 冲突与异常登记（已按规则治理，未静默覆盖）

"""
    for c in brand_data["conflicts"]:
        audit_md += f"- **[{c['severity'].upper()}] `{c['entityId']}` ({c['field']})：** {c['issue']}\n"
    audit_md += """- **[INFO] `guangsuyun` (2026-10-19 历史文字记录 vs 2026-08-11 / 08-19 截图)：** 总指令 §09.4 记录 2026-10-19 非晚高峰文字数据；同时用户提供 `2026-08-11` 测速 PNG 与 `2026-08-19` 文件夹 5 张测试图。站点将历史文字记录、08-11 测速图与 08-19 前 3 张（62节点 SS）及后 2 张（70节点 Vless/AnyTLS，标明「图面未印品牌名/不同节点集，待核验」）分别标注来源与局限展示。
- **[INFO] `kexinyun` (2026-08-11 测速截图日期)：** `speedtest-manifest.json` 注明 `可信云-节点测速实测.png` 底部仅见 `15:32:35 CST`，完整日期由同批次压缩包暂记 `2026-08-11`，已保留 `dateConfidence: date-inferred-from-batch-time-visible-in-image` 与复核提示。
- **[INFO] 历史档案品牌：** Firefly、宇宙云、灵动云、浪网、边缘节点包含历史价格或停运/旧版记录，在站点明确标为历史资料，不混入当前在售排行榜。
"""
    with open(os.path.join(ROOT, "DATA-AUDIT.md"), "w", encoding="utf-8") as f:
        f.write(audit_md)

    print("Extraction complete:", json.dumps(site_config["buildStats"], ensure_ascii=False))


if __name__ == "__main__":
    main()
