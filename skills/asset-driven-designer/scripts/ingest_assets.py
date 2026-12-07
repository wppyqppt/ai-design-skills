#!/usr/bin/env python3
"""
Asset-Driven Designer — Stage 1: Asset Ingestion & Visual Feature Extraction Engine.

Scans local directories incrementally (MD5 hash deduplication) and optionally ingests
configured GitHub repositories via the Git Trees API. Extracts perceptual color palettes
(K-Means top-3 dominant Hex), Rec.709 brightness scores (0-100), 3x3 grid high-frequency
edge variance safe zones, and SVG viewBox / currentColor metadata into SQLite + FTS5.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import io
import json
import math
import os
import re
import sqlite3
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple
from urllib.parse import quote

import numpy as np
import requests
import yaml
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REGISTRY = SKILL_ROOT / "references" / "source_registry.yaml"
DEFAULT_DB = SKILL_ROOT / "references" / "assets.db"

RASTER_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".tiff"}
VECTOR_EXTENSIONS = {".svg"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".ogg", ".m4a", ".flac"}
SUPPORTED_EXTENSIONS = RASTER_EXTENSIONS | VECTOR_EXTENSIONS | VIDEO_EXTENSIONS | AUDIO_EXTENSIONS

STANDARD_RATIOS: List[Tuple[str, float]] = [
    ("21:9", 21 / 9),
    ("16:9", 16 / 9),
    ("3:2", 3 / 2),
    ("4:3", 4 / 3),
    ("5:4", 5 / 4),
    ("1:1", 1.0),
    ("4:5", 4 / 5),
    ("3:4", 3 / 4),
    ("2:3", 2 / 3),
    ("9:16", 9 / 16),
]

# Contiguous candidate zones on a 3x3 grid: (row, col) coordinates
CANDIDATE_SAFE_ZONES: Dict[str, List[Tuple[int, int]]] = {
    "left-column": [(0, 0), (1, 0), (2, 0)],
    "right-column": [(0, 2), (1, 2), (2, 2)],
    "top-bar": [(0, 0), (0, 1), (0, 2)],
    "bottom-bar": [(2, 0), (2, 1), (2, 2)],
    "top-half": [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)],
    "bottom-half": [(1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2)],
    "center": [(1, 1)],
    "center-band": [(1, 0), (1, 1), (1, 2)],
    "top-left": [(0, 0), (0, 1), (1, 0)],
    "top-right": [(0, 1), (0, 2), (1, 2)],
    "bottom-left": [(1, 0), (2, 0), (2, 1)],
    "bottom-right": [(1, 2), (2, 1), (2, 2)],
}

NAMED_COLOR_HEX: Dict[str, str] = {
    "black": "#000000",
    "white": "#FFFFFF",
    "red": "#FF0000",
    "green": "#008000",
    "blue": "#0000FF",
    "yellow": "#FFFF00",
    "cyan": "#00FFFF",
    "magenta": "#FF00FF",
    "gray": "#808080",
    "grey": "#808080",
    "orange": "#FFA500",
    "purple": "#800080",
}


# ---------------------------------------------------------------------------
# Database Setup (SQLite + FTS5 with Sync Triggers)
# ---------------------------------------------------------------------------
def init_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")

    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_type TEXT NOT NULL,
            uri TEXT NOT NULL UNIQUE,
            file_hash TEXT NOT NULL,
            format TEXT NOT NULL,
            width INTEGER DEFAULT 0,
            height INTEGER DEFAULT 0,
            aspect_ratio_label TEXT DEFAULT 'unknown',
            dominant_hex_list TEXT DEFAULT '[]',
            brightness_score REAL DEFAULT 50.0,
            safe_zones_json TEXT DEFAULT '{}',
            tags TEXT DEFAULT '',
            folder_category TEXT DEFAULT 'general',
            asset_type TEXT DEFAULT 'bg',
            svg_viewbox TEXT DEFAULT NULL,
            supports_current_color INTEGER DEFAULT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE INDEX IF NOT EXISTS idx_assets_source_type ON assets(source_type);
        CREATE INDEX IF NOT EXISTS idx_assets_format ON assets(format);
        CREATE INDEX IF NOT EXISTS idx_assets_asset_type ON assets(asset_type);
        CREATE INDEX IF NOT EXISTS idx_assets_ratio ON assets(aspect_ratio_label);
        CREATE INDEX IF NOT EXISTS idx_assets_category ON assets(folder_category);

        CREATE VIRTUAL TABLE IF NOT EXISTS assets_fts USING fts5(
            uri,
            tags,
            folder_category,
            format,
            aspect_ratio_label,
            asset_type,
            content='assets',
            content_rowid='id',
            tokenize='unicode61'
        );

        CREATE TRIGGER IF NOT EXISTS assets_ai AFTER INSERT ON assets BEGIN
            INSERT INTO assets_fts(rowid, uri, tags, folder_category, format, aspect_ratio_label, asset_type)
            VALUES (new.id, new.uri, new.tags, new.folder_category, new.format, new.aspect_ratio_label, new.asset_type);
        END;

        CREATE TRIGGER IF NOT EXISTS assets_ad AFTER DELETE ON assets BEGIN
            INSERT INTO assets_fts(assets_fts, rowid, uri, tags, folder_category, format, aspect_ratio_label, asset_type)
            VALUES ('delete', old.id, old.uri, old.tags, old.folder_category, old.format, old.aspect_ratio_label, old.asset_type);
        END;

        CREATE TRIGGER IF NOT EXISTS assets_au AFTER UPDATE ON assets BEGIN
            INSERT INTO assets_fts(assets_fts, rowid, uri, tags, folder_category, format, aspect_ratio_label, asset_type)
            VALUES ('delete', old.id, old.uri, old.tags, old.folder_category, old.format, old.aspect_ratio_label, old.asset_type);
            INSERT INTO assets_fts(rowid, uri, tags, folder_category, format, aspect_ratio_label, asset_type)
            VALUES (new.id, new.uri, new.tags, new.folder_category, new.format, new.aspect_ratio_label, new.asset_type);
        END;
        """
    )
    conn.commit()
    return conn


# ---------------------------------------------------------------------------
# Utility Helpers
# ---------------------------------------------------------------------------
def md5_bytes(data: bytes) -> str:
    return hashlib.md5(data).hexdigest()


def md5_file(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def classify_aspect_ratio(width: int, height: int) -> str:
    if width <= 0 or height <= 0:
        return "unknown"
    ratio = width / float(height)
    best_label = "custom"
    best_diff = float("inf")
    for label, target in STANDARD_RATIOS:
        rel_diff = abs(ratio - target) / target
        if rel_diff < best_diff:
            best_diff = rel_diff
            best_label = label
    return best_label if best_diff <= 0.10 else f"{round(ratio, 2)}:1"


def rgb_to_hex(rgb: Sequence[float]) -> str:
    r, g, b = (int(np.clip(round(c), 0, 255)) for c in rgb[:3])
    return f"#{r:02X}{g:02X}{b:02X}"


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    cleaned = hex_color.strip().lstrip("#")
    if len(cleaned) == 3:
        cleaned = "".join(ch * 2 for ch in cleaned)
    if len(cleaned) != 6:
        raise ValueError(f"Invalid hex color: {hex_color}")
    return (int(cleaned[0:2], 16), int(cleaned[2:4], 16), int(cleaned[4:6], 16))


def rgb_to_color_name(rgb: Tuple[int, int, int]) -> str:
    r, g, b = rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0
    mx, mn = max(r, g, b), min(r, g, b)
    l = (mx + mn) / 2.0
    d = mx - mn
    if d < 0.08:
        if l < 0.18:
            return "black"
        if l > 0.85:
            return "white"
        return "gray"
    s = d / (1 - abs(2 * l - 1)) if d > 0 else 0
    if s < 0.15:
        return "neutral"
    if mx == r:
        h = (60 * (((g - b) / d) % 6)) % 360
    elif mx == g:
        h = (60 * (((b - r) / d) + 2)) % 360
    else:
        h = (60 * (((r - g) / d) + 4)) % 360

    if h < 18 or h >= 342:
        return "red"
    if h < 45:
        return "orange"
    if h < 70:
        return "yellow"
    if h < 160:
        return "green"
    if h < 200:
        return "cyan"
    if h < 255:
        return "blue"
    if h < 300:
        return "purple"
    return "pink"


BILINGUAL_TAG_SYNONYMS: Dict[str, List[str]] = {
    "tech": ["科技", "技术", "数字", "智能"],
    "neural": ["神经网络", "人工智能", "ai"],
    "dark": ["暗黑", "深色", "夜间"],
    "light": ["浅色", "明亮", "亮色"],
    "midtone": ["中性", "中间调"],
    "warm": ["暖色", "温暖"],
    "editorial": ["编辑", "画册", "杂志", "出版"],
    "minimal": ["极简", "简约"],
    "paper": ["纸张", "质感", "纸纹"],
    "poster": ["海报", "招贴"],
    "hero": ["主视觉", "头图", "封面"],
    "vibrant": ["活力", "高饱和", "撞色", "鲜艳"],
    "summer": ["夏日", "夏季"],
    "campaign": ["大促", "活动", "营销", "促销"],
    "story": ["竖屏", "快拍", "信息流"],
    "sparkle": ["星光", "闪耀", "智能"],
    "cloud": ["云端", "云计算", "节点"],
    "isometric": ["等距", "轴测"],
    "icon": ["图标"],
    "illustration": ["插画", "矢量"],
    "bg": ["背景", "底图"],
    "landscape": ["横屏", "横版"],
    "portrait": ["竖屏", "竖版"],
    "square": ["方形"],
    "blue": ["蓝色", "深蓝"],
    "red": ["红色", "珊瑚红"],
    "orange": ["橙色", "暖橙"],
    "purple": ["紫色", "靛紫"],
    "green": ["绿色"],
    "white": ["白色", "米白"],
    "black": ["黑色"],
    "overlay": ["叠加", "纹理", "材质"],
    "grain": ["颗粒", "胶片", "噪点"],
    "leak": ["漏光", "光斑"],
    "flare": ["炫光", "光晕"],
    "halftone": ["半调", "网点", "印刷"],
    "annotation": ["手绘", "标注"],
    "sticker": ["贴纸", "徽章"],
    "skyline": ["城市", "天际线", "线稿"],
    "moodboard": ["情绪板", "参考"],
    "audio": ["音频", "声音"],
    "bgm": ["配乐", "背景音乐", "音乐"],
    "sfx": ["音效", "转场音效"],
}


def tokenize_name(text: str) -> List[str]:
    # Split camelCase, underscores, hyphens, slashes, and punctuation;
    # emit CJK bigrams alongside full runs so FTS5 unicode61 supports Chinese substring matching.
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    raw_tokens = re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", spaced.lower())
    seen: set[str] = set()
    ordered: List[str] = []

    def push(t: str) -> None:
        if t and t not in seen:
            seen.add(t)
            ordered.append(t)

    for tok in raw_tokens:
        push(tok)
        if re.fullmatch(r"[\u4e00-\u9fff]{3,}", tok):
            for i in range(len(tok) - 1):
                push(tok[i : i + 2])
    return ordered


def infer_asset_type(
    ext: str,
    width: int,
    height: int,
    folder_category: str,
    rel_parts: Sequence[str],
    folder_type_map: Optional[Dict[str, str]] = None,
) -> str:
    ext_low = ext.lower()
    mapping = {k.lower(): v for k, v in (folder_type_map or {}).items()}
    for part in rel_parts:
        p = part.lower()
        if p in mapping:
            return mapping[p]
    cat_low = folder_category.lower()
    if cat_low in mapping:
        return mapping[cat_low]
    if any(k in cat_low for k in ("character", "char_sheet", "character_sheet", "turnaround")):
        return "character_sheet"
    if any(k in cat_low for k in ("scene_design", "scene_ref", "storyboard", "set_design")):
        return "scene_design"
    if ext_low in AUDIO_EXTENSIONS or any(k in cat_low for k in ("audio", "bgm", "sfx", "music")):
        return "audio"
    if any(k in cat_low for k in ("overlay", "film_grain", "light_leak", "halftone")):
        return "overlay"
    if any(k in cat_low for k in ("moodboard",)):
        return "moodboard"
    if ext_low in VIDEO_EXTENSIONS or any(k in cat_low for k in ("video", "video_ref", "clip", "footage")):
        return "video"
    if any(k in cat_low for k in ("icon", "logo", "glyph")):
        return "icon"
    if any(k in cat_low for k in ("illust", "vector", "mascot")):
        return "illustration"
    if any(k in cat_low for k in ("bg", "background", "hero", "photo", "texture", "wallpaper")):
        return "bg"
    if ext_low == ".svg":
        if width and height and max(width, height) <= 128:
            return "icon"
        return "svg"
    if width and height and max(width, height) <= 256 and abs(width - height) <= 32:
        return "icon"
    return "bg"


# ---------------------------------------------------------------------------
# Visual Feature Extraction (Pillow + NumPy)
# ---------------------------------------------------------------------------
def kmeans_dominant_colors(pixels_rgb: np.ndarray, k: int = 3, max_iter: int = 18) -> List[str]:
    """Deterministic NumPy K-Means++ clustering to extract top-k dominant Hex colors."""
    if pixels_rgb.size == 0:
        return ["#808080"]

    # Subsample up to 4096 pixels deterministically for fast, repeatable clustering
    n = pixels_rgb.shape[0]
    if n > 4096:
        idx = np.linspace(0, n - 1, 4096, dtype=np.int64)
        samples = pixels_rgb[idx].astype(np.float32)
    else:
        samples = pixels_rgb.astype(np.float32)

    unique_colors = np.unique(samples.astype(np.uint8), axis=0)
    effective_k = min(k, len(unique_colors))
    if effective_k <= 1:
        return [rgb_to_hex(unique_colors[0])]

    # Deterministic K-Means++ initialization
    rng = np.random.default_rng(42)
    centroids = np.empty((effective_k, 3), dtype=np.float32)
    centroids[0] = samples[int(rng.integers(0, len(samples)))]

    for c_idx in range(1, effective_k):
        dists = np.min(
            np.sum((samples[:, None, :] - centroids[None, :c_idx, :]) ** 2, axis=2),
            axis=1,
        )
        total_dist = float(np.sum(dists))
        if total_dist <= 1e-6:
            centroids[c_idx] = unique_colors[min(c_idx, len(unique_colors) - 1)]
        else:
            probs = dists / total_dist
            next_idx = int(rng.choice(len(samples), p=probs))
            centroids[c_idx] = samples[next_idx]

    labels = np.zeros(len(samples), dtype=np.int64)
    for _ in range(max_iter):
        dists = np.sum((samples[:, None, :] - centroids[None, :, :]) ** 2, axis=2)
        new_labels = np.argmin(dists, axis=1)
        if np.array_equal(new_labels, labels):
            break
        labels = new_labels
        for c_idx in range(effective_k):
            members = samples[labels == c_idx]
            if len(members) > 0:
                centroids[c_idx] = np.mean(members, axis=0)

    counts = np.bincount(labels, minlength=effective_k)
    order = np.argsort(-counts)
    hex_list: List[str] = []
    for idx in order:
        if counts[idx] > 0:
            hx = rgb_to_hex(centroids[idx])
            if hx not in hex_list:
                hex_list.append(hx)
    return hex_list or ["#808080"]


def compute_edge_energy_map(gray: np.ndarray) -> np.ndarray:
    """Compute high-frequency edge energy combining Sobel gradient magnitude + Laplacian."""
    padded = np.pad(gray, ((1, 1), (1, 1)), mode="edge")
    # Sobel X
    gx = (
        -1.0 * padded[:-2, :-2]
        + 1.0 * padded[:-2, 2:]
        - 2.0 * padded[1:-1, :-2]
        + 2.0 * padded[1:-1, 2:]
        - 1.0 * padded[2:, :-2]
        + 1.0 * padded[2:, 2:]
    ) / 8.0
    # Sobel Y
    gy = (
        -1.0 * padded[:-2, :-2]
        - 2.0 * padded[:-2, 1:-1]
        - 1.0 * padded[:-2, 2:]
        + 1.0 * padded[2:, :-2]
        + 2.0 * padded[2:, 1:-1]
        + 1.0 * padded[2:, 2:]
    ) / 8.0
    sobel_mag = np.sqrt(gx * gx + gy * gy)

    # 4-neighbor Laplacian for crisp high-frequency texture sensitivity
    lap = np.abs(
        -4.0 * padded[1:-1, 1:-1]
        + padded[:-2, 1:-1]
        + padded[2:, 1:-1]
        + padded[1:-1, :-2]
        + padded[1:-1, 2:]
    ) / 4.0

    return 0.6 * sobel_mag + 0.4 * lap


def analyze_safe_zones_3x3(rgb_image: Image.Image) -> Dict[str, Any]:
    """
    Divide image into 3x3 grid, compute per-cell high-frequency edge variance and brightness,
    and rank contiguous candidate safe zones (lowest variance = calmest text placement region).
    """
    grid_img = rgb_image.resize((180, 180), Image.Resampling.BILINEAR)
    arr = np.asarray(grid_img, dtype=np.float32)
    gray = 0.2126 * arr[:, :, 0] + 0.7152 * arr[:, :, 1] + 0.0722 * arr[:, :, 2]

    edge_map = compute_edge_energy_map(gray)

    cell_h, cell_w = 60, 60
    grid_variance: List[List[float]] = []
    grid_brightness: List[List[float]] = []

    for r in range(3):
        row_var: List[float] = []
        row_bri: List[float] = []
        for c in range(3):
            y0, y1 = r * cell_h, (r + 1) * cell_h
            x0, x1 = c * cell_w, (c + 1) * cell_w
            e_cell = edge_map[y0:y1, x0:x1]
            g_cell = gray[y0:y1, x0:x1]

            # Combined variance + mean energy of high-frequency edges + local luminance std
            edge_var = float(np.var(e_cell))
            edge_mean = float(np.mean(e_cell))
            luma_std = float(np.std(g_cell))
            complexity_score = round(edge_var + edge_mean * 1.5 + luma_std * 0.25, 3)

            row_var.append(complexity_score)
            row_bri.append(round(float(np.mean(g_cell)) / 255.0 * 100.0, 2))
        grid_variance.append(row_var)
        grid_brightness.append(row_bri)

    zone_entries: List[Dict[str, Any]] = []
    for zone_name, coords in CANDIDATE_SAFE_ZONES.items():
        vals = [grid_variance[r][c] for r, c in coords]
        bris = [grid_brightness[r][c] for r, c in coords]
        mean_var = float(np.mean(vals))
        max_var = float(np.max(vals))
        # Penalize a zone if any constituent cell is highly textured
        combined_score = round(0.7 * mean_var + 0.3 * max_var, 3)
        zone_brightness = round(float(np.mean(bris)), 2)

        rows = [r for r, _ in coords]
        cols = [c for _, c in coords]
        bbox_pct = {
            "x": round(min(cols) / 3.0, 3),
            "y": round(min(rows) / 3.0, 3),
            "w": round((max(cols) - min(cols) + 1) / 3.0, 3),
            "h": round((max(rows) - min(rows) + 1) / 3.0, 3),
        }

        if zone_brightness < 45.0:
            recommended_text = "light"
        elif zone_brightness > 62.0:
            recommended_text = "dark"
        else:
            recommended_text = "light-with-scrim"

        zone_entries.append(
            {
                "zone": zone_name,
                "edge_variance_score": combined_score,
                "zone_brightness": zone_brightness,
                "recommended_text_tone": recommended_text,
                "needs_scrim": combined_score > 18.0 or (42.0 <= zone_brightness <= 62.0),
                "bbox_pct": bbox_pct,
            }
        )

    zone_entries.sort(key=lambda z: z["edge_variance_score"])
    best = zone_entries[0]

    return {
        "best_zone": best["zone"],
        "recommended_zones": [z["zone"] for z in zone_entries[:4]],
        "ranked_zones": zone_entries[:6],
        "zone_scores": {z["zone"]: z["edge_variance_score"] for z in zone_entries},
        "zone_brightness": {z["zone"]: z["zone_brightness"] for z in zone_entries},
        "grid_3x3_edge_variance": grid_variance,
        "grid_3x3_brightness": grid_brightness,
    }


def analyze_raster_bytes(data: bytes) -> Dict[str, Any]:
    with Image.open(io.BytesIO(data)) as img:
        width, height = img.size
        rgba = img.convert("RGBA")

        # Downsample for fast K-Means color extraction
        thumb = rgba.copy()
        thumb.thumbnail((160, 160), Image.Resampling.LANCZOS)
        arr_rgba = np.asarray(thumb)
        alpha_mask = arr_rgba[:, :, 3] >= 32
        if np.any(alpha_mask):
            visible_rgb = arr_rgba[alpha_mask][:, :3]
        else:
            visible_rgb = arr_rgba[:, :, :3].reshape(-1, 3)

        dominant_hex = kmeans_dominant_colors(visible_rgb, k=3)

        # Rec. 709 perceptual brightness score (0-100)
        luma = (
            0.2126 * visible_rgb[:, 0].astype(np.float32)
            + 0.7152 * visible_rgb[:, 1].astype(np.float32)
            + 0.0722 * visible_rgb[:, 2].astype(np.float32)
        )
        brightness_score = round(float(np.mean(luma)) / 255.0 * 100.0, 2)

        # Composite onto white for transparent assets before safe-zone grid analysis
        if img.mode in ("RGBA", "LA", "P"):
            bg_canvas = Image.new("RGB", rgba.size, (255, 255, 255))
            bg_canvas.paste(rgba, mask=rgba.split()[3])
            rgb_for_grid = bg_canvas
        else:
            rgb_for_grid = rgba.convert("RGB")

        safe_zones = analyze_safe_zones_3x3(rgb_for_grid)

        return {
            "width": width,
            "height": height,
            "aspect_ratio_label": classify_aspect_ratio(width, height),
            "dominant_hex_list": dominant_hex,
            "brightness_score": brightness_score,
            "safe_zones_json": safe_zones,
            "svg_viewbox": None,
            "supports_current_color": None,
        }


def analyze_video_file(video_path: Path) -> Dict[str, Any]:
    """Extract video metadata + representative frame via ffprobe/ffmpeg for 3x3 safe-zone analysis."""
    duration = 0.0
    fps = 0.0
    try:
        probe = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                "-of", "json",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        info = json.loads(probe.stdout or "{}")
        duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
        streams = info.get("streams", [])
        if streams:
            rate = str(streams[0].get("r_frame_rate", "0/1"))
            if "/" in rate:
                num, den = rate.split("/", 1)
                fps = round(float(num) / max(float(den), 1.0), 2)
    except Exception:
        pass

    seek_sec = max(0.0, duration * 0.45) if duration > 0.2 else 0.0
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as tmp:
        frame_path = Path(tmp.name)
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-v", "error",
                "-ss", f"{seek_sec:.3f}",
                "-i", str(video_path),
                "-frames:v", "1",
                str(frame_path),
            ],
            capture_output=True,
            timeout=20,
            check=True,
        )
        features = analyze_raster_bytes(frame_path.read_bytes())
        features["safe_zones_json"]["video_meta"] = {
            "duration_sec": round(duration, 2),
            "fps": fps,
            "sampled_at_sec": round(seek_sec, 2),
        }
        return features
    finally:
        if frame_path.exists():
            frame_path.unlink(missing_ok=True)


def analyze_audio_file(audio_path: Path) -> Dict[str, Any]:
    """Extract audio duration, sample rate, channels, and codec metadata via ffprobe (or wave fallback)."""
    duration = 0.0
    sample_rate = 0
    channels = 0
    codec = audio_path.suffix.lstrip(".").lower()
    bit_rate = 0
    try:
        probe = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "a:0",
                "-show_entries", "stream=codec_name,sample_rate,channels,bit_rate:format=duration",
                "-of", "json",
                str(audio_path),
            ],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        info = json.loads(probe.stdout or "{}")
        duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
        streams = info.get("streams", [])
        if streams:
            s0 = streams[0]
            codec = str(s0.get("codec_name") or codec)
            sample_rate = int(s0.get("sample_rate") or 0)
            channels = int(s0.get("channels") or 0)
            bit_rate = int(s0.get("bit_rate") or 0)
    except Exception:
        if audio_path.suffix.lower() == ".wav":
            try:
                import wave
                with wave.open(str(audio_path), "rb") as wf:
                    sample_rate = wf.getframerate()
                    channels = wf.getnchannels()
                    duration = wf.getnframes() / float(max(sample_rate, 1))
            except Exception:
                pass

    return {
        "width": 0,
        "height": 0,
        "aspect_ratio_label": "audio",
        "dominant_hex_list": [],
        "brightness_score": 50.0,
        "safe_zones_json": {
            "best_zone": "none",
            "recommended_zones": [],
            "audio_meta": {
                "duration_sec": round(duration, 2),
                "sample_rate": sample_rate,
                "channels": channels,
                "codec": codec,
                "bit_rate": bit_rate,
            },
        },
        "svg_viewbox": None,
        "supports_current_color": None,
    }


# ---------------------------------------------------------------------------
# SVG Feature Extraction (viewBox, currentColor, Fill Palette)
# ---------------------------------------------------------------------------
def _parse_svg_length(val: Optional[str]) -> int:
    if not val:
        return 0
    m = re.match(r"^\s*([0-9]+(?:\.[0-9]+)?)", val)
    if not m:
        return 0
    return int(round(float(m.group(1))))


def _normalize_svg_color(raw: str) -> Optional[str]:
    v = raw.strip().lower()
    if not v or v in ("none", "transparent", "currentcolor", "inherit") or v.startswith("url("):
        return None
    if v in NAMED_COLOR_HEX:
        return NAMED_COLOR_HEX[v]
    if v.startswith("#"):
        cleaned = v[1:]
        if len(cleaned) == 3 and all(c in "0123456789abcdef" for c in cleaned):
            return "#" + "".join(c * 2 for c in cleaned).upper()
        if len(cleaned) in (6, 8) and all(c in "0123456789abcdef" for c in cleaned):
            return "#" + cleaned[:6].upper()
    rgb_match = re.match(r"rgb\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)", v)
    if rgb_match:
        return rgb_to_hex([int(rgb_match.group(1)), int(rgb_match.group(2)), int(rgb_match.group(3))])
    return None


def analyze_svg_bytes(data: bytes) -> Dict[str, Any]:
    text = data.decode("utf-8", errors="ignore")
    viewbox: Optional[str] = None
    width = 0
    height = 0
    explicit_current_color = bool(re.search(r"currentColor", text, flags=re.IGNORECASE))
    hardcoded_colors: List[str] = []

    try:
        root = ET.fromstring(text)
        # Strip namespace if present
        viewbox = root.attrib.get("viewBox") or root.attrib.get("viewbox")
        width = _parse_svg_length(root.attrib.get("width"))
        height = _parse_svg_length(root.attrib.get("height"))

        if viewbox:
            vb_nums = re.findall(r"-?[0-9]+(?:\.[0-9]+)?", viewbox)
            if len(vb_nums) == 4:
                vb_w = int(round(float(vb_nums[2])))
                vb_h = int(round(float(vb_nums[3])))
                if width <= 0:
                    width = vb_w
                if height <= 0:
                    height = vb_h

        for elem in root.iter():
            for attr in ("fill", "stroke", "stop-color", "color"):
                val = elem.attrib.get(attr)
                if val:
                    if val.strip().lower() == "currentcolor":
                        explicit_current_color = True
                    else:
                        norm = _normalize_svg_color(val)
                        if norm:
                            hardcoded_colors.append(norm)
            style = elem.attrib.get("style", "")
            if style:
                if "currentcolor" in style.lower():
                    explicit_current_color = True
                for prop_val in re.findall(r"(?:fill|stroke|stop-color)\s*:\s*([^;]+)", style, flags=re.I):
                    norm = _normalize_svg_color(prop_val)
                    if norm:
                        hardcoded_colors.append(norm)
    except ET.ParseError:
        vb_match = re.search(r'viewBox\s*=\s*["\']([^"\']+)["\']', text, flags=re.I)
        if vb_match:
            viewbox = vb_match.group(1).strip()
            vb_nums = re.findall(r"-?[0-9]+(?:\.[0-9]+)?", viewbox)
            if len(vb_nums) == 4:
                width = int(round(float(vb_nums[2])))
                height = int(round(float(vb_nums[3])))
        for hx in re.findall(r"#[0-9a-fA-F]{3,6}\b", text):
            norm = _normalize_svg_color(hx)
            if norm:
                hardcoded_colors.append(norm)

    # Deduplicate colors by frequency
    freq: Dict[str, int] = {}
    for c in hardcoded_colors:
        freq[c] = freq.get(c, 0) + 1
    dominant_hex = [c for c, _ in sorted(freq.items(), key=lambda kv: -kv[1])[:3]]

    # Supports currentColor if explicitly used OR no hardcoded fills/strokes override CSS inheritance
    supports_current_color = explicit_current_color or len(dominant_hex) == 0

    if dominant_hex:
        lumas = []
        for hx in dominant_hex:
            r, g, b = hex_to_rgb(hx)
            lumas.append((0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0 * 100.0)
        brightness_score = round(float(np.mean(lumas)), 2)
    else:
        brightness_score = 50.0

    safe_zones = {
        "best_zone": "center",
        "recommended_zones": ["center"],
        "zone_scores": {"center": 0.0},
        "svg_meta": {
            "viewBox": viewbox,
            "supports_current_color": supports_current_color,
            "explicit_current_color": explicit_current_color,
            "hardcoded_color_count": len(dominant_hex),
        },
    }

    return {
        "width": width,
        "height": height,
        "aspect_ratio_label": classify_aspect_ratio(width, height) if width and height else "1:1",
        "dominant_hex_list": dominant_hex,
        "brightness_score": brightness_score,
        "safe_zones_json": safe_zones,
        "svg_viewbox": viewbox,
        "supports_current_color": 1 if supports_current_color else 0,
    }


def build_tags(
    base_tags: Iterable[str],
    rel_path: str,
    folder_category: str,
    asset_type: str,
    fmt: str,
    aspect_ratio_label: str,
    brightness_score: float,
    dominant_hex_list: Sequence[str],
    supports_current_color: Optional[int],
) -> str:
    tags: List[str] = []
    seen: set[str] = set()

    def add(tok: str) -> None:
        t = tok.strip().lower()
        if t and t not in seen:
            seen.add(t)
            tags.append(t)

    for bt in base_tags:
        add(bt)
    add(folder_category)
    add(asset_type)
    add(fmt)
    add(aspect_ratio_label)

    for tok in tokenize_name(rel_path):
        add(tok)

    if brightness_score < 42.0:
        add("dark")
    elif brightness_score > 62.0:
        add("light")
    else:
        add("midtone")

    if aspect_ratio_label in ("16:9", "21:9", "3:2", "4:3", "5:4"):
        add("landscape")
    elif aspect_ratio_label in ("9:16", "3:4", "2:3", "4:5"):
        add("portrait")
    elif aspect_ratio_label == "1:1":
        add("square")

    for hx in dominant_hex_list[:2]:
        try:
            add(rgb_to_color_name(hex_to_rgb(hx)))
        except ValueError:
            pass

    if supports_current_color == 1:
        add("currentcolor")
        add("recolorable")

    # Append bilingual Chinese/English design synonyms for improved cross-language FTS5 recall
    for existing in list(tags):
        for syn in BILINGUAL_TAG_SYNONYMS.get(existing, []):
            add(syn)

    return " ".join(tags)


# ---------------------------------------------------------------------------
# Upsert Record
# ---------------------------------------------------------------------------
def upsert_asset(conn: sqlite3.Connection, record: Dict[str, Any]) -> None:
    now = datetime.now(timezone.utc).isoformat()
    conn.execute(
        """
        INSERT INTO assets (
            source_type, uri, file_hash, format, width, height, aspect_ratio_label,
            dominant_hex_list, brightness_score, safe_zones_json, tags, folder_category,
            asset_type, svg_viewbox, supports_current_color, updated_at
        ) VALUES (
            :source_type, :uri, :file_hash, :format, :width, :height, :aspect_ratio_label,
            :dominant_hex_list, :brightness_score, :safe_zones_json, :tags, :folder_category,
            :asset_type, :svg_viewbox, :supports_current_color, :updated_at
        )
        ON CONFLICT(uri) DO UPDATE SET
            source_type = excluded.source_type,
            file_hash = excluded.file_hash,
            format = excluded.format,
            width = excluded.width,
            height = excluded.height,
            aspect_ratio_label = excluded.aspect_ratio_label,
            dominant_hex_list = excluded.dominant_hex_list,
            brightness_score = excluded.brightness_score,
            safe_zones_json = excluded.safe_zones_json,
            tags = excluded.tags,
            folder_category = excluded.folder_category,
            asset_type = excluded.asset_type,
            svg_viewbox = excluded.svg_viewbox,
            supports_current_color = excluded.supports_current_color,
            updated_at = excluded.updated_at
        """,
        {
            **record,
            "dominant_hex_list": json.dumps(record["dominant_hex_list"], ensure_ascii=False),
            "safe_zones_json": json.dumps(record["safe_zones_json"], ensure_ascii=False),
            "updated_at": now,
        },
    )


# ---------------------------------------------------------------------------
# Ingestion: Local Directories
# ---------------------------------------------------------------------------
def resolve_local_path(raw_path: str) -> Path:
    p = Path(os.path.expanduser(raw_path))
    if not p.is_absolute():
        p = (SKILL_ROOT / p).resolve()
    return p


def ingest_local_directory(
    conn: sqlite3.Connection,
    root_dir: Path,
    default_category: str = "general",
    base_tags: Sequence[str] = (),
    folder_type_map: Optional[Dict[str, str]] = None,
    recursive: bool = True,
    source_type: str = "local",
    force: bool = False,
    stats: Optional[Dict[str, int]] = None,
) -> Dict[str, int]:
    if stats is None:
        stats = {"scanned": 0, "inserted_or_updated": 0, "skipped_unchanged": 0, "errors": 0}

    if not root_dir.exists() or not root_dir.is_dir():
        return stats

    existing_hashes: Dict[str, str] = {
        row["uri"]: row["file_hash"]
        for row in conn.execute("SELECT uri, file_hash FROM assets WHERE source_type IN ('local', 'generated')")
    }

    walker = root_dir.rglob("*") if recursive else root_dir.glob("*")
    for file_path in sorted(walker):
        if not file_path.is_file():
            continue
        ext = file_path.suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            continue
        if file_path.name.startswith("."):
            continue

        stats["scanned"] += 1
        abs_uri = str(file_path.resolve())

        try:
            file_hash = md5_file(file_path)
            if not force and existing_hashes.get(abs_uri) == file_hash:
                stats["skipped_unchanged"] += 1
                continue

            if ext in VECTOR_EXTENSIONS:
                features = analyze_svg_bytes(file_path.read_bytes())
            elif ext in VIDEO_EXTENSIONS:
                features = analyze_video_file(file_path)
            elif ext in AUDIO_EXTENSIONS:
                features = analyze_audio_file(file_path)
            else:
                features = analyze_raster_bytes(file_path.read_bytes())

            rel = file_path.relative_to(root_dir)
            rel_parts = rel.parts[:-1]
            folder_category = rel_parts[-1] if rel_parts else default_category
            fmt = ext.lstrip(".")
            asset_type = infer_asset_type(
                ext=ext,
                width=features["width"],
                height=features["height"],
                folder_category=folder_category,
                rel_parts=rel_parts,
                folder_type_map=folder_type_map,
            )

            tags = build_tags(
                base_tags=base_tags,
                rel_path=str(rel),
                folder_category=folder_category,
                asset_type=asset_type,
                fmt=fmt,
                aspect_ratio_label=features["aspect_ratio_label"],
                brightness_score=features["brightness_score"],
                dominant_hex_list=features["dominant_hex_list"],
                supports_current_color=features["supports_current_color"],
            )

            upsert_asset(
                conn,
                {
                    "source_type": source_type,
                    "uri": abs_uri,
                    "file_hash": file_hash,
                    "format": fmt,
                    "width": features["width"],
                    "height": features["height"],
                    "aspect_ratio_label": features["aspect_ratio_label"],
                    "dominant_hex_list": features["dominant_hex_list"],
                    "brightness_score": features["brightness_score"],
                    "safe_zones_json": features["safe_zones_json"],
                    "tags": tags,
                    "folder_category": folder_category,
                    "asset_type": asset_type,
                    "svg_viewbox": features["svg_viewbox"],
                    "supports_current_color": features["supports_current_color"],
                },
            )
            stats["inserted_or_updated"] += 1
        except Exception as exc:
            stats["errors"] += 1
            print(f"[WARN] Failed to ingest {abs_uri}: {exc}", file=sys.stderr)

    conn.commit()
    return stats


# ---------------------------------------------------------------------------
# Ingestion: GitHub Repositories (Git Trees API + Raw Fetch)
# ---------------------------------------------------------------------------
def _match_directory_mapping(
    item_path: str,
    mappings: Sequence[Dict[str, Any]],
) -> Optional[Dict[str, Any]]:
    """Match a GitHub blob path against directory_mappings with prefix/ext/path_contains/exclude_contains."""
    ext = Path(item_path).suffix.lower()
    norm_path = "/" + item_path.lstrip("/")
    norm_path_low = norm_path.lower()

    for m in mappings:
        prefix = str(m.get("path_prefix", "")).strip("/")
        allowed_exts = {str(e).lower() for e in m.get("extensions", list(SUPPORTED_EXTENSIONS))}
        if prefix and not (item_path.startswith(prefix + "/") or item_path == prefix):
            continue
        if ext not in allowed_exts:
            continue

        path_contains = m.get("path_contains") or []
        if isinstance(path_contains, str):
            path_contains = [path_contains]
        if path_contains:
            if not any(str(sub).lower() in norm_path_low for sub in path_contains):
                continue

        exclude_contains = m.get("exclude_contains") or []
        if isinstance(exclude_contains, str):
            exclude_contains = [exclude_contains]
        if exclude_contains:
            if any(str(sub).lower() in norm_path_low for sub in exclude_contains):
                continue

        return m
    return None


def _format_rate_limit_hint(resp: Optional[requests.Response], token_env: str) -> str:
    hint = f"GitHub API rate limit hit (HTTP {resp.status_code if resp is not None else '403/429'}). "
    if resp is not None:
        remaining = resp.headers.get("X-RateLimit-Remaining")
        reset_ts = resp.headers.get("X-RateLimit-Reset")
        if remaining is not None:
            hint += f"Remaining={remaining}. "
        if reset_ts and reset_ts.isdigit():
            reset_iso = datetime.fromtimestamp(int(reset_ts), tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            hint += f"Resets at {reset_iso}. "
    hint += f"Set `{token_env}` (e.g. `export {token_env}=ghp_...`) to raise the hourly quota from 60 to 5,000 requests."
    return hint


def _fetch_jsdelivr_tree_fallback(repo: str, branch: str) -> Optional[List[Dict[str, Any]]]:
    """Fallback to jsDelivr's public flat file index when GitHub API anonymous quota is exhausted."""
    url = f"https://data.jsdelivr.com/v1/packages/gh/{repo}@{branch}?structure=flat"
    try:
        resp = requests.get(url, headers={"User-Agent": "asset-driven-designer/2.1"}, timeout=25)
        if resp.status_code != 200:
            return None
        payload = resp.json()
        files = payload.get("files", [])
        if not isinstance(files, list) or not files:
            return None
        return [
            {
                "type": "blob",
                "path": str(f.get("name", "")).lstrip("/"),
                "sha": str(f.get("hash", "")),
            }
            for f in files
            if isinstance(f, dict) and f.get("name")
        ]
    except Exception:
        return None


def ingest_github_repo(
    conn: sqlite3.Connection,
    repo_cfg: Dict[str, Any],
    force: bool = False,
    stats: Optional[Dict[str, int]] = None,
) -> Dict[str, int]:
    if stats is None:
        stats = {"scanned": 0, "inserted_or_updated": 0, "skipped_unchanged": 0, "errors": 0}

    repo = repo_cfg["repo"]
    branch = repo_cfg.get("branch", "main")
    max_files = int(repo_cfg.get("max_files", 100))
    fetch_content = bool(repo_cfg.get("fetch_content", True))
    token_env = repo_cfg.get("token_env", "GITHUB_TOKEN")
    token = os.environ.get(token_env)

    headers = {"Accept": "application/vnd.github+json", "User-Agent": "asset-driven-designer/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    tree_url = f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1"
    tree: Optional[List[Dict[str, Any]]] = None
    try:
        resp = requests.get(tree_url, headers=headers, timeout=25)
        if resp.status_code in (403, 429) or (
            resp.status_code >= 400 and resp.headers.get("X-RateLimit-Remaining") == "0"
        ):
            print(
                f"[WARN] {repo}@{branch}: {_format_rate_limit_hint(resp, token_env)}",
                file=sys.stderr,
            )
            tree = _fetch_jsdelivr_tree_fallback(repo, branch)
            if tree is None:
                stats["errors"] += 1
                return stats
            print(
                f"[INFO] {repo}@{branch}: fell back to jsDelivr public tree index ({len(tree)} blobs).",
                file=sys.stderr,
            )
        else:
            resp.raise_for_status()
            tree = resp.json().get("tree", [])
    except requests.HTTPError as exc:
        err_resp = getattr(exc, "response", None)
        if err_resp is not None and err_resp.status_code in (403, 429):
            print(
                f"[WARN] {repo}@{branch}: {_format_rate_limit_hint(err_resp, token_env)}",
                file=sys.stderr,
            )
            tree = _fetch_jsdelivr_tree_fallback(repo, branch)
        else:
            print(f"[WARN] GitHub tree fetch failed for {repo}@{branch}: {exc}", file=sys.stderr)
        if tree is None:
            stats["errors"] += 1
            return stats
    except Exception as exc:
        print(f"[WARN] GitHub tree fetch failed for {repo}@{branch}: {exc}", file=sys.stderr)
        stats["errors"] += 1
        return stats

    existing_hashes: Dict[str, str] = {
        row["uri"]: row["file_hash"]
        for row in conn.execute("SELECT uri, file_hash FROM assets WHERE source_type = 'github'")
    }

    mappings = repo_cfg.get("directory_mappings", [])
    priority_patterns = [p.lower() for p in repo_cfg.get("priority_names", [])]

    # Collect matching blobs first so curated/priority icons are indexed ahead of alphabetical truncation
    matched_items: List[Tuple[int, Dict[str, Any], Dict[str, Any]]] = []
    for item in tree:
        if item.get("type") != "blob":
            continue
        item_path: str = item.get("path", "")
        matched_map = _match_directory_mapping(item_path, mappings)
        if matched_map is None:
            continue
        stem_low = Path(item_path).stem.lower()
        path_low = item_path.lower()
        prio = 1
        for pat in priority_patterns:
            if len(pat) <= 2:
                matched_prio = (
                    stem_low == pat
                    or stem_low.startswith(pat + "-")
                    or stem_low.endswith("-" + pat)
                    or stem_low.startswith(pat + "_")
                    or stem_low.endswith("_" + pat)
                )
            else:
                matched_prio = (
                    stem_low == pat
                    or stem_low.startswith(pat + "-")
                    or pat in stem_low
                    or f"/{pat}/" in f"/{path_low}"
                )
            if matched_prio:
                prio = 0
                break
        matched_items.append((prio, item, matched_map))

    matched_items.sort(key=lambda tup: (tup[0], tup[1].get("path", "")))
    selected_items = matched_items[:max_files]

    # Prepare work queue (skip unchanged blobs before issuing network requests)
    pending_jobs: List[Dict[str, Any]] = []
    for _, item, matched_map in selected_items:
        stats["scanned"] += 1
        item_path = item.get("path", "")
        raw_uri = f"https://raw.githubusercontent.com/{repo}/{branch}/{quote(item_path, safe='/')}"
        blob_sha = item.get("sha", "")
        if not force and existing_hashes.get(raw_uri) == blob_sha and blob_sha:
            stats["skipped_unchanged"] += 1
            continue
        pending_jobs.append({
            "item_path": item_path,
            "raw_uri": raw_uri,
            "blob_sha": blob_sha,
            "matched_map": matched_map,
        })

    def _fetch_job(job: Dict[str, Any]) -> Tuple[Dict[str, Any], Optional[bytes], Optional[str]]:
        if not fetch_content:
            return job, None, None
        last_err: Optional[str] = None
        for _ in range(2):
            try:
                raw_resp = requests.get(job["raw_uri"], headers={"User-Agent": "asset-driven-designer/1.0"}, timeout=15)
                raw_resp.raise_for_status()
                return job, raw_resp.content, None
            except Exception as exc:
                last_err = str(exc)
        return job, None, last_err

    fetched_results: List[Tuple[Dict[str, Any], Optional[bytes], Optional[str]]] = []
    if pending_jobs and fetch_content:
        with ThreadPoolExecutor(max_workers=min(8, len(pending_jobs))) as pool:
            futures = [pool.submit(_fetch_job, job) for job in pending_jobs]
            for fut in as_completed(futures):
                fetched_results.append(fut.result())
    else:
        fetched_results = [(job, None, None) for job in pending_jobs]

    for job, content, fetch_err in fetched_results:
        item_path = job["item_path"]
        raw_uri = job["raw_uri"]
        blob_sha = job["blob_sha"]
        matched_map = job["matched_map"]
        ext = Path(item_path).suffix.lower()
        fmt = ext.lstrip(".")
        folder_category = matched_map.get("folder_category", Path(item_path).parent.name or "github")
        asset_type = matched_map.get("asset_type", "svg" if ext == ".svg" else "bg")
        base_tags = list(matched_map.get("tags", [])) + [repo.replace("/", " "), "github"]

        features: Dict[str, Any] = {
            "width": 24 if ext == ".svg" else 0,
            "height": 24 if ext == ".svg" else 0,
            "aspect_ratio_label": "1:1" if ext == ".svg" else "unknown",
            "dominant_hex_list": [],
            "brightness_score": 50.0,
            "safe_zones_json": {"best_zone": "center", "recommended_zones": ["center"]},
            "svg_viewbox": None,
            "supports_current_color": 1 if ext == ".svg" else None,
        }
        file_hash = blob_sha or md5_bytes(raw_uri.encode("utf-8"))

        if fetch_err:
            print(f"[WARN] Raw fetch failed for {raw_uri}, indexing metadata only: {fetch_err}", file=sys.stderr)
        elif content is not None:
            if not blob_sha:
                file_hash = md5_bytes(content)
            if ext in VECTOR_EXTENSIONS:
                features = analyze_svg_bytes(content)
            elif ext in RASTER_EXTENSIONS:
                features = analyze_raster_bytes(content)

        tags = build_tags(
            base_tags=base_tags,
            rel_path=item_path,
            folder_category=folder_category,
            asset_type=asset_type,
            fmt=fmt,
            aspect_ratio_label=features["aspect_ratio_label"],
            brightness_score=features["brightness_score"],
            dominant_hex_list=features["dominant_hex_list"],
            supports_current_color=features["supports_current_color"],
        )

        upsert_asset(
            conn,
            {
                "source_type": "github",
                "uri": raw_uri,
                "file_hash": file_hash,
                "format": fmt,
                "width": features["width"],
                "height": features["height"],
                "aspect_ratio_label": features["aspect_ratio_label"],
                "dominant_hex_list": features["dominant_hex_list"],
                "brightness_score": features["brightness_score"],
                "safe_zones_json": features["safe_zones_json"],
                "tags": tags,
                "folder_category": folder_category,
                "asset_type": asset_type,
                "svg_viewbox": features["svg_viewbox"],
                "supports_current_color": features["supports_current_color"],
            },
        )
        stats["inserted_or_updated"] += 1

    conn.commit()
    return stats


def prune_missing_local_files(conn: sqlite3.Connection) -> int:
    rows = conn.execute("SELECT id, uri FROM assets WHERE source_type IN ('local', 'generated')").fetchall()
    removed = 0
    for row in rows:
        if not Path(row["uri"]).exists():
            conn.execute("DELETE FROM assets WHERE id = ?", (row["id"],))
            removed += 1
    conn.commit()
    return removed


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Ingest local and GitHub visual assets into SQLite + FTS5 with visual feature extraction."
    )
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY, help="Path to source_registry.yaml")
    parser.add_argument("--db", type=Path, default=None, help="Override path to SQLite database")
    parser.add_argument("--local-dir", type=Path, default=None, help="Ad-hoc local directory to ingest")
    parser.add_argument("--source-type", default="local", choices=["local", "generated"], help="Source type label assigned to newly ingested local assets")
    parser.add_argument("--include-github", action="store_true", help="Also sync enabled GitHub repos from registry")
    parser.add_argument("--github-only", action="store_true", help="Only sync enabled GitHub repos")
    parser.add_argument(
        "--repo",
        action="append",
        default=[],
        help="Target specific GitHub repo name(s) (or owner/repo) from source_registry.yaml; repeatable; overrides enabled=false",
    )
    parser.add_argument("--force", action="store_true", help="Re-analyze files even if MD5 hash is unchanged")
    parser.add_argument("--prune-missing", action="store_true", help="Remove DB entries whose local files no longer exist")
    parser.add_argument("--compact", "--json", dest="compact", action="store_true", help="Output single-line compact JSON")
    args = parser.parse_args()

    registry: Dict[str, Any] = {}
    if args.registry.exists():
        with args.registry.open("r", encoding="utf-8") as f:
            registry = yaml.safe_load(f) or {}

    db_rel = registry.get("database", {}).get("path", "references/assets.db")
    db_path = args.db or (SKILL_ROOT / db_rel)
    conn = init_db(db_path)

    summary: Dict[str, Any] = {
        "database": str(db_path.resolve()),
        "local": {"scanned": 0, "inserted_or_updated": 0, "skipped_unchanged": 0, "errors": 0},
        "github": {"scanned": 0, "inserted_or_updated": 0, "skipped_unchanged": 0, "errors": 0},
        "pruned_missing": 0,
    }

    if not args.github_only:
        if args.local_dir is not None:
            target = args.local_dir.expanduser().resolve()
            ingest_local_directory(
                conn=conn,
                root_dir=target,
                default_category=target.name,
                base_tags=[args.source_type],
                source_type=args.source_type,
                force=args.force,
                stats=summary["local"],
            )
        else:
            for root_cfg in registry.get("local_roots", []):
                if not root_cfg.get("enabled", True):
                    continue
                target = resolve_local_path(root_cfg["path"])
                ingest_local_directory(
                    conn=conn,
                    root_dir=target,
                    default_category=root_cfg.get("default_category", "general"),
                    base_tags=root_cfg.get("tags", []),
                    folder_type_map=root_cfg.get("folder_type_map"),
                    recursive=bool(root_cfg.get("recursive", True)),
                    source_type=args.source_type,
                    force=args.force,
                    stats=summary["local"],
                )

    requested_repos = [r.strip().lower() for r in (args.repo or []) if r and r.strip()]
    if args.include_github or args.github_only or requested_repos:
        github_repos = registry.get("github_repos", [])
        if requested_repos:
            matched_cfgs: List[Dict[str, Any]] = []
            matched_keys: set[str] = set()
            for repo_cfg in github_repos:
                cfg_name = str(repo_cfg.get("name", "")).lower()
                cfg_slug = str(repo_cfg.get("repo", "")).lower()
                if cfg_name in requested_repos or cfg_slug in requested_repos:
                    matched_cfgs.append(repo_cfg)
                    if cfg_name in requested_repos:
                        matched_keys.add(cfg_name)
                    if cfg_slug in requested_repos:
                        matched_keys.add(cfg_slug)
            missing = [r for r in requested_repos if r not in matched_keys]
            if missing:
                available = [str(rc.get("name", "")) for rc in github_repos]
                print(
                    f"[WARN] Unknown --repo target(s): {', '.join(missing)}. Available: {', '.join(available)}",
                    file=sys.stderr,
                )
            repos_to_sync = matched_cfgs
        else:
            repos_to_sync = [rc for rc in github_repos if rc.get("enabled", False)]

        for repo_cfg in repos_to_sync:
            try:
                ingest_github_repo(conn=conn, repo_cfg=repo_cfg, force=args.force, stats=summary["github"])
            except Exception as exc:
                summary["github"]["errors"] += 1
                print(
                    f"[WARN] Unhandled error syncing GitHub repo {repo_cfg.get('name') or repo_cfg.get('repo')}: {exc}",
                    file=sys.stderr,
                )

    if args.prune_missing:
        summary["pruned_missing"] = prune_missing_local_files(conn)

    total_rows = conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0]
    summary["total_assets_in_db"] = total_rows
    conn.close()

    if args.compact:
        print(json.dumps(summary, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
