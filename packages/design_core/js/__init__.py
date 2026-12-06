"""Loader for shared JS engines bundled inside `design_core/js/`."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

JS_DIR = Path(__file__).resolve().parent


@lru_cache(maxsize=16)
def load_js(filename: str) -> str:
    path = JS_DIR / filename
    if not path.exists():
        raise FileNotFoundError(f"Bundled JS engine not found: {path}")
    return path.read_text(encoding="utf-8")
