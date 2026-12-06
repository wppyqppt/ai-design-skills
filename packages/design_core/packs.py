"""
Remote Template Packs & On-Demand Pull Engine (P06).

Enables scaling beyond 100+ templates while keeping the core repository lightweight:
  - Core repo ships ~16 curated offline templates in `skills/asset-driven-designer/templates/`.
  - Domain packs (`pack-saas`, `pack-ecommerce`, `pack-academic`, `pack-social-cn`, `pack-motion`)
    are indexed via lightweight `references/remote_templates_registry.json` + `references/template_packs.yaml`.
  - `search_templates(...)` federates local templates + pulled cache + remote packs index.
  - `pull_template_or_pack(...)` downloads single-file HTML on demand into `~/.cache/ai-design-skills/templates/`
    (or `--dest-dir`), validates SHA256 integrity and the 96-variable offline token contract, and updates
    the local cached registry.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

import requests
import yaml

from .paths import REFERENCES_DIR, SCRIPTS_DIR, TEMPLATES_DIR

PACKS_MANIFEST_PATH: Path = REFERENCES_DIR / "template_packs.yaml"
REMOTE_REGISTRY_PATH: Path = REFERENCES_DIR / "remote_templates_registry.json"
LOCAL_REGISTRY_PATH: Path = REFERENCES_DIR / "templates_registry.json"

DEFAULT_REQUIRED_VARS = ("--bg-canvas", "--text-primary", "--accent-primary")
DEFAULT_REQUIRED_HOOKS = ("applyBrandTokens",)
DEFAULT_FORBIDDEN_CDNS = (
    "cdn.tailwindcss.com",
    "fonts.googleapis.com",
    "unpkg.com",
    "cdn.jsdelivr.net",
)


def get_default_cache_dir() -> Path:
    env = os.environ.get("ADS_TEMPLATE_CACHE_DIR")
    if env:
        return Path(env).expanduser().resolve()
    return (Path.home() / ".cache" / "ai-design-skills" / "templates").resolve()


def load_packs_config(config_path: Path = PACKS_MANIFEST_PATH) -> Dict[str, Any]:
    if not config_path.exists():
        return {"packs": [], "contract": {}}
    return yaml.safe_load(config_path.read_text(encoding="utf-8")) or {}


def load_remote_registry(remote_path: Path = REMOTE_REGISTRY_PATH) -> Dict[str, Any]:
    if not remote_path.exists():
        return {"schema_version": "1.0", "templates": []}
    return json.loads(remote_path.read_text(encoding="utf-8"))


def list_template_packs(
    config_path: Path = PACKS_MANIFEST_PATH,
    remote_path: Path = REMOTE_REGISTRY_PATH,
) -> Dict[str, Any]:
    cfg = load_packs_config(config_path)
    remote = load_remote_registry(remote_path).get("templates", [])
    counts: Dict[str, int] = {}
    for item in remote:
        pid = str(item.get("pack_id", ""))
        counts[pid] = counts.get(pid, 0) + 1

    packs_out = []
    for pack in cfg.get("packs", []):
        pid = pack["id"]
        packs_out.append(
            {
                **pack,
                "indexed_templates": counts.get(pid, 0),
                "pull_command": f"ads template pull {pid}",
            }
        )
    return {
        "total_packs": len(packs_out),
        "total_remote_templates": len(remote),
        "cache_dir": str(get_default_cache_dir()),
        "packs": packs_out,
    }


def list_cached_templates(cache_dir: Optional[Path] = None) -> List[Dict[str, Any]]:
    cdir = Path(cache_dir).expanduser().resolve() if cache_dir else get_default_cache_dir()
    idx_path = cdir / "cached_templates_registry.json"
    if not idx_path.exists():
        return []
    try:
        data = json.loads(idx_path.read_text(encoding="utf-8"))
        entries = []
        for t in data.get("templates", []):
            local_f = Path(t.get("path", ""))
            if local_f.exists():
                entries.append(t)
        return entries
    except Exception:
        return []


def validate_template_contract(
    html_bytes: bytes,
    expected_sha256: Optional[str] = None,
    config_path: Path = PACKS_MANIFEST_PATH,
) -> Dict[str, Any]:
    """Validate SHA256 digest and offline 96-variable design token contract."""
    actual_sha256 = hashlib.sha256(html_bytes).hexdigest()
    errors: List[str] = []

    if expected_sha256 and expected_sha256.lower() not in ("none", "null", "auto"):
        if actual_sha256.lower() != expected_sha256.strip().lower():
            errors.append(
                f"SHA256 mismatch: expected {expected_sha256}, got {actual_sha256}"
            )

    text = html_bytes.decode("utf-8", errors="ignore")
    if "<html" not in text.lower() or "</html>" not in text.lower():
        errors.append("Invalid HTML document: missing <html>...</html> structure.")

    cfg = load_packs_config(config_path)
    contract = cfg.get("contract", {})
    req_vars: Sequence[str] = contract.get("required_css_vars", DEFAULT_REQUIRED_VARS)
    req_hooks: Sequence[str] = contract.get("required_hooks", DEFAULT_REQUIRED_HOOKS)
    banned_cdns: Sequence[str] = contract.get("forbidden_cdn_patterns", DEFAULT_FORBIDDEN_CDNS)

    missing_vars = [v for v in req_vars if v not in text]
    if missing_vars:
        errors.append(f"Missing required design token CSS variable(s): {', '.join(missing_vars)}")

    missing_hooks = [h for h in req_hooks if h not in text]
    if missing_hooks:
        errors.append(f"Missing required brand bridge hook(s): {', '.join(missing_hooks)}")

    found_cdns = [c for c in banned_cdns if c.lower() in text.lower()]
    if found_cdns:
        errors.append(f"Forbidden external CDN reference(s) detected: {', '.join(found_cdns)}")

    return {
        "valid": len(errors) == 0,
        "sha256": actual_sha256,
        "errors": errors,
    }


def search_templates(
    query: Optional[str] = None,
    category: Optional[str] = None,
    ratio: Optional[str] = None,
    pack_id: Optional[str] = None,
    include_remote: bool = True,
    top_k: int = 8,
    cache_dir: Optional[Path] = None,
    local_registry_path: Path = LOCAL_REGISTRY_PATH,
    remote_registry_path: Path = REMOTE_REGISTRY_PATH,
) -> Dict[str, Any]:
    """Search local core templates, locally cached pulled templates, and remote template packs."""
    if str(SCRIPTS_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPTS_DIR))
    import query_templates as _qt  # noqa: E402

    res = _qt.query_templates(
        query=query,
        category=category,
        ratio=ratio,
        top_k=max(top_k, 50),
        registry_path=local_registry_path,
        include_remote=include_remote,
        remote_registry_path=remote_registry_path,
    )

    cached_by_id = {t["id"]: t for t in list_cached_templates(cache_dir)}
    enriched: List[Dict[str, Any]] = []
    for item in res.get("results", []):
        if pack_id and item.get("pack_id") != pack_id:
            continue
        rec = dict(item)
        if rec["id"] in cached_by_id and rec.get("source") == "remote":
            rec["source"] = "cached"
            rec["path"] = cached_by_id[rec["id"]]["path"]
        if rec.get("source") == "remote":
            rec["pull_command"] = f"ads template pull {rec['id']}"
        enriched.append(rec)

    top = enriched[: max(1, top_k)]
    return {
        "query_params": {
            "query": query,
            "category": category,
            "ratio": ratio,
            "pack_id": pack_id,
            "include_remote": include_remote,
            "top_k": top_k,
        },
        "total_matched": len(enriched),
        "returned": len(top),
        "results": top,
    }


def _fetch_template_bytes(item: Dict[str, Any], pack_cfg: Optional[Dict[str, Any]] = None) -> bytes:
    urls: List[str] = []
    if item.get("raw_url"):
        urls.append(str(item["raw_url"]))
    if pack_cfg:
        fname = item.get("filename") or f"{item['id']}.html"
        if pack_cfg.get("base_raw_url"):
            u = f"{str(pack_cfg['base_raw_url']).rstrip('/')}/{fname}"
            if u not in urls:
                urls.append(u)
        if pack_cfg.get("mirror_raw_url"):
            u = f"{str(pack_cfg['mirror_raw_url']).rstrip('/')}/{fname}"
            if u not in urls:
                urls.append(u)

    last_err = "No download URL configured."
    for url in urls:
        if url.startswith("file://"):
            local_p = Path(url[7:])
            if local_p.exists():
                return local_p.read_bytes()
            last_err = f"Local file not found: {local_p}"
            continue
        try:
            resp = requests.get(url, headers={"User-Agent": "ai-design-skills/2.1"}, timeout=20)
            resp.raise_for_status()
            return resp.content
        except Exception as exc:
            last_err = f"{url}: {exc}"

    raise RuntimeError(f"Failed to download template '{item.get('id')}': {last_err}")


def pull_template_or_pack(
    target: str,
    cache_dir: Optional[Path] = None,
    dest_dir: Optional[Path] = None,
    verify_sha256: bool = True,
    config_path: Path = PACKS_MANIFEST_PATH,
    remote_path: Path = REMOTE_REGISTRY_PATH,
) -> Dict[str, Any]:
    """Download a single remote template ID or an entire pack ID, validate contract, and register locally."""
    cfg = load_packs_config(config_path)
    packs_map = {p["id"]: p for p in cfg.get("packs", [])}
    remote_items = load_remote_registry(remote_path).get("templates", [])

    key = target.strip()
    if key in packs_map:
        selected = [t for t in remote_items if t.get("pack_id") == key]
        pull_mode = "pack"
    else:
        selected = [
            t for t in remote_items if t.get("id") == key or t.get("filename") == key
        ]
        pull_mode = "template"

    if not selected:
        available_packs = sorted(packs_map.keys())
        raise KeyError(
            f"Target '{target}' not found in remote template index. Available packs: {', '.join(available_packs)}"
        )

    out_dir = Path(dest_dir).expanduser().resolve() if dest_dir else (
        Path(cache_dir).expanduser().resolve() if cache_dir else get_default_cache_dir()
    )
    out_dir.mkdir(parents=True, exist_ok=True)

    idx_path = out_dir / "cached_templates_registry.json"
    existing_cached: Dict[str, Dict[str, Any]] = {}
    if idx_path.exists():
        try:
            for entry in json.loads(idx_path.read_text(encoding="utf-8")).get("templates", []):
                existing_cached[entry["id"]] = entry
        except Exception:
            pass

    pulled: List[Dict[str, Any]] = []
    errors: List[Dict[str, Any]] = []

    for item in selected:
        tid = item["id"]
        fname = item.get("filename") or f"{tid}.html"
        pack_cfg = packs_map.get(item.get("pack_id", ""))
        try:
            raw_bytes = _fetch_template_bytes(item, pack_cfg=pack_cfg)
            expected_sha = item.get("sha256") if verify_sha256 else None
            validation = validate_template_contract(
                raw_bytes,
                expected_sha256=expected_sha,
                config_path=config_path,
            )
            if not validation["valid"]:
                errors.append({"id": tid, "errors": validation["errors"]})
                continue

            saved_path = out_dir / fname
            saved_path.write_bytes(raw_bytes)

            cached_entry = {
                **item,
                "source": "cached",
                "path": str(saved_path.resolve()),
                "sha256": validation["sha256"],
            }
            existing_cached[tid] = cached_entry
            pulled.append(
                {
                    "id": tid,
                    "pack_id": item.get("pack_id"),
                    "path": str(saved_path.resolve()),
                    "sha256": validation["sha256"],
                    "bytes": len(raw_bytes),
                }
            )
        except Exception as exc:
            errors.append({"id": tid, "errors": [str(exc)]})

    idx_payload = {
        "schema_version": "1.0",
        "cache_dir": str(out_dir),
        "total_cached": len(existing_cached),
        "templates": sorted(existing_cached.values(), key=lambda x: x["id"]),
    }
    idx_path.write_text(json.dumps(idx_payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "status": "PASS" if pulled and not errors else ("PARTIAL" if pulled else "FAIL"),
        "mode": pull_mode,
        "target": target,
        "output_dir": str(out_dir),
        "pulled_count": len(pulled),
        "pulled": pulled,
        "errors": errors,
        "cached_index_path": str(idx_path),
    }
