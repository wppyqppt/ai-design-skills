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

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DB = SKILL_ROOT / "references" / "assets.db"

LANDSCAPE_RATIOS = {"21:9", "16:9", "3:2", "4:3", "5:4"}
PORTRAIT_RATIOS = {"9:16", "2:3", "3:4", "4:5"}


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
def build_fts_query(raw_query: str) -> str:
    tokens = re.findall(r"[A-Za-z0-9\u4e00-\u9fff]+", raw_query.strip())
    if not tokens:
        return ""
    # Use OR between prefix tokens so multi-word queries gracefully rank partial matches
    parts = [f'"{tok}"*' for tok in tokens]
    return " OR ".join(parts)


def compute_lexical_fallback_score(query: str, row: sqlite3.Row) -> float:
    tokens = re.findall(r"[A-Za-z0-9\u4e00-\u9fff]+", query.lower())
    if not tokens:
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
    hits = sum(1 for tok in tokens if tok in haystack)
    return hits / float(len(tokens))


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
) -> Dict[str, Any]:
    if not db_path.exists():
        return {
            "error": f"Asset database not found at {db_path}. Run scripts/ingest_assets.py first.",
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

        if "text" in weights:
            fts_s = fts_scores.get(row_id, 0.0)
            lex_s = compute_lexical_fallback_score(query or "", row)
            text_s = max(fts_s, lex_s * 0.92)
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

        # If a text query was explicitly provided and there is zero lexical/FTS signal AND no color/zone match,
        # keep it low-ranked (or filter out completely empty matches when strong matches exist)
        scored.append(
            {
                "id": row_id,
                "score": final_score,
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
                "best_safe_zone": safe_zones.get("best_zone"),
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
        "total_candidates": len(candidates),
        "returned": len(top_results),
        "max_score": top_results[0]["score"] if top_results else 0.0,
        "results": top_results,
    }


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
    parser.add_argument("--top-k", "-k", type=int, default=5, help="Maximum number of results to return (default: 5)")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="Override path to SQLite assets.db")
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
