#!/usr/bin/env python3
"""
Read-only HTML DOM + XML Sitemap + Internal Link Graph + Content Depth analyzer
using Python's standard HTMLParser & ElementTree (no fragile regex HTML scraping).
Outputs JSON report to stdout for scripts/audit_prelaunch_seo.mjs.
"""
import csv
import glob
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from collections import deque
from html.parser import HTMLParser

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DIST = os.path.join(ROOT, "docs", ".vitepress", "dist")
DOCS = os.path.join(ROOT, "docs")
SITE_URL = "https://jichangd.homes"
INDEXABLE = os.environ.get("INDEXABLE", "true").lower() != "false"

FORBIDDEN_PATTERNS = [
    (r"jichangvpn\.club", "jichangvpn.club"),
    (r"jichangsou|jichangrong|jichangcha|jichangpai|jichanga\.", "legacy_brand"),
    (r"pages\.dev|vercel\.app", "staging_preview_host"),
    (r"https?://localhost(?::\d+)?", "localhost_url"),
    (r"/" + r"Users/", "machine_local_path"),
]


VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class DOMInspector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.titles = []
        self._in_title = False
        self._title_buf = []
        self.metas = []
        self.links = []
        self.jsonlds = []
        self._in_ld = False
        self._ld_buf = []
        self.imgs = []
        self.all_anchors = []
        self.main_anchors = []

        self._stack = []
        self._in_main = False
        self._main_depth = 0
        self._skip_text_depth = 0
        self._exclude_block_depth = 0
        self._cur_a = None
        self.main_h1 = []
        self.main_h2 = []
        self._cur_heading = None
        self._heading_buf = []
        self.main_tables = 0
        self.main_details = 0
        self.readable_main_chunks = []

    def handle_starttag(self, tag, attrs):
        ad = dict(attrs)
        cls = set((ad.get("class") or "").split())

        if tag == "title":
            self._in_title = True
            self._title_buf = []
        elif tag == "meta":
            self.metas.append(ad)
        elif tag == "link":
            self.links.append(ad)
        elif tag == "script":
            if ad.get("type") == "application/ld+json":
                self._in_ld = True
                self._ld_buf = []
            self._skip_text_depth += 1
        elif tag in ("style", "svg", "noscript"):
            self._skip_text_depth += 1
        elif tag == "main" or (tag == "div" and ad.get("id") == "VPContent"):
            if not self._in_main:
                self._in_main = True
                self._main_depth = 1
            elif tag not in VOID_TAGS:
                self._main_depth += 1
        elif self._in_main and tag not in VOID_TAGS:
            self._main_depth += 1

        # Track excluded boilerplate inside <main>/#VPContent (nav, sidebar, aside, badges, toc, footer, breadcrumbs)
        is_excluded = bool(
            cls.intersection({"jd-disclosure-badge", "jd-breadcrumb", "table-of-contents", "VPDocFooter", "header-anchor", "VPSidebar", "VPDocAside", "VPLocalNav", "jd-footer"})
        )
        if self._exclude_block_depth > 0 and tag not in VOID_TAGS:
            self._exclude_block_depth += 1
        elif self._in_main and is_excluded and tag not in VOID_TAGS:
            self._exclude_block_depth = 1

        if tag == "img":
            self.imgs.append({"src": ad.get("src", ""), "alt": ad.get("alt")})
        elif tag == "a":
            self._cur_a = {
                "href": ad.get("href", ""),
                "rel": ad.get("rel", ""),
                "target": ad.get("target", ""),
                "in_main": self._in_main,
                "text": [],
            }
        elif self._in_main and tag in ("h1", "h2"):
            self._cur_heading = tag
            self._heading_buf = []
        elif self._in_main and tag == "table":
            self.main_tables += 1
        elif self._in_main and tag == "details":
            self.main_details += 1

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
            self.titles.append("".join(self._title_buf).strip())
        elif tag == "script":
            if self._in_ld:
                self._in_ld = False
                self.jsonlds.append("".join(self._ld_buf))
            if self._skip_text_depth > 0:
                self._skip_text_depth -= 1
        elif tag in ("style", "svg", "noscript"):
            if self._skip_text_depth > 0:
                self._skip_text_depth -= 1
        elif tag == "a" and self._cur_a is not None:
            rec = {
                "href": self._cur_a["href"],
                "rel": self._cur_a["rel"],
                "target": self._cur_a["target"],
                "text": " ".join("".join(self._cur_a["text"]).split()),
            }
            self.all_anchors.append(rec)
            if self._cur_a["in_main"]:
                self.main_anchors.append(rec)
            self._cur_a = None
        elif self._cur_heading == tag:
            txt = " ".join("".join(self._heading_buf).split()).replace("\u200b", "").strip()
            if tag == "h1":
                self.main_h1.append(txt)
            elif tag == "h2":
                self.main_h2.append(txt)
            self._cur_heading = None

        if self._exclude_block_depth > 0 and tag not in VOID_TAGS:
            self._exclude_block_depth -= 1

        if self._in_main and tag not in VOID_TAGS:
            self._main_depth -= 1
            if self._main_depth <= 0:
                self._in_main = False

    def handle_data(self, data):
        if self._in_title:
            self._title_buf.append(data)
        if self._in_ld:
            self._ld_buf.append(data)
        if self._skip_text_depth == 0:
            if self._cur_a is not None:
                self._cur_a["text"].append(data)
            if self._cur_heading is not None:
                self._heading_buf.append(data)
            if self._in_main and self._exclude_block_depth == 0:
                self.readable_main_chunks.append(data)


def count_han(s: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", s))


def route_from_rel(relp: str) -> str:
    if relp == "index.html":
        return "/"
    if relp.endswith("/index.html"):
        return "/" + relp[:-10]
    return "/" + relp[:-5]


def md_path_for_route(route: str) -> str:
    if route == "/":
        return os.path.join(DOCS, "index.md")
    if route == "/404":
        return os.path.join(DOCS, "404.md")
    if route.endswith("/"):
        return os.path.join(DOCS, route.strip("/"), "index.md")
    return os.path.join(DOCS, f"{route.strip('/')}.md")


def page_category(route: str) -> str:
    if route == "/":
        return "home"
    if route == "/404":
        return "error_404"
    if route == "/search/":
        return "functional_search"
    if route in {"/about/", "/changelog/", "/contact/", "/disclosure/", "/editorial-policy/", "/methodology/", "/privacy/", "/terms/", "/sitemap/"}:
        return "trust_or_utility"
    if route in {"/compare/", "/compatibility/", "/diagnostics/", "/lab/", "/plans/", "/brands/", "/clients/", "/ai/", "/resources/", "/offers/", "/reviews/", "/evidence/", "/intel/"}:
        return "hub_or_workbench"
    if route.startswith("/brands/"):
        return "brand_review"
    if route.endswith("/"):
        return "pillar_l1"
    return "cluster_article"


def expected_min_han(route: str, cat: str) -> tuple[int, str]:
    if route == "/":
        return 1500, "Homepage multi-terminal portal workspace"
    if route == "/404":
        return 0, "HTTP 404 error fallback page"
    if route == "/brands/guangsuyun":
        return 6000, "S-tier flagship brand review"
    if route == "/search/" or cat == "trust_or_utility":
        return 100, "Utility/search/legal policy exception (non-ranking)"
    if cat == "hub_or_workbench":
        return 600, "Interactive database/workbench/catalog hub exception"
    if cat == "brand_review":
        return 2000, "Brand review baseline >= 2000 Han"
    if cat == "pillar_l1":
        return 1200, "Level-1 pillar baseline"
    return 1000, "Cluster/comparison/diagnostic baseline"


def main():
    html_files = sorted(glob.glob(os.path.join(DIST, "**/*.html"), recursive=True))
    valid_routes = set()
    route_to_file = {}
    for fp in html_files:
        relp = os.path.relpath(fp, DIST)
        r = route_from_rel(relp)
        route_to_file[r] = fp
        if r != "/404":
            valid_routes.add(r)

    # Load affiliate links
    aff_urls = set()
    aff_file = os.path.join(ROOT, "data", "affiliate-links.json")
    if os.path.exists(aff_file):
        def walk_aff(obj):
            if isinstance(obj, dict):
                for v in obj.values():
                    if isinstance(v, str) and v.startswith("http"):
                        aff_urls.add(v)
                    else:
                        walk_aff(v)
            elif isinstance(obj, list):
                for x in obj:
                    walk_aff(x)
        walk_aff(json.load(open(aff_file, encoding="utf-8")))

    # Parse XML Sitemap
    sm_path = os.path.join(DIST, "sitemap.xml")
    sm_urls = []
    sm_errors = []
    if not os.path.exists(sm_path):
        sm_errors.append("Missing dist/sitemap.xml")
    else:
        try:
            tree = ET.parse(sm_path)
            root = tree.getroot()
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            for u in root.findall("sm:url", ns):
                loc = u.findtext("sm:loc", default="", namespaces=ns)
                if loc:
                    sm_urls.append(loc)
            if INDEXABLE and len(sm_urls) == 0:
                sm_errors.append("INDEXABLE=true but sitemap.xml has 0 URLs")
            if not INDEXABLE and len(sm_urls) > 0:
                sm_errors.append("INDEXABLE=false dev mode leaked URLs into sitemap.xml")
            if len(sm_urls) != len(set(sm_urls)):
                sm_errors.append("Duplicate URLs detected in sitemap.xml")
        except Exception as e:
            sm_errors.append(f"XML Sitemap parse error: {e}")

    sm_url_set = set(sm_urls)

    # Parse every HTML page
    pages = {}
    graph_all = {r: set() for r in valid_routes}
    graph_main = {r: set() for r in valid_routes}
    in_degree_all = {r: 0 for r in valid_routes}
    in_degree_main = {r: 0 for r in valid_routes}

    title_map = {}
    desc_map = {}
    blockers = []

    for fp in html_files:
        relp = os.path.relpath(fp, DIST)
        r = route_from_rel(relp)
        raw = open(fp, encoding="utf-8").read()
        p = DOMInspector()
        p.feed(raw)

        # Forbidden leak checks
        leaks = []
        for pat, label in FORBIDDEN_PATTERNS:
            if re.search(pat, raw, re.I):
                leaks.append(label)

        meta_map = {}
        for m in p.metas:
            k = (m.get("name") or m.get("property") or "").lower()
            if k:
                meta_map.setdefault(k, []).append(m.get("content", ""))

        canonicals = [l.get("href", "") for l in p.links if l.get("rel") == "canonical"]
        canon = canonicals[0] if len(canonicals) == 1 else ""
        expected_canon = f"{SITE_URL}{r}"
        robots_list = meta_map.get("robots", [])
        robots_val = robots_list[0] if len(robots_list) == 1 else "|".join(robots_list)

        title = p.titles[0] if len(p.titles) == 1 else "|".join(p.titles)
        desc = meta_map.get("description", [""])[0]
        if r != "/404":
            if title in title_map:
                blockers.append({"severity": "A", "route": r, "code": "DUPLICATE_TITLE", "detail": f"Matches {title_map[title]}"})
            else:
                title_map[title] = r
            if desc in desc_map:
                blockers.append({"severity": "B", "route": r, "code": "DUPLICATE_DESC", "detail": f"Matches {desc_map[desc]}"})
            else:
                desc_map[desc] = r

        # Twitter & OG checks
        missing_head = []
        if len(p.titles) != 1:
            missing_head.append(f"title_count={len(p.titles)}")
        if len(meta_map.get("description", [])) != 1:
            missing_head.append("meta_description")
        if len(canonicals) != 1 or (r != "/404" and canon != expected_canon):
            missing_head.append(f"canonical_mismatch({canon}!={expected_canon})")
        for mk in ("og:title", "og:description", "og:url", "og:image", "twitter:card", "twitter:title", "twitter:description", "twitter:image"):
            if mk not in meta_map:
                missing_head.append(mk)

        # JSON-LD check
        ld_types = []
        ld_errors = []
        bc_ok = True
        faq_ok = True
        readable_text = " ".join("".join(p.readable_main_chunks).split())
        full_main_text = readable_text
        for raw_ld in p.jsonlds:
            try:
                obj = json.loads(raw_ld)
                tp = obj.get("@type")
                ld_types.append(tp)
                if tp == "BreadcrumbList":
                    els = obj.get("itemListElement", [])
                    for el in els:
                        if re.fullmatch(r"[a-z0-9-]+", el.get("name", "")):
                            bc_ok = False
                    if els and els[-1].get("item") != canon:
                        bc_ok = False
                if tp == "FAQPage":
                    for q in obj.get("mainEntity", []):
                        qn = q.get("name", "")[:10].strip()
                        qa = q.get("acceptedAnswer", {}).get("text", "")[:10].strip()
                        # Check raw HTML stripped text for FAQ presence
                        if qn and qn not in raw:
                            faq_ok = False
                        if qa and qa not in raw:
                            faq_ok = False
            except Exception as e:
                ld_errors.append(str(e))

        # Check all anchors
        broken_links = []
        trailing_leaf_links = []
        empty_anchors = []
        aff_missing_rel = []
        for a in p.all_anchors:
            href = a["href"]
            if href in ("", "#") or href.startswith("javascript:"):
                empty_anchors.append(href)
            elif href.startswith("/"):
                tgt = href.split("#")[0].split("?")[0]
                # ignore static public assets
                if re.search(r"\.(svg|png|jpg|jpeg|webp|css|js|ico|xml|txt|json)$", tgt):
                    if not os.path.exists(os.path.join(DIST, tgt.lstrip("/"))):
                        broken_links.append(tgt)
                    continue
                if tgt in valid_routes:
                    if r != "/404":
                        if tgt != r:
                            graph_all[r].add(tgt)
                else:
                    # maybe missing trailing slash or invalid
                    broken_links.append(tgt)
                if tgt.endswith("/") and os.path.exists(os.path.join(DIST, tgt.strip("/") + ".html")):
                    trailing_leaf_links.append(tgt)
            elif href.startswith("http"):
                h_clean = href.replace("&amp;", "&")
                if h_clean in aff_urls:
                    rels = set(a["rel"].lower().split())
                    if not {"nofollow", "sponsored"}.issubset(rels):
                        aff_missing_rel.append(href)

        for a in p.main_anchors:
            href = a["href"]
            if href.startswith("/"):
                tgt = href.split("#")[0].split("?")[0]
                if tgt in valid_routes and r != "/404" and tgt != r:
                    graph_main[r].add(tgt)

        # Images check
        missing_alts = [i["src"] for i in p.imgs if i["alt"] is None or (i["src"] == "/logo.svg" and i["alt"].strip() == "")]
        missing_imgs = [i["src"] for i in p.imgs if i["src"].startswith("/") and not os.path.exists(os.path.join(DIST, i["src"].lstrip("/")))]

        # Source vs Built Han count
        han_built = count_han(readable_text)
        md_file = md_path_for_route(r)
        han_src = 0
        if os.path.exists(md_file):
            md_raw = open(md_file, encoding="utf-8").read()
            md_body = re.sub(r"^---[\s\S]*?---\s*", "", md_raw)
            md_body = re.sub(r"```[\s\S]*?```", " ", md_body)
            han_src = count_han(md_body)

        cat = page_category(r)
        min_han, policy_reason = expected_min_han(r, cat)
        depth_status = "PASS" if han_built >= min_han else "BELOW_THRESHOLD"
        is_noindexed = "noindex" in robots_val
        in_sitemap = expected_canon in sm_url_set

        if leaks:
            blockers.append({"severity": "S", "route": r, "code": "FORBIDDEN_HOST_OR_PATH_LEAK", "detail": leaks})
        if missing_head and r != "/404":
            blockers.append({"severity": "A", "route": r, "code": "HEAD_OR_CANONICAL_ERROR", "detail": missing_head})
        if not bc_ok or not faq_ok or ld_errors:
            blockers.append({"severity": "A", "route": r, "code": "SCHEMA_ERROR", "detail": {"bc_ok": bc_ok, "faq_ok": faq_ok, "ld_errors": ld_errors}})
        if broken_links or trailing_leaf_links or aff_missing_rel:
            blockers.append({"severity": "A", "route": r, "code": "LINK_ERROR", "detail": {"broken": broken_links, "trailing_leaf": trailing_leaf_links, "aff_rel": aff_missing_rel}})
        if missing_imgs or missing_alts:
            blockers.append({"severity": "B", "route": r, "code": "IMAGE_ERROR", "detail": {"missing_imgs": missing_imgs, "missing_alts": missing_alts}})
        if r != "/404" and len(p.main_h1) != 1:
            blockers.append({"severity": "A", "route": r, "code": "H1_COUNT_ERROR", "detail": p.main_h1})
        if INDEXABLE and not is_noindexed and r != "/404" and not in_sitemap:
            blockers.append({"severity": "S", "route": r, "code": "INDEXABLE_PAGE_MISSING_FROM_SITEMAP", "detail": expected_canon})
        if INDEXABLE and is_noindexed and in_sitemap:
            blockers.append({"severity": "S", "route": r, "code": "NOINDEX_PAGE_IN_SITEMAP", "detail": expected_canon})

        pages[r] = {
            "route": r,
            "file": relp,
            "category": cat,
            "title": title,
            "descLen": len(desc),
            "canonical": canon,
            "robots": robots_val,
            "indexPolicy": "noindex" if (r in ("/404", "/search/") or not INDEXABLE) else "index",
            "inSitemap": in_sitemap,
            "h1Count": len(p.main_h1),
            "h2Count": len(p.main_h2),
            "tablesCount": p.main_tables,
            "detailsCount": p.main_details,
            "hanBuilt": han_built,
            "hanSource": han_src,
            "minHanPolicy": min_han,
            "policyReason": policy_reason,
            "depthStatus": depth_status,
            "ldTypes": ld_types,
            "brokenLinks": broken_links,
            "trailingLeafLinks": trailing_leaf_links,
            "emptyAnchors": empty_anchors,
            "affMissingRel": aff_missing_rel,
            "missingImgs": missing_imgs,
            "missingAlts": missing_alts,
        }

    # In-degree & BFS click depth from "/"
    for src, targets in graph_all.items():
        for t in targets:
            if t in in_degree_all:
                in_degree_all[t] += 1
    for src, targets in graph_main.items():
        for t in targets:
            if t in in_degree_main:
                in_degree_main[t] += 1

    click_depth = {r: None for r in valid_routes}
    click_depth["/"] = 0
    q = deque(["/"])
    while q:
        cur = q.popleft()
        for nxt in sorted(graph_all.get(cur, [])):
            if click_depth.get(nxt) is None:
                click_depth[nxt] = click_depth[cur] + 1
                q.append(nxt)

    orphans = sorted([r for r in valid_routes if r != "/" and in_degree_all[r] == 0])
    unreachable = sorted([r for r in valid_routes if click_depth[r] is None])
    for o in orphans:
        blockers.append({"severity": "A", "route": o, "code": "ORPHAN_PAGE", "detail": "0 incoming internal links"})

    for r in valid_routes:
        pages[r]["inDegreeAll"] = in_degree_all[r]
        pages[r]["inDegreeMain"] = in_degree_main[r]
        pages[r]["clickDepth"] = click_depth[r]
    if "/404" in pages:
        pages["/404"]["inDegreeAll"] = 0
        pages["/404"]["inDegreeMain"] = 0
        pages["/404"]["clickDepth"] = None

    summary = {
        "indexableMode": INDEXABLE,
        "totalHtmlFiles": len(html_files),
        "validRoutesCount": len(valid_routes),
        "sitemapUrlsCount": len(sm_urls),
        "sitemapErrors": sm_errors,
        "orphans": orphans,
        "unreachable": unreachable,
        "maxClickDepth": max((d for d in click_depth.values() if d is not None), default=0),
        "blockers": blockers,
        "severityCounts": {
            "S": sum(1 for b in blockers if b["severity"] == "S"),
            "A": sum(1 for b in blockers if b["severity"] == "A"),
            "B": sum(1 for b in blockers if b["severity"] == "B"),
        },
        "pages": [pages[k] for k in sorted(pages.keys())],
    }
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
