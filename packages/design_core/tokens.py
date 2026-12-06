"""Shared Brand Token loading, listing, and runtime injection helpers."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .paths import BRANDS_DIR

MULTI_SIZE_PRESETS: Dict[str, Tuple[int, int]] = {
    "16:9": (1920, 1080),
    "9:16": (1080, 1920),
    "3:4": (1200, 1600),
    "4:3": (1600, 1200),
    "1:1": (1440, 1440),
}

APPLY_BRAND_TOKENS_JS = """(tokens) => {
    if (typeof window.applyBrandTokens === 'function') {
        window.applyBrandTokens(tokens);
    } else {
        const vars = (tokens && tokens.css_variables) ? tokens.css_variables : (tokens || {});
        Object.entries(vars).forEach(([k, v]) => {
            if (k.startsWith('--')) document.documentElement.style.setProperty(k, String(v));
        });
    }
}"""


def parse_size(size_str: str) -> Tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", size_str)
    if not m:
        raise ValueError(f"Invalid size '{size_str}'. Expected WxH (e.g. 1920x1080).")
    return int(m.group(1)), int(m.group(2))


def load_brand_tokens(brand_arg: Optional[str]) -> Optional[Dict[str, Any]]:
    if not brand_arg:
        return None
    candidate = Path(brand_arg).expanduser()
    if not candidate.exists():
        name = brand_arg if brand_arg.endswith(".json") else f"{brand_arg}.json"
        candidate = BRANDS_DIR / name
    if not candidate.exists():
        raise FileNotFoundError(f"Brand token file not found: {brand_arg}")
    return json.loads(candidate.read_text(encoding="utf-8"))


def list_brands() -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []
    if not BRANDS_DIR.exists():
        return items
    for path in sorted(BRANDS_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            css_vars = data.get("css_variables", {})
            items.append(
                {
                    "id": path.stem,
                    "name": data.get("name", path.stem),
                    "mode": data.get("mode", "dark"),
                    "variable_count": len(css_vars),
                    "accent_primary": css_vars.get("--accent-primary"),
                    "bg_canvas": css_vars.get("--bg-canvas"),
                    "path": str(path),
                }
            )
        except Exception:
            continue
    return items
