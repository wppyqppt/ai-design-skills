#!/usr/bin/env python3
"""
Asset-Driven Designer — Semantic Master Template Retrieval CLI (P03).

Searches `references/templates_registry.json` (auto-built via `sync_templates.py` if missing)
using bilingual Chinese/English keywords, semantic category, aspect ratio, media requirement,
and motion flags so Agents recall only top-K matching skeletons + `data-slot` contracts
instead of loading dozens of full HTML templates into context.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
DEFAULT_REGISTRY = SKILL_ROOT / "references" / "templates_registry.json"

LANDSCAPE_RATIOS = {"16:9", "21:9", "4:3", "3:2", "OG", "og"}
PORTRAIT_RATIOS = {"9:16", "3:4", "4:5", "2:3"}

BILINGUAL_TEMPLATE_SYNONYMS: Dict[str, List[str]] = {
    "海报": ["poster", "hero", "keynote", "event", "banner"],
    "主视觉": ["hero", "poster", "composite"],
    "瑞士": ["swiss", "grid", "editorial"],
    "网格": ["grid", "swiss", "bento"],
    "看板": ["bento", "dashboard", "ui", "chart", "data"],
    "便当盒": ["bento", "ui"],
    "产品": ["product", "saas", "bento", "ecommerce"],
    "演示": ["slide", "deck", "ppt", "presentation"],
    "幻灯片": ["slide", "deck", "ppt"],
    "汇报": ["slide", "deck", "ppt", "report"],
    "小红书": ["social", "carousel", "xiaohongshu", "3:4"],
    "社媒": ["social", "carousel", "og", "card"],
    "套图": ["carousel", "social", "slides"],
    "分享卡": ["og", "social", "card"],
    "博客": ["og", "blog", "article"],
    "长图": ["infographic", "changelog", "vertical", "9:16"],
    "更新日志": ["changelog", "release", "version"],
    "版本": ["changelog", "release"],
    "数据": ["data", "chart", "analytics", "kpi", "infographic"],
    "图表": ["chart", "data", "infographic"],
    "架构": ["architecture", "diagram", "topology", "system"],
    "拓扑": ["topology", "architecture", "diagram"],
    "流程": ["workflow", "pipeline", "diagram", "roadmap"],
    "动效": ["motion", "video", "showreel", "mp4", "animation"],
    "视频": ["motion", "video", "mp4", "showreel"],
    "宣传片": ["motion", "promo", "showreel"],
    "定价": ["pricing", "plan", "tier", "saas", "comparison"],
    "价格": ["pricing", "ecommerce", "product"],
    "嘉宾": ["speaker", "event", "summit", "conference", "poster"],
    "峰会": ["speaker", "event", "summit", "conference"],
    "活动": ["event", "poster", "speaker", "campaign"],
    "路线图": ["roadmap", "timeline", "milestone"],
    "时间轴": ["timeline", "roadmap", "milestone"],
    "金句": ["quote", "editorial", "interview", "card"],
    "语录": ["quote", "editorial", "card"],
    "访谈": ["quote", "interview", "speaker"],
    "电商": ["ecommerce", "product", "hardware", "card"],
    "带货": ["ecommerce", "product", "card"],
    "硬件": ["ecommerce", "hardware", "product", "braun"],
}


def expand_tokens(raw_query: str) -> List[str]:
    raw = re.findall(r"[a-z0-9:_-]+|[\u4e00-\u9fff]+", raw_query.strip().lower())
    seen: set[str] = set()
    out: List[str] = []

    def push(tok: str) -> None:
        t = tok.strip()
        if t and t not in seen:
            seen.add(t)
            out.append(t)

    for tok in raw:
        push(tok)
        if re.fullmatch(r"[\u4e00-\u9fff]+", tok):
            for syn in BILINGUAL_TEMPLATE_SYNONYMS.get(tok, []):
                push(syn)
            if len(tok) >= 3:
                for zh, en_list in BILINGUAL_TEMPLATE_SYNONYMS.items():
                    if zh in tok:
                        push(zh)
                        for syn in en_list:
                            push(syn)
                for i in range(len(tok) - 1):
                    push(tok[i : i + 2])
    return out


def load_registry(registry_path: Path = DEFAULT_REGISTRY) -> Dict[str, Any]:
    if not registry_path.exists():
        if str(SCRIPT_DIR) not in sys.path:
            sys.path.insert(0, str(SCRIPT_DIR))
        import sync_templates  # noqa: E402

        sync_templates.sync_templates(registry_path=registry_path)
    return json.loads(registry_path.read_text(encoding="utf-8"))


def _ratio_matches(requested: str, rec: Dict[str, Any]) -> Tuple[bool, float]:
    req = requested.strip().lower()
    primary = str(rec.get("ratio_label", "")).strip().lower()
    supported = [str(r).strip().lower() for r in rec.get("supported_ratios", [])]
    if req == primary:
        return True, 1.0
    if req in supported:
        return True, 0.85
    if req == "landscape":
        if primary in {r.lower() for r in LANDSCAPE_RATIOS} or any(s in {r.lower() for r in LANDSCAPE_RATIOS} for s in supported):
            return True, 0.8
    if req == "portrait":
        if primary in {r.lower() for r in PORTRAIT_RATIOS} or any(s in {r.lower() for r in PORTRAIT_RATIOS} for s in supported):
            return True, 0.8
    if req == "square" and ("1:1" == primary or "1:1" in supported):
        return True, 0.9
    return False, 0.0


def query_templates(
    query: Optional[str] = None,
    category: Optional[str] = None,
    ratio: Optional[str] = None,
    has_media: Optional[bool] = None,
    is_motion: Optional[bool] = None,
    top_k: int = 3,
    registry_path: Path = DEFAULT_REGISTRY,
    include_remote: bool = False,
    remote_registry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    reg = load_registry(registry_path)
    templates: List[Dict[str, Any]] = []
    for item in reg.get("templates", []):
        entry = dict(item)
        entry.setdefault("source", "local")
        if "path" not in entry and entry.get("filename"):
            entry["path"] = str((TEMPLATES_DIR / entry["filename"]).resolve())
        templates.append(entry)

    # Optional federated merge with remote template packs index (P06)
    if include_remote:
        remote_path = remote_registry_path or (SKILL_ROOT / "references" / "remote_templates_registry.json")
        if remote_path.exists():
            try:
                remote_data = json.loads(remote_path.read_text(encoding="utf-8"))
                local_ids = {t["id"] for t in templates}
                for item in remote_data.get("templates", []):
                    if item.get("id") not in local_ids:
                        entry = dict(item)
                        entry["source"] = "remote"
                        templates.append(entry)
            except Exception:
                pass

    # Hard filters
    filtered: List[Dict[str, Any]] = []
    cat_norm = category.strip().lower() if category else None
    for t in templates:
        if cat_norm and cat_norm != "all":
            t_cat = str(t.get("category", "")).lower()
            if cat_norm == "static":
                if t.get("is_motion"):
                    continue
            elif cat_norm != t_cat:
                continue

        if is_motion is not None and bool(t.get("is_motion", False)) != bool(is_motion):
            continue

        if has_media is not None:
            needs_media = str(t.get("media_requirement", "none")).lower() != "none"
            if needs_media != bool(has_media):
                continue

        if ratio:
            ok_ratio, _ = _ratio_matches(ratio, t)
            if not ok_ratio:
                continue

        filtered.append(t)

    # Score remaining candidates
    raw_terms = re.findall(r"[a-z0-9:_-]+|[\u4e00-\u9fff]+", (query or "").strip().lower())
    scored: List[Dict[str, Any]] = []
    for t in filtered:
        score = 0.0
        breakdown: Dict[str, float] = {}

        if raw_terms:
            id_text = f"{t.get('id', '')} {t.get('filename', '')}".lower()
            title_text = f"{t.get('title', '')} {t.get('subtitle', '')}".lower()
            tags_text = " ".join(str(x) for x in t.get("tags", [])).lower()
            meta_text = " ".join(
                [
                    str(t.get("category", "")),
                    " ".join(str(x) for x in t.get("style_anchors", [])),
                    " ".join(str(x) for x in t.get("slots", [])),
                    str(t.get("ratio_label", "")),
                ]
            ).lower()

            term_hits = 0.0
            for term in raw_terms:
                variants = expand_tokens(term)
                best_t = 0.0
                for v in variants:
                    if v in id_text:
                        best_t = max(best_t, 1.0)
                    elif v in title_text:
                        best_t = max(best_t, 0.95)
                    elif v in tags_text:
                        best_t = max(best_t, 0.88)
                    elif v in meta_text:
                        best_t = max(best_t, 0.65)
                term_hits += best_t
            text_score = round(term_hits / float(len(raw_terms)), 4)
            breakdown["text_match"] = text_score
            score += text_score * 0.78
        else:
            score += 0.5

        if ratio:
            _, r_score = _ratio_matches(ratio, t)
            breakdown["ratio_fit"] = r_score
            score += r_score * 0.22
        else:
            score += 0.15

        if t.get("source") == "local":
            score += 0.03  # Slight preference for locally installed ready-to-use templates

        if raw_terms and breakdown.get("text_match", 0.0) <= 0.0:
            continue

        result_item = {
            "score": round(min(1.0, score), 4),
            "score_breakdown": breakdown,
            **t,
        }
        scored.append(result_item)

    scored.sort(key=lambda item: (-item["score"], item["id"]))
    top = scored[: max(1, top_k)]

    return {
        "query_params": {
            "query": query,
            "category": category,
            "ratio": ratio,
            "has_media": has_media,
            "is_motion": is_motion,
            "top_k": top_k,
            "include_remote": include_remote,
        },
        "total_candidates": len(filtered),
        "returned": len(top),
        "results": top,
    }


def _parse_tri_bool(val: Optional[str]) -> Optional[bool]:
    if val is None or val.lower() == "any":
        return None
    if val.lower() in ("true", "1", "yes"):
        return True
    if val.lower() in ("false", "0", "no"):
        return False
    raise argparse.ArgumentTypeError(f"Expected true/false/any, got: {val}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Search master design templates by bilingual keywords, category, ratio, media, and motion."
    )
    parser.add_argument("--query", "-q", type=str, default=None, help="Bilingual keywords (e.g. 'SaaS 定价', '小红书套图', 'architecture')")
    parser.add_argument(
        "--category", "-c",
        type=str,
        default=None,
        help="Filter by category (poster/ui_bento/slide_deck/social/infographic/diagram/motion/static/all)",
    )
    parser.add_argument("--ratio", "-r", type=str, default=None, help="Filter by aspect ratio (16:9, 3:4, 9:16, 1:1, OG, landscape, portrait)")
    parser.add_argument("--has-media", type=_parse_tri_bool, default=None, help="Filter by image requirement (true/false/any)")
    parser.add_argument("--is-motion", type=_parse_tri_bool, default=None, help="Filter by motion templates (true/false/any)")
    parser.add_argument("--include-remote", action="store_true", help="Also search remote template packs index")
    parser.add_argument("--top-k", "-k", type=int, default=3, help="Number of top templates to return (default: 3)")
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY, help="Override path to templates_registry.json")
    parser.add_argument("--compact", action="store_true", help="Compact single-line JSON output")
    args = parser.parse_args()

    out = query_templates(
        query=args.query,
        category=args.category,
        ratio=args.ratio,
        has_media=args.has_media,
        is_motion=args.is_motion,
        top_k=args.top_k,
        registry_path=args.registry,
        include_remote=args.include_remote,
    )
    if args.compact:
        print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
