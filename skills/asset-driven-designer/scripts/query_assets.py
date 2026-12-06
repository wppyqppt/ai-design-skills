#!/usr/bin/env python3
"""
Asset-Driven Designer — Stage 1: Multi-Dimensional Asset Retrieval CLI.

Combines SQLite FTS5 full-text matching with CIE Lab perceptual color distance,
3x3 safe-zone suitability, aspect ratio compatibility, and brightness targeting.
Outputs compact JSON tailored for AI Agent consumption.
"""

from __future__ import annotations

import argparse
import io
import json
import math
import os
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
import yaml
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = SKILL_ROOT / "references" / "assets.db"
DEFAULT_REGISTRY = SKILL_ROOT / "references" / "source_registry.yaml"
DEFAULT_ICON_DIR = SKILL_ROOT / "assets" / "library" / "icon"
DEFAULT_BG_DIR = SKILL_ROOT / "assets" / "library" / "bg"
DEFAULT_ILLUST_DIR = SKILL_ROOT / "assets" / "library" / "illustration"

LOBE_SLUG_ALIASES: Dict[str, str] = {
    "gpt": "openai",
    "chatgpt": "openai",
    "gpt4": "openai",
    "gpt5": "openai",
    "o1": "openai",
    "o3": "openai",
    "sonnet": "claude",
    "opus": "claude",
    "haiku": "claude",
    "tongyi": "qwen",
    "qianwen": "qwen",
    "moonshot": "kimi",
    "glm": "zhipu",
    "chatglm": "zhipu",
    "llama": "meta",
    "hf": "huggingface",
    "mj": "midjourney",
    "sd": "stability",
    "flux": "flux",
}
LOBE_STOP_WORDS = {
    "logo", "logos", "icon", "icons", "brand", "svg", "ai", "llm",
    "model", "color", "dark", "light", "vector", "badge", "mark",
}

LANDSCAPE_RATIOS = {"21:9", "16:9", "3:2", "4:3", "5:4"}
PORTRAIT_RATIOS = {"9:16", "2:3", "3:4", "4:5"}

# Maps all 12 fine-grained safe zones to canonical 5-bucket template layout classes
TEMPLATE_ZONE_MAP: Dict[str, str] = {
    "left-column": "zone-left-column",
    "top-left": "zone-left-column",
    "bottom-left": "zone-left-column",
    "right-column": "zone-right-column",
    "top-right": "zone-right-column",
    "bottom-right": "zone-right-column",
    "top-half": "zone-top-half",
    "top-bar": "zone-top-half",
    "bottom-bar": "zone-bottom-bar",
    "bottom-half": "zone-bottom-bar",
    "center": "zone-center",
    "center-band": "zone-center",
}

ZH_TO_EN_SYNONYMS: Dict[str, List[str]] = {
    "科技": ["tech", "neural", "ai"],
    "技术": ["tech"],
    "智能": ["tech", "ai", "sparkle"],
    "暗黑": ["dark"],
    "深色": ["dark"],
    "深蓝": ["dark", "blue"],
    "蓝色": ["blue"],
    "浅色": ["light"],
    "明亮": ["light"],
    "暖色": ["warm", "orange"],
    "极简": ["minimal", "editorial"],
    "简约": ["minimal"],
    "编辑": ["editorial"],
    "画册": ["editorial", "paper"],
    "纸张": ["paper"],
    "海报": ["poster"],
    "主视觉": ["hero"],
    "头图": ["hero"],
    "封面": ["hero", "poster"],
    "活力": ["vibrant"],
    "高饱和": ["vibrant"],
    "大促": ["campaign", "vibrant"],
    "促销": ["campaign", "vibrant"],
    "活动": ["campaign"],
    "夏日": ["summer"],
    "星光": ["sparkle"],
    "闪耀": ["sparkle"],
    "云端": ["cloud"],
    "插画": ["illustration"],
    "图标": ["icon"],
    "背景": ["bg"],
    "底图": ["bg"],
    "横屏": ["landscape"],
    "竖屏": ["portrait"],
    "方形": ["square"],
    "红色": ["red"],
    "橙色": ["orange"],
    "紫色": ["purple"],
    "绿色": ["green"],
    "白色": ["white"],
    "黑色": ["black"],
}


# ---------------------------------------------------------------------------
# Color Math: sRGB -> CIE L*a*b* (D65) & Perceptual Delta-E
# ---------------------------------------------------------------------------
def parse_hex(hex_str: str) -> Tuple[int, int, int]:
    cleaned = hex_str.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(c * 2 for c in cleaned)
    if len(cleaned) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", cleaned):
        raise ValueError(f"Invalid hex color: {hex_str}")
    return int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16)


def rgb_to_lab(rgb: Tuple[int, int, int]) -> Tuple[float, float, float]:
    def linearize(c: float) -> float:
        v = c / 255.0
        return ((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92

    r, g, b = linearize(rgb[0]), linearize(rgb[1]), linearize(rgb[2])
    # sRGB to XYZ (D65)
    x = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047
    y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750) / 1.00000
    z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883

    def f(t: float) -> float:
        return t ** (1.0 / 3.0) if t > 0.008856 else (7.787 * t) + (16.0 / 116.0)

    fx, fy, fz = f(x), f(y), f(z)
    L = (116.0 * fy) - 16.0
    a = 500.0 * (fx - fy)
    b_val = 200.0 * (fy - fz)
    return L, a, b_val


def delta_e_lab(hex_a: str, hex_b: str) -> float:
    l1, a1, b1 = rgb_to_lab(parse_hex(hex_a))
    l2, a2, b2 = rgb_to_lab(parse_hex(hex_b))
    return math.sqrt((l1 - l2) ** 2 + (a1 - a2) ** 2 + (b1 - b2) ** 2)


def color_similarity_score(target_hex: str, dominant_hex_list: List[str]) -> Tuple[float, Optional[float]]:
    if not dominant_hex_list:
        return 0.25, None
    weights = [1.0, 0.88, 0.75]
    best_sim = 0.0
    best_de = float("inf")
    for idx, hx in enumerate(dominant_hex_list[:3]):
        try:
            de = delta_e_lab(target_hex, hx)
        except ValueError:
            continue
        w = weights[idx] if idx < len(weights) else 0.7
        sim = math.exp(-de / 38.0) * w
        if sim > best_sim:
            best_sim = sim
            best_de = de
    return round(best_sim, 4), (round(best_de, 2) if best_de < float("inf") else None)


# ---------------------------------------------------------------------------
# Multi-Dimensional Scoring
# ---------------------------------------------------------------------------
def expand_query_tokens(raw_query: str) -> List[str]:
    """Tokenize mixed English/Chinese queries, emit CJK bigrams, and expand design synonyms."""
    raw_tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", raw_query.strip().lower())
    seen: set[str] = set()
    tokens: List[str] = []

    def push(t: str) -> None:
        if t and t not in seen:
            seen.add(t)
            tokens.append(t)

    for tok in raw_tokens:
        push(tok)
        if re.fullmatch(r"[\u4e00-\u9fff]+", tok):
            # Exact Chinese phrase synonym match
            for syn in ZH_TO_EN_SYNONYMS.get(tok, []):
                push(syn)
            # Substring synonym & bigram expansion for compound Chinese queries (e.g. "科技深蓝背景")
            if len(tok) >= 3:
                for zh_key, en_list in ZH_TO_EN_SYNONYMS.items():
                    if zh_key in tok:
                        push(zh_key)
                        for syn in en_list:
                            push(syn)
                for i in range(len(tok) - 1):
                    push(tok[i : i + 2])
    return tokens


def build_fts_query(raw_query: str) -> str:
    tokens = expand_query_tokens(raw_query)
    if not tokens:
        return ""
    # Use OR between prefix tokens so multi-word and bilingual queries gracefully rank partial matches
    parts = [f'"{tok}"*' for tok in tokens]
    return " OR ".join(parts)


def compute_lexical_fallback_score(query: str, row: sqlite3.Row) -> float:
    raw_tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", query.lower())
    if not raw_tokens:
        return 0.0
    haystack = " ".join(
        [
            str(row["tags"] or ""),
            str(row["folder_category"] or ""),
            str(row["uri"] or ""),
            str(row["asset_type"] or ""),
            str(row["format"] or ""),
        ]
    ).lower()
    matched_groups = 0
    for tok in raw_tokens:
        variants = expand_query_tokens(tok)
        if any(v in haystack for v in variants):
            matched_groups += 1
    return matched_groups / float(len(raw_tokens))


def ratio_match_score(target_ratio: str, asset_ratio: str, width: int, height: int) -> float:
    t = target_ratio.strip().lower()
    a = (asset_ratio or "").strip().lower()
    if t == a:
        return 1.0
    if t == "landscape":
        return 1.0 if (a in LANDSCAPE_RATIOS or (width > height > 0)) else 0.15
    if t == "portrait":
        return 1.0 if (a in PORTRAIT_RATIOS or (height > width > 0)) else 0.15
    if t == "square":
        return 1.0 if a == "1:1" else 0.2

    # Numeric aspect ratio closeness
    m_t = re.fullmatch(r"(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)", t)
    if m_t and width > 0 and height > 0:
        target_val = float(m_t.group(1)) / float(m_t.group(2))
        actual_val = width / float(height)
        rel_err = abs(actual_val - target_val) / max(target_val, 1e-6)
        return max(0.0, math.exp(-rel_err * 2.5))
    return 0.35


def brightness_match_score(pref: str, score: float) -> float:
    p = pref.strip().lower()
    if p == "dark":
        if score <= 38.0:
            return 1.0
        if score <= 55.0:
            return max(0.2, 1.0 - (score - 38.0) / 25.0)
        return 0.05
    if p == "light":
        if score >= 62.0:
            return 1.0
        if score >= 45.0:
            return max(0.2, 1.0 - (62.0 - score) / 25.0)
        return 0.05
    if p == "midtone":
        dist = abs(score - 50.0)
        return max(0.1, 1.0 - dist / 40.0)
    return 0.5


def safe_zone_match_score(prefer_zone: str, safe_zones: Dict[str, Any]) -> float:
    pz = prefer_zone.strip().lower()
    best_zone = str(safe_zones.get("best_zone", "")).lower()
    recommended = [str(z).lower() for z in safe_zones.get("recommended_zones", [])]
    zone_scores = {str(k).lower(): float(v) for k, v in safe_zones.get("zone_scores", {}).items()}

    if pz == best_zone:
        return 1.0
    if pz in zone_scores:
        # Compare requested zone's edge variance against the image's calmest zone
        min_v = min(zone_scores.values()) if zone_scores else 0.0
        z_v = zone_scores[pz]
        calmness = math.exp(-z_v / 30.0)
        rel = math.exp(-max(0.0, z_v - min_v) / 20.0)
        rank_bonus = 0.15 if pz in recommended[:3] else 0.0
        return min(1.0, round(0.55 * calmness + 0.35 * rel + rank_bonus, 4))
    if pz in recommended:
        return 0.75
    return 0.2


def recommended_text_tone_for_brightness(brightness: float) -> str:
    if brightness < 45.0:
        return "light"
    if brightness > 62.0:
        return "dark"
    return "light-with-dark-scrim"


# ---------------------------------------------------------------------------
# Query Engine
# ---------------------------------------------------------------------------
def query_assets(
    db_path: Path,
    query: Optional[str] = None,
    asset_type: Optional[str] = None,
    ratio: Optional[str] = None,
    prefer_zone: Optional[str] = None,
    target_hex: Optional[str] = None,
    brightness: Optional[str] = None,
    category: Optional[str] = None,
    require_current_color: bool = False,
    top_k: int = 5,
    auto_ingest: bool = False,
) -> Dict[str, Any]:
    auto_ingested = False
    if not db_path.exists():
        if auto_ingest or db_path.resolve() == DEFAULT_DB.resolve():
            # Seamless first-run cold-start bootstrap from built-in local library
            script_dir = Path(__file__).resolve().parent
            if str(script_dir) not in sys.path:
                sys.path.insert(0, str(script_dir))
            import ingest_assets as _ingest  # noqa: E402

            reg_path = _ingest.DEFAULT_REGISTRY
            reg = {}
            if reg_path.exists():
                import yaml

                reg = yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}
            boot_conn = _ingest.init_db(db_path)
            for root_cfg in reg.get("local_roots", []):
                if not root_cfg.get("enabled", True):
                    continue
                target = _ingest.resolve_local_path(root_cfg["path"])
                _ingest.ingest_local_directory(
                    conn=boot_conn,
                    root_dir=target,
                    default_category=root_cfg.get("default_category", "general"),
                    base_tags=root_cfg.get("tags", []),
                    folder_type_map=root_cfg.get("folder_type_map"),
                    recursive=bool(root_cfg.get("recursive", True)),
                    source_type="local",
                )
            boot_conn.close()
            auto_ingested = True
        else:
            return {
                "error": f"Asset database not found at {db_path}. Run scripts/ingest_assets.py first (or pass --auto-ingest).",
                "recommended_tier": "tier2_or_tier3",
                "results": [],
            }

    if target_hex:
        parse_hex(target_hex)  # Validate early

    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row

    # Step 1: Collect FTS5 bm25 ranks if query is provided
    fts_scores: Dict[int, float] = {}
    if query and query.strip():
        fts_expr = build_fts_query(query)
        if fts_expr:
            try:
                rows = conn.execute(
                    """
                    SELECT rowid AS id, bm25(assets_fts) AS rank
                    FROM assets_fts
                    WHERE assets_fts MATCH ?
                    """,
                    (fts_expr,),
                ).fetchall()
                # bm25 in SQLite FTS5 returns negative values (more negative = better match)
                if rows:
                    raw_vals = [-float(r["rank"]) for r in rows]
                    max_val = max(max(raw_vals), 1e-6)
                    for r, rv in zip(rows, raw_vals):
                        fts_scores[int(r["id"])] = min(1.0, 0.35 + 0.65 * (rv / max_val))
            except sqlite3.OperationalError:
                pass

    # Step 2: Fetch filtered candidate pool
    where_clauses: List[str] = []
    params: List[Any] = []

    if asset_type and asset_type.lower() != "any":
        t = asset_type.lower()
        if t == "svg":
            where_clauses.append("(format = 'svg' OR asset_type = 'svg')")
        elif t == "icon":
            where_clauses.append("(asset_type = 'icon' OR folder_category LIKE '%icon%')")
        else:
            where_clauses.append("asset_type = ?")
            params.append(t)

    if category:
        where_clauses.append("LOWER(folder_category) = LOWER(?)")
        params.append(category)

    if require_current_color:
        where_clauses.append("supports_current_color = 1")

    sql = "SELECT * FROM assets"
    if where_clauses:
        sql += " WHERE " + " AND ".join(where_clauses)

    candidates = conn.execute(sql, params).fetchall()
    conn.close()

    # Step 3: Score every candidate across active dimensions
    weights: Dict[str, float] = {}
    if query and query.strip():
        weights["text"] = 0.40
    if target_hex:
        weights["color"] = 0.25
    if prefer_zone:
        weights["zone"] = 0.20
    if ratio:
        weights["ratio"] = 0.15
    if brightness:
        weights["brightness"] = 0.15

    total_weight = sum(weights.values()) or 1.0

    scored: List[Dict[str, Any]] = []
    for row in candidates:
        row_id = int(row["id"])
        dominant_hex_list = json.loads(row["dominant_hex_list"] or "[]")
        safe_zones = json.loads(row["safe_zones_json"] or "{}")
        bri = float(row["brightness_score"] if row["brightness_score"] is not None else 50.0)

        breakdown: Dict[str, Any] = {}
        weighted_sum = 0.0

        text_matched = True
        if "text" in weights:
            fts_s = fts_scores.get(row_id, 0.0)
            lex_s = compute_lexical_fallback_score(query or "", row)
            text_s = max(fts_s, lex_s * 0.92)
            text_matched = text_s > 0.0
            breakdown["text_match"] = round(text_s, 4)
            weighted_sum += weights["text"] * text_s

        color_de: Optional[float] = None
        if "color" in weights and target_hex:
            c_sim, color_de = color_similarity_score(target_hex, dominant_hex_list)
            breakdown["color_similarity"] = c_sim
            if color_de is not None:
                breakdown["min_delta_e"] = color_de
            weighted_sum += weights["color"] * c_sim

        if "zone" in weights and prefer_zone:
            z_s = safe_zone_match_score(prefer_zone, safe_zones)
            breakdown["safe_zone_fit"] = round(z_s, 4)
            weighted_sum += weights["zone"] * z_s

        if "ratio" in weights and ratio:
            r_s = ratio_match_score(ratio, row["aspect_ratio_label"], int(row["width"] or 0), int(row["height"] or 0))
            breakdown["ratio_fit"] = round(r_s, 4)
            weighted_sum += weights["ratio"] * r_s

        if "brightness" in weights and brightness:
            b_s = brightness_match_score(brightness, bri)
            breakdown["brightness_fit"] = round(b_s, 4)
            weighted_sum += weights["brightness"] * b_s

        # If no scoring dimensions were supplied, score neutrally by recency/id
        final_score = round(weighted_sum / total_weight, 4) if weights else 1.0

        # When an explicit text query yields zero lexical/FTS signal, penalize so unrelated assets
        # never falsely clear the >= 0.65 Tier-1 threshold, and drop 0.0 pure-text misses.
        if "text" in weights and not text_matched:
            if len(weights) == 1:
                continue
            final_score = round(final_score * 0.45, 4)

        best_zone = safe_zones.get("best_zone")
        template_zone_cls = TEMPLATE_ZONE_MAP.get(str(best_zone or "").lower(), "zone-left-column")

        scored.append(
            {
                "id": row_id,
                "score": final_score,
                "text_matched": text_matched,
                "score_breakdown": breakdown,
                "source_type": row["source_type"],
                "asset_type": row["asset_type"],
                "uri": row["uri"],
                "format": row["format"],
                "width": row["width"],
                "height": row["height"],
                "aspect_ratio_label": row["aspect_ratio_label"],
                "dominant_hex_list": dominant_hex_list,
                "brightness_score": bri,
                "recommended_text_tone": recommended_text_tone_for_brightness(bri),
                "best_safe_zone": best_zone,
                "template_zone_class": template_zone_cls,
                "recommended_safe_zones": safe_zones.get("recommended_zones", []),
                "safe_zones_summary": {
                    "zone_scores": safe_zones.get("zone_scores", {}),
                    "zone_brightness": safe_zones.get("zone_brightness", {}),
                }
                if "zone_scores" in safe_zones
                else safe_zones,
                "svg_viewbox": row["svg_viewbox"],
                "supports_current_color": bool(row["supports_current_color"])
                if row["supports_current_color"] is not None
                else None,
                "folder_category": row["folder_category"],
                "tags": row["tags"],
            }
        )

    scored.sort(key=lambda item: (-item["score"], item["id"]))
    top_results = scored[: max(1, top_k)]
    max_score = top_results[0]["score"] if top_results else 0.0

    return {
        "query_params": {
            "query": query,
            "type": asset_type,
            "ratio": ratio,
            "prefer_zone": prefer_zone,
            "target_hex": target_hex,
            "brightness": brightness,
            "category": category,
            "top_k": top_k,
        },
        "auto_ingested": auto_ingested,
        "total_candidates": len(candidates),
        "returned": len(top_results),
        "max_score": max_score,
        "recommended_tier": "tier1_local" if max_score >= 0.65 else "tier2_or_tier3",
        "results": top_results,
    }


def fetch_and_cache_iconify_icons(
    query: str,
    db_path: Path,
    icon_dir: Path = DEFAULT_ICON_DIR,
    registry_path: Path = DEFAULT_REGISTRY,
    limit: int = 3,
) -> Dict[str, Any]:
    """Query Iconify Public API from source_registry.yaml, save SVGs locally, and ingest into SQLite."""
    reg: Dict[str, Any] = {}
    if registry_path.exists():
        reg = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
    ic_cfg = reg.get("external_apis", {}).get("iconify", {})
    search_ep = ic_cfg.get("search_endpoint", "https://api.iconify.design/search")
    dl_tpl = ic_cfg.get("svg_download_template", "https://api.iconify.design/{prefix}/{name}.svg")
    preferred_prefixes = ic_cfg.get("recommended_prefixes", ["lucide", "tabler", "ph", "heroicons"])

    fetched: List[str] = []
    errors: List[str] = []

    try:
        resp = requests.get(search_ep, params={"query": query, "limit": max(12, limit * 4)}, timeout=12)
        resp.raise_for_status()
        icons_raw: List[str] = resp.json().get("icons", [])
    except Exception as exc:
        return {"attempted": True, "fetched": [], "errors": [f"Iconify search failed: {exc}"]}

    if not icons_raw:
        return {"attempted": True, "fetched": [], "errors": []}

    def pref_rank(icon_id: str) -> Tuple[int, str]:
        prefix = icon_id.split(":", 1)[0] if ":" in icon_id else ""
        try:
            return (preferred_prefixes.index(prefix), icon_id)
        except ValueError:
            return (len(preferred_prefixes), icon_id)

    ranked_icons = sorted(icons_raw, key=pref_rank)[: max(1, limit)]
    icon_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from ingest_assets import (  # noqa: E402
        analyze_svg_bytes,
        build_tags,
        init_db,
        md5_bytes,
        upsert_asset,
    )

    conn = init_db(db_path)
    try:
        for icon_id in ranked_icons:
            if ":" not in icon_id:
                continue
            prefix, name = icon_id.split(":", 1)
            url = dl_tpl.format(prefix=prefix, name=name)
            try:
                svg_resp = requests.get(url, params={"color": "currentColor"}, timeout=12)
                svg_resp.raise_for_status()
                svg_bytes = svg_resp.content
                if b"<svg" not in svg_bytes.lower():
                    continue
                safe_fname = re.sub(r"[^A-Za-z0-9._-]+", "_", f"iconify_{prefix}_{name}.svg")
                dest = icon_dir / safe_fname
                dest.write_bytes(svg_bytes)

                features = analyze_svg_bytes(svg_bytes)
                tags = build_tags(
                    base_tags=["iconify", prefix, "outline", query],
                    rel_path=f"icon/{safe_fname}",
                    folder_category="icon",
                    asset_type="icon",
                    fmt="svg",
                    aspect_ratio_label=features["aspect_ratio_label"],
                    brightness_score=features["brightness_score"],
                    dominant_hex_list=features["dominant_hex_list"],
                    supports_current_color=features["supports_current_color"],
                )
                upsert_asset(
                    conn,
                    {
                        "source_type": "iconify",
                        "uri": str(dest.resolve()),
                        "file_hash": md5_bytes(svg_bytes),
                        "format": "svg",
                        "width": features["width"],
                        "height": features["height"],
                        "aspect_ratio_label": features["aspect_ratio_label"],
                        "dominant_hex_list": features["dominant_hex_list"],
                        "brightness_score": features["brightness_score"],
                        "safe_zones_json": features["safe_zones_json"],
                        "tags": tags,
                        "folder_category": "icon",
                        "asset_type": "icon",
                        "svg_viewbox": features["svg_viewbox"],
                        "supports_current_color": features["supports_current_color"],
                    },
                )
                fetched.append(str(dest.resolve()))
            except Exception as exc:
                errors.append(f"{icon_id}: {exc}")
        conn.commit()
    finally:
        conn.close()

    return {"attempted": True, "fetched": fetched, "errors": errors}


def _load_registry(registry_path: Path = DEFAULT_REGISTRY) -> Dict[str, Any]:
    if registry_path.exists():
        return yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
    return {}


def _import_ingest_helpers():
    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import ingest_assets as _ingest  # noqa: E402

    return _ingest


def _save_and_ingest_raster(
    conn: sqlite3.Connection,
    raw_bytes: bytes,
    dest_dir: Path,
    filename_stem: str,
    source_type: str,
    asset_type: str,
    base_tags: List[str],
    remote_meta: Dict[str, Any],
    max_long_edge: int = 1920,
) -> str:
    """Resize raster to long edge <= max_long_edge, write locally, extract K-Means + 3x3 safe zones, and upsert."""
    _ingest = _import_ingest_helpers()
    dest_dir.mkdir(parents=True, exist_ok=True)

    with Image.open(io.BytesIO(raw_bytes)) as img:
        img.load()
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        w, h = img.size
        if max(w, h) > max_long_edge:
            scale = max_long_edge / float(max(w, h))
            new_size = (max(1, int(round(w * scale))), max(1, int(round(h * scale))))
            img = img.resize(new_size, Image.Resampling.LANCZOS)

        buf = io.BytesIO()
        if has_alpha and asset_type == "illustration":
            ext = "png"
            img.convert("RGBA").save(buf, format="PNG", optimize=True)
        else:
            ext = "jpg"
            if img.mode != "RGB":
                if has_alpha:
                    rgba = img.convert("RGBA")
                    bg = Image.new("RGB", rgba.size, (255, 255, 255))
                    bg.paste(rgba, mask=rgba.split()[3])
                    img = bg
                else:
                    img = img.convert("RGB")
            img.save(buf, format="JPEG", quality=88, optimize=True)
        encoded = buf.getvalue()

    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", f"{filename_stem}.{ext}")
    dest = dest_dir / safe_name
    dest.write_bytes(encoded)

    features = _ingest.analyze_raster_bytes(encoded)
    features["safe_zones_json"]["remote_meta"] = remote_meta

    folder_cat = dest_dir.name or asset_type
    tags = _ingest.build_tags(
        base_tags=base_tags,
        rel_path=f"{folder_cat}/{safe_name}",
        folder_category=folder_cat,
        asset_type=asset_type,
        fmt=ext,
        aspect_ratio_label=features["aspect_ratio_label"],
        brightness_score=features["brightness_score"],
        dominant_hex_list=features["dominant_hex_list"],
        supports_current_color=None,
    )
    _ingest.upsert_asset(
        conn,
        {
            "source_type": source_type,
            "uri": str(dest.resolve()),
            "file_hash": _ingest.md5_bytes(encoded),
            "format": ext,
            "width": features["width"],
            "height": features["height"],
            "aspect_ratio_label": features["aspect_ratio_label"],
            "dominant_hex_list": features["dominant_hex_list"],
            "brightness_score": features["brightness_score"],
            "safe_zones_json": features["safe_zones_json"],
            "tags": tags,
            "folder_category": folder_cat,
            "asset_type": asset_type,
            "svg_viewbox": None,
            "supports_current_color": None,
        },
    )
    return str(dest.resolve())


def fetch_and_cache_lobe_icons(
    query: str,
    db_path: Path,
    icon_dir: Path = DEFAULT_ICON_DIR,
    registry_path: Path = DEFAULT_REGISTRY,
    prefer_color: bool = True,
    limit: int = 2,
) -> Dict[str, Any]:
    """Fetch AI/LLM brand SVGs from LobeHub Icons static CDN, cache locally, and upsert into SQLite."""
    reg = _load_registry(registry_path)
    cfg = reg.get("external_apis", {}).get("lobe_icons", {})
    primary_tpl = cfg.get(
        "svg_download_template",
        "https://unpkg.com/@lobehub/icons-static-svg@latest/icons/{slug}.svg",
    )
    mirrors = list(cfg.get("mirror_templates", []))
    templates = [primary_tpl] + [m for m in mirrors if m != primary_tpl]
    known_slugs = {str(s).lower() for s in cfg.get("known_slugs", [])}
    color_suffix = str(cfg.get("color_variant_suffix", "-color"))

    raw_tokens = re.findall(r"[a-z0-9-]+", query.lower())
    candidate_slugs: List[str] = []

    def _add_slug(s: str) -> None:
        s_clean = s.strip("-").lower()
        if s_clean and s_clean not in LOBE_STOP_WORDS and s_clean not in candidate_slugs:
            candidate_slugs.append(s_clean)

    for tok in raw_tokens:
        if tok in LOBE_SLUG_ALIASES:
            _add_slug(LOBE_SLUG_ALIASES[tok])
        if tok in known_slugs:
            _add_slug(tok)
    for tok in raw_tokens:
        if len(tok) >= 2 and tok not in LOBE_STOP_WORDS:
            _add_slug(tok)

    if not candidate_slugs:
        return {"attempted": True, "provider": "lobe_icons", "fetched": [], "errors": ["No valid brand slug in query"]}

    _ingest = _import_ingest_helpers()
    icon_dir.mkdir(parents=True, exist_ok=True)
    fetched: List[str] = []
    errors: List[str] = []

    conn = _ingest.init_db(db_path)
    try:
        for slug in candidate_slugs[: max(1, limit)]:
            variants = [f"{slug}{color_suffix}", slug] if prefer_color else [slug, f"{slug}{color_suffix}"]
            saved = False
            last_err = ""
            for variant in variants:
                if saved:
                    break
                for tpl in templates:
                    url = tpl.format(slug=variant)
                    try:
                        resp = requests.get(url, headers={"User-Agent": "asset-driven-designer/2.0"}, timeout=12)
                        if resp.status_code != 200:
                            last_err = f"HTTP {resp.status_code} ({url})"
                            continue
                        svg_bytes = resp.content
                        if b"<svg" not in svg_bytes.lower():
                            last_err = f"Non-SVG payload ({url})"
                            continue
                        safe_fname = re.sub(r"[^A-Za-z0-9._-]+", "_", f"lobe_{slug}.svg")
                        dest = icon_dir / safe_fname
                        dest.write_bytes(svg_bytes)

                        features = _ingest.analyze_svg_bytes(svg_bytes)
                        features["safe_zones_json"]["remote_meta"] = {
                            "provider": "lobe_icons",
                            "slug": variant,
                            "license": cfg.get("license", "MIT"),
                            "source_url": url,
                        }
                        tags = _ingest.build_tags(
                            base_tags=["lobe", "lobehub", "ai", "brand", "logo", slug, query],
                            rel_path=f"icon/{safe_fname}",
                            folder_category="icon",
                            asset_type="icon",
                            fmt="svg",
                            aspect_ratio_label=features["aspect_ratio_label"],
                            brightness_score=features["brightness_score"],
                            dominant_hex_list=features["dominant_hex_list"],
                            supports_current_color=features["supports_current_color"],
                        )
                        _ingest.upsert_asset(
                            conn,
                            {
                                "source_type": "lobe_icons",
                                "uri": str(dest.resolve()),
                                "file_hash": _ingest.md5_bytes(svg_bytes),
                                "format": "svg",
                                "width": features["width"],
                                "height": features["height"],
                                "aspect_ratio_label": features["aspect_ratio_label"],
                                "dominant_hex_list": features["dominant_hex_list"],
                                "brightness_score": features["brightness_score"],
                                "safe_zones_json": features["safe_zones_json"],
                                "tags": tags,
                                "folder_category": "icon",
                                "asset_type": "icon",
                                "svg_viewbox": features["svg_viewbox"],
                                "supports_current_color": features["supports_current_color"],
                            },
                        )
                        fetched.append(str(dest.resolve()))
                        saved = True
                        break
                    except Exception as exc:
                        last_err = f"{url}: {exc}"
            if not saved and last_err:
                errors.append(f"{slug}: {last_err}")
        conn.commit()
    finally:
        conn.close()

    return {"attempted": True, "provider": "lobe_icons", "fetched": fetched, "errors": errors}


def fetch_and_cache_openverse_images(
    query: str,
    db_path: Path,
    asset_type: str = "bg",
    ratio: Optional[str] = None,
    cache_dir: Optional[Path] = None,
    registry_path: Path = DEFAULT_REGISTRY,
    limit: int = 2,
) -> Dict[str, Any]:
    """Search Openverse API (strictly license=cc0,pdm), download <=1920px images locally, and ingest into SQLite."""
    reg = _load_registry(registry_path)
    cfg = reg.get("external_apis", {}).get("openverse", {})
    search_ep = cfg.get("search_endpoint", "https://api.openverse.org/v1/images/")
    ar_map = cfg.get("aspect_ratio_map", {})

    params: Dict[str, Any] = {
        "q": query,
        "license": "cc0,pdm",
        "mature": "false",
        "page_size": max(8, limit * 4),
    }
    if ratio:
        r_low = ratio.strip().lower()
        mapped = ar_map.get(ratio) or ar_map.get(r_low)
        if not mapped:
            if r_low == "landscape":
                mapped = "wide"
            elif r_low == "portrait":
                mapped = "tall"
            elif r_low == "square":
                mapped = "square"
        if mapped:
            params["aspect_ratio"] = mapped

    fetched: List[str] = []
    errors: List[str] = []
    headers = {"User-Agent": "asset-driven-designer/2.0 (https://github.com/ai-design-skills)"}

    try:
        resp = requests.get(search_ep, params=params, headers=headers, timeout=15)
        resp.raise_for_status()
        results = resp.json().get("results", [])
    except Exception as exc:
        return {"attempted": True, "provider": "openverse", "fetched": [], "errors": [f"Openverse search failed: {exc}"]}

    if not results:
        return {"attempted": True, "provider": "openverse", "fetched": [], "errors": []}

    target_type = "illustration" if asset_type == "illustration" else "bg"
    dest_dir = cache_dir or (DEFAULT_ILLUST_DIR if target_type == "illustration" else DEFAULT_BG_DIR)

    # Prefer higher-resolution candidates that have valid CC0/PDM license
    def _rank(item: Dict[str, Any]) -> Tuple[int, int]:
        w = int(item.get("width") or 0)
        h = int(item.get("height") or 0)
        return (0 if max(w, h) >= 800 else 1, -(w * h))

    ranked = sorted(results, key=_rank)
    _ingest = _import_ingest_helpers()
    conn = _ingest.init_db(db_path)
    try:
        for item in ranked:
            if len(fetched) >= max(1, limit):
                break
            lic = str(item.get("license", "")).lower()
            if lic and lic not in ("cc0", "pdm"):
                continue
            img_url = item.get("url")
            item_id = str(item.get("id") or "")[:16]
            if not img_url or not item_id:
                continue
            try:
                dl = requests.get(img_url, headers=headers, timeout=20)
                dl.raise_for_status()
                title = str(item.get("title") or "")
                item_tags = [str(t.get("name", "")) for t in (item.get("tags") or []) if isinstance(t, dict)][:6]
                remote_meta = {
                    "provider": "openverse",
                    "id": item_id,
                    "license": lic or "cc0",
                    "license_url": item.get("license_url"),
                    "creator": item.get("creator"),
                    "source_url": img_url,
                    "landing_url": item.get("foreign_landing_url"),
                }
                saved_path = _save_and_ingest_raster(
                    conn=conn,
                    raw_bytes=dl.content,
                    dest_dir=dest_dir,
                    filename_stem=f"openverse_{item_id}",
                    source_type="openverse",
                    asset_type=target_type,
                    base_tags=["openverse", "cc0", query, title, *item_tags],
                    remote_meta=remote_meta,
                )
                fetched.append(saved_path)
            except Exception as exc:
                errors.append(f"openverse:{item_id}: {exc}")
        conn.commit()
    finally:
        conn.close()

    return {"attempted": True, "provider": "openverse", "fetched": fetched, "errors": errors}


def fetch_and_cache_stock_images(
    query: str,
    db_path: Path,
    asset_type: str = "bg",
    ratio: Optional[str] = None,
    cache_dir: Optional[Path] = None,
    registry_path: Path = DEFAULT_REGISTRY,
    limit: int = 2,
) -> Dict[str, Any]:
    """Search configured commercial-free stock APIs (Pexels -> Pixabay -> Unsplash), cache locally & ingest."""
    reg = _load_registry(registry_path)
    apis = reg.get("external_apis", {})
    target_type = "illustration" if asset_type == "illustration" else "bg"
    dest_dir = cache_dir or (DEFAULT_ILLUST_DIR if target_type == "illustration" else DEFAULT_BG_DIR)

    pexels_key = os.environ.get(apis.get("pexels", {}).get("api_key_env", "PEXELS_API_KEY"))
    pixabay_key = os.environ.get(apis.get("pixabay", {}).get("api_key_env", "PIXABAY_API_KEY"))
    unsplash_key = os.environ.get(apis.get("unsplash", {}).get("api_key_env", "UNSPLASH_ACCESS_KEY"))

    if not any([pexels_key, pixabay_key, unsplash_key]):
        return {
            "attempted": False,
            "providers_checked": ["pexels", "pixabay", "unsplash"],
            "reason": "No stock API keys configured (set PEXELS_API_KEY, PIXABAY_API_KEY, or UNSPLASH_ACCESS_KEY).",
            "fetched": [],
            "errors": [],
        }

    fetched: List[str] = []
    errors: List[str] = []
    providers_used: List[str] = []
    headers_ua = {"User-Agent": "asset-driven-designer/2.0"}
    _ingest = _import_ingest_helpers()
    conn = _ingest.init_db(db_path)

    def _map_orientation(cfg_key: str, default_map: Dict[str, str]) -> Optional[str]:
        if not ratio:
            return None
        omap = apis.get(cfg_key, {}).get("orientation_map", default_map)
        r_low = ratio.strip().lower()
        return omap.get(ratio) or omap.get(r_low) or (
            default_map.get("16:9") if r_low == "landscape"
            else default_map.get("9:16") if r_low == "portrait"
            else default_map.get("1:1") if r_low == "square"
            else None
        )

    try:
        # 1. Pexels
        if pexels_key and len(fetched) < limit:
            providers_used.append("pexels")
            cfg = apis.get("pexels", {})
            ep = cfg.get("search_endpoint", "https://api.pexels.com/v1/search")
            params: Dict[str, Any] = {"query": query, "per_page": max(6, limit * 3)}
            ori = _map_orientation("pexels", {"16:9": "landscape", "9:16": "portrait", "1:1": "square"})
            if ori:
                params["orientation"] = ori
            try:
                resp = requests.get(ep, params=params, headers={**headers_ua, "Authorization": pexels_key}, timeout=15)
                resp.raise_for_status()
                for photo in resp.json().get("photos", []):
                    if len(fetched) >= limit:
                        break
                    pid = str(photo.get("id", ""))
                    src = photo.get("src", {})
                    dl_url = src.get("large2x") or src.get("large") or src.get("original")
                    if not pid or not dl_url:
                        continue
                    try:
                        dl = requests.get(dl_url, headers=headers_ua, timeout=20)
                        dl.raise_for_status()
                        saved = _save_and_ingest_raster(
                            conn=conn,
                            raw_bytes=dl.content,
                            dest_dir=dest_dir,
                            filename_stem=f"pexels_{pid}",
                            source_type="pexels",
                            asset_type=target_type,
                            base_tags=["pexels", "stock", query, str(photo.get("alt") or "")],
                            remote_meta={
                                "provider": "pexels",
                                "id": pid,
                                "license": cfg.get("license", "Pexels License"),
                                "photographer": photo.get("photographer"),
                                "source_url": dl_url,
                                "landing_url": photo.get("url"),
                            },
                        )
                        fetched.append(saved)
                    except Exception as exc:
                        errors.append(f"pexels:{pid}: {exc}")
            except Exception as exc:
                errors.append(f"pexels search: {exc}")

        # 2. Pixabay
        if pixabay_key and len(fetched) < limit:
            providers_used.append("pixabay")
            cfg = apis.get("pixabay", {})
            ep = cfg.get("search_endpoint", "https://pixabay.com/api/")
            params = {
                "key": pixabay_key,
                "q": query,
                "per_page": max(6, limit * 3),
                "safesearch": "true",
                "image_type": "illustration" if target_type == "illustration" else "photo",
            }
            ori = _map_orientation("pixabay", {"16:9": "horizontal", "9:16": "vertical", "1:1": "all"})
            if ori:
                params["orientation"] = ori
            try:
                resp = requests.get(ep, params=params, headers=headers_ua, timeout=15)
                resp.raise_for_status()
                for hit in resp.json().get("hits", []):
                    if len(fetched) >= limit:
                        break
                    hid = str(hit.get("id", ""))
                    dl_url = hit.get("largeImageURL") or hit.get("webformatURL")
                    if not hid or not dl_url:
                        continue
                    try:
                        dl = requests.get(dl_url, headers=headers_ua, timeout=20)
                        dl.raise_for_status()
                        hit_tags = [t.strip() for t in str(hit.get("tags") or "").split(",") if t.strip()]
                        saved = _save_and_ingest_raster(
                            conn=conn,
                            raw_bytes=dl.content,
                            dest_dir=dest_dir,
                            filename_stem=f"pixabay_{hid}",
                            source_type="pixabay",
                            asset_type=target_type,
                            base_tags=["pixabay", "stock", query, *hit_tags],
                            remote_meta={
                                "provider": "pixabay",
                                "id": hid,
                                "license": cfg.get("license", "Pixabay Content License"),
                                "creator": hit.get("user"),
                                "source_url": dl_url,
                                "landing_url": hit.get("pageURL"),
                            },
                        )
                        fetched.append(saved)
                    except Exception as exc:
                        errors.append(f"pixabay:{hid}: {exc}")
            except Exception as exc:
                errors.append(f"pixabay search: {exc}")

        # 3. Unsplash
        if unsplash_key and len(fetched) < limit:
            providers_used.append("unsplash")
            cfg = apis.get("unsplash", {})
            ep = cfg.get("search_endpoint", "https://api.unsplash.com/search/photos")
            params = {"query": query, "per_page": max(6, limit * 3), "content_filter": "high"}
            ori = _map_orientation("unsplash", {"16:9": "landscape", "9:16": "portrait", "1:1": "squarish"})
            if ori:
                params["orientation"] = ori
            try:
                resp = requests.get(
                    ep,
                    params=params,
                    headers={**headers_ua, "Authorization": f"Client-ID {unsplash_key}"},
                    timeout=15,
                )
                resp.raise_for_status()
                for item in resp.json().get("results", []):
                    if len(fetched) >= limit:
                        break
                    uid = str(item.get("id", ""))
                    urls = item.get("urls", {})
                    dl_url = urls.get("regular") or urls.get("full")
                    if not uid or not dl_url:
                        continue
                    try:
                        dl = requests.get(dl_url, headers=headers_ua, timeout=20)
                        dl.raise_for_status()
                        saved = _save_and_ingest_raster(
                            conn=conn,
                            raw_bytes=dl.content,
                            dest_dir=dest_dir,
                            filename_stem=f"unsplash_{uid}",
                            source_type="unsplash",
                            asset_type=target_type,
                            base_tags=["unsplash", "stock", query, str(item.get("alt_description") or "")],
                            remote_meta={
                                "provider": "unsplash",
                                "id": uid,
                                "license": cfg.get("license", "Unsplash License"),
                                "photographer": (item.get("user") or {}).get("name"),
                                "source_url": dl_url,
                                "landing_url": (item.get("links") or {}).get("html"),
                            },
                        )
                        fetched.append(saved)
                    except Exception as exc:
                        errors.append(f"unsplash:{uid}: {exc}")
            except Exception as exc:
                errors.append(f"unsplash search: {exc}")

        conn.commit()
    finally:
        conn.close()

    return {"attempted": True, "providers_used": providers_used, "fetched": fetched, "errors": errors}


def query_assets_federated(
    db_path: Path,
    query: Optional[str] = None,
    asset_type: str = "any",
    ratio: Optional[str] = None,
    prefer_zone: Optional[str] = None,
    target_hex: Optional[str] = None,
    brightness: Optional[str] = None,
    category: Optional[str] = None,
    require_current_color: bool = False,
    top_k: int = 5,
    auto_ingest: bool = False,
    fetch_iconify: bool = False,
    fetch_lobe_icon: bool = False,
    fetch_openverse: bool = False,
    fetch_stock: bool = False,
    fetch_remote: bool = False,
    iconify_limit: int = 3,
    remote_limit: int = 2,
    iconify_dir: Path = DEFAULT_ICON_DIR,
    cache_dir: Optional[Path] = None,
    registry_path: Path = DEFAULT_REGISTRY,
) -> Dict[str, Any]:
    """Run Tier-1 local query, then optionally trigger Tier-2 remote fetchers when max_score < 0.65."""
    output = query_assets(
        db_path=db_path,
        query=query,
        asset_type=asset_type,
        ratio=ratio,
        prefer_zone=prefer_zone,
        target_hex=target_hex,
        brightness=brightness,
        category=category,
        require_current_color=require_current_color,
        top_k=top_k,
        auto_ingest=auto_ingest,
    )

    needs_remote = bool(query) and (output.get("max_score", 0.0) < 0.65 or output.get("returned", 0) == 0)
    if not needs_remote:
        return output

    want_lobe = fetch_lobe_icon or (fetch_remote and asset_type in ("icon", "svg", "any"))
    want_iconify = fetch_iconify or (fetch_remote and asset_type in ("icon", "svg"))
    want_openverse = fetch_openverse or (fetch_remote and asset_type in ("bg", "illustration", "any"))
    want_stock = fetch_stock or (fetch_remote and asset_type in ("bg", "illustration", "any"))

    fallbacks: Dict[str, Any] = {}
    any_fetched = False

    if want_lobe and asset_type in ("icon", "svg", "any"):
        meta = fetch_and_cache_lobe_icons(
            query=query or "",
            db_path=db_path,
            icon_dir=iconify_dir,
            registry_path=registry_path,
            prefer_color=not require_current_color,
            limit=remote_limit,
        )
        fallbacks["lobe_icon_fallback"] = meta
        if meta.get("fetched"):
            any_fetched = True

    if want_iconify and asset_type in ("icon", "svg"):
        meta = fetch_and_cache_iconify_icons(
            query=query or "",
            db_path=db_path,
            icon_dir=iconify_dir,
            registry_path=registry_path,
            limit=iconify_limit,
        )
        fallbacks["iconify_fallback"] = meta
        if meta.get("fetched"):
            any_fetched = True

    if want_openverse and asset_type in ("bg", "illustration", "any"):
        meta = fetch_and_cache_openverse_images(
            query=query or "",
            db_path=db_path,
            asset_type=asset_type,
            ratio=ratio,
            cache_dir=cache_dir,
            registry_path=registry_path,
            limit=remote_limit,
        )
        fallbacks["openverse_fallback"] = meta
        if meta.get("fetched"):
            any_fetched = True

    if want_stock and asset_type in ("bg", "illustration", "any"):
        meta = fetch_and_cache_stock_images(
            query=query or "",
            db_path=db_path,
            asset_type=asset_type,
            ratio=ratio,
            cache_dir=cache_dir,
            registry_path=registry_path,
            limit=remote_limit,
        )
        fallbacks["stock_fallback"] = meta
        if meta.get("fetched"):
            any_fetched = True

    if any_fetched:
        output = query_assets(
            db_path=db_path,
            query=query,
            asset_type=asset_type,
            ratio=ratio,
            prefer_zone=prefer_zone,
            target_hex=target_hex,
            brightness=brightness,
            category=category,
            require_current_color=require_current_color,
            top_k=top_k,
            auto_ingest=False,
        )

    output.update(fallbacks)
    return output


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Query the Asset-Driven Designer SQLite+FTS5 database with perceptual color & safe-zone ranking."
    )
    parser.add_argument("--query", "-q", type=str, default=None, help="Full-text search query (tags, category, filename)")
    parser.add_argument("--type", "-t", dest="asset_type", choices=["bg", "icon", "illustration", "svg", "video", "character_sheet", "scene_design", "any"], default="any", help="Filter by asset type")
    parser.add_argument("--ratio", "-r", type=str, default=None, help="Target aspect ratio (e.g. 16:9, 9:16, 3:4, 1:1, landscape, portrait)")
    parser.add_argument("--prefer-zone", "-z", type=str, default=None, help="Preferred calm text safe zone (e.g. left-column, top-half, center, bottom-bar)")
    parser.add_argument("--target-hex", "-c", type=str, default=None, help="Target brand color Hex for perceptual Delta-E ranking (e.g. #0F172A)")
    parser.add_argument("--brightness", "-b", choices=["dark", "light", "midtone"], default=None, help="Desired image brightness bucket")
    parser.add_argument("--category", type=str, default=None, help="Exact folder_category filter")
    parser.add_argument("--current-color", action="store_true", help="Require SVGs that support currentColor dynamic recoloring")
    parser.add_argument("--fetch-iconify", action="store_true", help="Auto-fetch & cache icons from Iconify Public API when local max_score < 0.65")
    parser.add_argument("--fetch-lobe-icon", action="store_true", help="Auto-fetch & cache AI/LLM brand SVGs from LobeHub Icons CDN when local max_score < 0.65")
    parser.add_argument("--fetch-openverse", action="store_true", help="Auto-fetch & cache CC0/PDM images from Openverse API when local max_score < 0.65")
    parser.add_argument("--fetch-stock", action="store_true", help="Auto-fetch & cache stock images from Pexels/Pixabay/Unsplash (using configured API keys)")
    parser.add_argument("--fetch-remote", action="store_true", help="Enable all applicable remote fetchers (Iconify, Lobe Icons, Openverse CC0, Stock APIs)")
    parser.add_argument("--iconify-limit", type=int, default=3, help="Max icons to download when --fetch-iconify triggers (default: 3)")
    parser.add_argument("--remote-limit", type=int, default=2, help="Max remote assets per provider for Lobe/Openverse/Stock (default: 2)")
    parser.add_argument("--iconify-dir", type=Path, default=DEFAULT_ICON_DIR, help="Override icon cache directory for Iconify / Lobe Icons")
    parser.add_argument("--cache-dir", type=Path, default=None, help="Override local cache directory for Openverse / Stock raster images")
    parser.add_argument("--top-k", "-k", type=int, default=5, help="Maximum number of results to return (default: 5)")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Override path to SQLite assets.db")
    parser.add_argument("--auto-ingest", action="store_true", help="Automatically initialize & ingest local library if DB does not exist")
    parser.add_argument("--compact", action="store_true", help="Print single-line compact JSON")
    args = parser.parse_args()

    try:
        output = query_assets_federated(
            db_path=args.db,
            query=args.query,
            asset_type=args.asset_type,
            ratio=args.ratio,
            prefer_zone=args.prefer_zone,
            target_hex=args.target_hex,
            brightness=args.brightness,
            category=args.category,
            require_current_color=args.current_color,
            top_k=args.top_k,
            auto_ingest=args.auto_ingest,
            fetch_iconify=args.fetch_iconify,
            fetch_lobe_icon=args.fetch_lobe_icon,
            fetch_openverse=args.fetch_openverse,
            fetch_stock=args.fetch_stock,
            fetch_remote=args.fetch_remote,
            iconify_limit=args.iconify_limit,
            remote_limit=args.remote_limit,
            iconify_dir=args.iconify_dir,
            cache_dir=args.cache_dir,
        )
    except ValueError as exc:
        print(json.dumps({"error": str(exc), "results": []}, ensure_ascii=False), file=sys.stderr)
        return 1

    if args.compact:
        print(json.dumps(output, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(output, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
