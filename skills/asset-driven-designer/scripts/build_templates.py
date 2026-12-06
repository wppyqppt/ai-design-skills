#!/usr/bin/env python3
"""
Asset-Driven Designer — Component Source Template Compiler (P05).

Compiles modular templates from `templates_src/pages/*.src.html` by resolving:
  - `<!-- @include _base/tokens_fallback.css -->`
  - `<!-- @component kpi_card value="99.9%" label="Uptime" -->`
into zero-dependency single-file HTML templates in `templates/*.html`,
and automatically runs `sync_templates.py` so `templates_registry.json`, `manifest.json`,
and `docs/templates/` remain 100% synchronized.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
SRC_ROOT = SKILL_ROOT / "templates_src"
PAGES_DIR = SRC_ROOT / "pages"
COMPONENTS_DIR = SRC_ROOT / "components"
UNDERSCORE_COMPONENTS_DIR = SRC_ROOT / "_components"
OUT_TEMPLATES_DIR = SKILL_ROOT / "templates"

INCLUDE_RE = re.compile(r"<!--\s*@include\s+([^\s]+)\s*-->")
COMPONENT_RE = re.compile(r"<!--\s*@component\s+([a-zA-Z0-9_-]+)([^>]*?)-->", re.DOTALL)
ATTR_RE = re.compile(r'([a-zA-Z0-9_-]+)\s*=\s*(?:"([^"]*)"|\'([^\']*)\')')
PLACEHOLDER_RE = re.compile(r"\{\{\s*([a-zA-Z0-9_-]+)(?:\|([^}]*))?\s*\}\}")


def _resolve_component_path(name: str, src_root: Path) -> Path:
    fname = name if name.endswith(".html") else f"{name}.html"
    for base in (src_root / "_components", src_root / "components"):
        cand = base / fname
        if cand.exists():
            return cand
    raise FileNotFoundError(f"Component not found: {name!r} under {src_root}/_components")


def _render_component(name: str, props: Dict[str, str], src_root: Path) -> str:
    raw = _resolve_component_path(name, src_root).read_text(encoding="utf-8")

    def _sub(m: re.Match[str]) -> str:
        key = m.group(1)
        default_val = m.group(2) if m.group(2) is not None else ""
        val = props.get(key, default_val)
        return val.replace("\\n", "\n")

    return PLACEHOLDER_RE.sub(_sub, raw).strip()


def compile_source_html(src_path: Path, src_root: Path = SRC_ROOT) -> str:
    text = src_path.read_text(encoding="utf-8")

    # 1. Resolve @include directives (supports up to 3 levels of nesting)
    for _ in range(3):
        if not INCLUDE_RE.search(text):
            break

        def _inc(m: re.Match[str]) -> str:
            rel = m.group(1).strip()
            inc_path = (src_root / rel).resolve()
            if not inc_path.exists():
                raise FileNotFoundError(f"Include file not found: {rel} (referenced by {src_path.name})")
            return inc_path.read_text(encoding="utf-8").strip()

        text = INCLUDE_RE.sub(_inc, text)

    # 2. Resolve @component directives
    def _comp(m: re.Match[str]) -> str:
        comp_name = m.group(1).strip()
        attr_str = m.group(2) or ""
        props: Dict[str, str] = {}
        for am in ATTR_RE.finditer(attr_str):
            k = am.group(1)
            v = am.group(2) if am.group(2) is not None else (am.group(3) or "")
            props[k] = v
        return _render_component(comp_name, props, src_root)

    text = COMPONENT_RE.sub(_comp, text)
    return text


def build_all_templates(
    src_root: Path = SRC_ROOT,
    out_dir: Path = OUT_TEMPLATES_DIR,
    sync: bool = True,
    render_thumbs: bool = False,
) -> Dict[str, Any]:
    pages_dir = src_root / "pages"
    out_dir.mkdir(parents=True, exist_ok=True)
    compiled: List[Dict[str, str]] = []

    if pages_dir.exists():
        for src_file in sorted(pages_dir.glob("*.src.html")):
            out_name = src_file.name.replace(".src.html", ".html")
            out_path = out_dir / out_name
            html = compile_source_html(src_file, src_root=src_root)
            out_path.write_text(html, encoding="utf-8")
            compiled.append({"source": str(src_file), "output": str(out_path)})

    sync_res = None
    if sync:
        if str(SCRIPT_DIR) not in sys.path:
            sys.path.insert(0, str(SCRIPT_DIR))
        import sync_templates  # noqa: E402

        sync_res = sync_templates.sync_templates(
            templates_dir=out_dir,
            render_thumbs=render_thumbs,
            only_thumb_ids=[Path(c["output"]).stem for c in compiled] if render_thumbs else None,
        )

    return {
        "status": "PASS",
        "compiled_count": len(compiled),
        "compiled": compiled,
        "sync": sync_res,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile templates_src/pages/*.src.html into standalone zero-dependency HTML templates."
    )
    parser.add_argument("--src-root", type=Path, default=SRC_ROOT, help="Path to templates_src/")
    parser.add_argument("--out-dir", type=Path, default=OUT_TEMPLATES_DIR, help="Output templates/ directory")
    parser.add_argument("--no-sync", action="store_true", help="Skip automatic sync_templates.py step")
    parser.add_argument("--render-thumbs", action="store_true", help="Render thumbnails for newly compiled templates")
    parser.add_argument("--compact", action="store_true", help="Compact single-line JSON output")
    args = parser.parse_args()

    res = build_all_templates(
        src_root=args.src_root,
        out_dir=args.out_dir,
        sync=not args.no_sync,
        render_thumbs=args.render_thumbs,
    )
    if args.compact:
        print(json.dumps(res, ensure_ascii=False, separators=(",", ":")))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
