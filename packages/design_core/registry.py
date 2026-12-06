"""
Declarative Template Registry & Single-Source-of-Truth (`docs/`) Sync Engine.

Eliminates manual copying and drift across `skills/asset-driven-designer/`,
`packages/design_core/js/`, `docs/`, CI tests, and MCP Resources.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional

from .js import JS_DIR
from .paths import BRANDS_DIR, REPO_ROOT, TEMPLATES_DIR


def load_template_manifest() -> Dict[str, Any]:
    manifest_path = TEMPLATES_DIR / "manifest.json"
    if manifest_path.exists():
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        for item in data.get("templates", []):
            item["path"] = str((TEMPLATES_DIR / item["file"]).resolve())
        return data

    # Fallback: auto-discover HTML templates on disk
    discovered: List[Dict[str, Any]] = []
    for p in sorted(TEMPLATES_DIR.glob("*.html")):
        is_motion = "motion" in p.stem
        discovered.append(
            {
                "id": p.stem,
                "file": p.name,
                "title": p.stem.replace("_", " ").title(),
                "subtitle": "",
                "tag": "MP4" if is_motion else "STATIC",
                "category": "motion" if is_motion else "static",
                "width": 1920,
                "height": 1080,
                "ratio": "16:9",
                "slides": None,
                "supports_motion": is_motion,
                "supports_pptx": not is_motion,
                "audit_views": [] if is_motion else [{"size": "1920x1080", "query": None}],
                "path": str(p.resolve()),
            }
        )
    return {"schema_version": "2.0", "templates": discovered}


def list_templates(category: Optional[str] = None) -> List[Dict[str, Any]]:
    templates = load_template_manifest().get("templates", [])
    if category:
        cat = category.lower().strip()
        templates = [t for t in templates if str(t.get("category", "")).lower() == cat]
    return templates


def get_template(identifier: str) -> Dict[str, Any]:
    key = identifier.strip()
    for t in load_template_manifest().get("templates", []):
        if t["id"] == key or t["file"] == key:
            return t
    raise KeyError(f"Template not found in manifest: {identifier!r}")


def sync_docs_bundle(docs_dir: Optional[Path] = None) -> Dict[str, Any]:
    """Synchronize templates, manifest.json, brands, and shared audit.js into `docs/` (SSOT)."""
    target = Path(docs_dir).expanduser().resolve() if docs_dir else (REPO_ROOT / "docs")
    dst_templates = target / "templates"
    dst_brands = target / "brands"
    dst_js = target / "js"
    dst_templates.mkdir(parents=True, exist_ok=True)
    dst_brands.mkdir(parents=True, exist_ok=True)
    dst_js.mkdir(parents=True, exist_ok=True)

    synced_templates: List[str] = []
    for src in sorted(TEMPLATES_DIR.glob("*.html")):
        shutil.copy2(src, dst_templates / src.name)
        synced_templates.append(src.name)

    # Rebuild templates_registry.json + manifest.json and sync into docs/
    import sys
    from .paths import SCRIPTS_DIR

    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    try:
        import sync_templates as _sync_tpl

        _sync_tpl.sync_templates(templates_dir=TEMPLATES_DIR, docs_dir=target)
    except Exception:
        manifest_src = TEMPLATES_DIR / "manifest.json"
        if manifest_src.exists():
            shutil.copy2(manifest_src, dst_templates / "manifest.json")

    manifest_src = TEMPLATES_DIR / "manifest.json"

    synced_brands: List[str] = []
    for src in sorted(BRANDS_DIR.glob("*.json")):
        shutil.copy2(src, dst_brands / src.name)
        synced_brands.append(src.name)

    synced_js: List[str] = []
    for js_name in ("audit.js", "autofix.js"):
        src = JS_DIR / js_name
        if src.exists():
            shutil.copy2(src, dst_js / js_name)
            synced_js.append(js_name)

    # Sync atomic blocks bundle for zero-build browser Deck Builder (GitHub Pages + Local Studio)
    blocks_bundle_synced = False
    from .paths import SKILL_ROOT

    src_blocks_root = SKILL_ROOT / "templates_src"
    blocks_manifest_p = src_blocks_root / "blocks" / "blocks_manifest.json"
    if blocks_manifest_p.exists():
        manifest_data = json.loads(blocks_manifest_p.read_text(encoding="utf-8"))
        block_templates = {
            p.stem: p.read_text(encoding="utf-8")
            for p in sorted((src_blocks_root / "blocks").glob("*.html"))
        }
        presets = {}
        examples_dir = src_blocks_root / "examples"
        if examples_dir.exists():
            for ep in sorted(examples_dir.glob("*.json")):
                presets[ep.stem] = json.loads(ep.read_text(encoding="utf-8"))
        bundle_payload = {
            "schema_version": "1.0",
            "manifest": manifest_data,
            "base_css": "\n".join(
                [
                    (src_blocks_root / "_base" / "tokens_fallback.css").read_text(encoding="utf-8"),
                    (src_blocks_root / "_base" / "layout_reset.css").read_text(encoding="utf-8"),
                    (src_blocks_root / "blocks" / "blocks_styles.css").read_text(encoding="utf-8"),
                ]
            ),
            "bridge_js": (src_blocks_root / "_base" / "brand_bridge.js").read_text(encoding="utf-8"),
            "templates": block_templates,
            "presets": presets,
        }
        (target / "blocks_bundle.json").write_text(
            json.dumps(bundle_payload, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        blocks_bundle_synced = True

    return {
        "status": "PASS",
        "docs_dir": str(target),
        "templates_synced": len(synced_templates),
        "brands_synced": len(synced_brands),
        "js_engines_synced": synced_js,
        "manifest_synced": manifest_src.exists(),
        "blocks_bundle_synced": blocks_bundle_synced,
    }
