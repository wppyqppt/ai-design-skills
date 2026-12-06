#!/usr/bin/env python3
"""
Asset-Driven Designer — Stage 1: Multi-Dimensional Asset Retrieval CLI.

Combines SQLite FTS5 full-text matching with CIE Lab perceptual color distance,
3x3 safe-zone suitability, aspect ratio compatibility, and brightness targeting.
Outputs compact JSON tailored for AI Agent consumption.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests
import yaml

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = SKILL_ROOT / "references" / "assets.db"
DEFAULT_REGISTRY = SKILL_ROOT / "references" / "source_registry.yaml"
DEFAULT_ICON_DIR = SKILL_ROOT / "assets" / "library" / "icon"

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
    parser.add_argument("--iconify-limit", type=int, default=3, help="Max icons to download when --fetch-iconify triggers (default: 3)")
    parser.add_argument("--iconify-dir", type=Path, default=DEFAULT_ICON_DIR, help="Override icon cache directory for --fetch-iconify")
    parser.add_argument("--top-k", "-k", type=int, default=5, help="Maximum number of results to return (default: 5)")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Override path to SQLite assets.db")
    parser.add_argument("--auto-ingest", action="store_true", help="Automatically initialize & ingest local library if DB does not exist")
    parser.add_argument("--compact", action="store_true", help="Print single-line compact JSON")
    args = parser.parse_args()

    try:
        output = query_assets(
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
        )
        if (
            args.fetch_iconify
            and args.query
            and (args.asset_type in ("icon", "svg"))
            and (output.get("max_score", 0.0) < 0.65 or output.get("returned", 0) == 0)
        ):
            ic_meta = fetch_and_cache_iconify_icons(
                query=args.query,
                db_path=args.db,
                icon_dir=args.iconify_dir,
                limit=args.iconify_limit,
            )
            if ic_meta.get("fetched"):
                output = query_assets(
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
                    auto_ingest=False,
                )
            output["iconify_fallback"] = ic_meta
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
