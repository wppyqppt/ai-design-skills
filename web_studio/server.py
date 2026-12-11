#!/usr/bin/env python3
"""
Asset-Driven Designer v2.0 — Local Dual-Mode Web Studio Server.

Powered directly by `design_core` in-process APIs and persistent `BrowserPool`
(eliminating cold subprocess/Chromium launches on every audit or export request).

Endpoints:
  GET  /api/health          Server status, DB count & live BrowserPool telemetry
  GET  /api/templates       Declarative template manifest (SSOT)
  GET  /api/brands          Installed 96-var Brand Design Tokens catalog
  GET  /api/assets          SQLite + FTS5 + CIE Lab + 3x3 safe-zone query
  GET  /api/asset/<id>      Stream local asset binary
  GET  /api/download/<file> Download exported PNG / PDF / PPTX / MP4 / GIF
  POST /api/upload          Upload local asset and incrementally ingest into SQLite
  POST /api/brand/generate  Synthesize WCAG-verified 96-var brand tokens from hex
  POST /api/sync-srt        In-process SRT/VTT breath-pause timeline alignment
  POST /api/audit           In-process Playwright DOM + pixel audit (+ optional auto_fix)
  POST /api/export          Export @2x PNG, vector PDF, editable PPTX, MP4, or GIF

Usage:
    ads studio [--host 127.0.0.1] [--port 8765]
    python3 web_studio/server.py [--host 127.0.0.1] [--port 8765]
"""

from __future__ import annotations

import argparse
import email
import email.policy
import json
import mimetypes
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import parse_qs, unquote, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
PACKAGES_DIR = REPO_ROOT / "packages"
if PACKAGES_DIR.exists() and str(PACKAGES_DIR) not in sys.path:
    sys.path.insert(0, str(PACKAGES_DIR))

from design_core import __version__, api, copilot, get_browser_pool  # noqa: E402
from design_core.paths import DEFAULT_DB_PATH, LIBRARY_DIR, SCRIPTS_DIR  # noqa: E402
from design_core.registry import load_template_manifest  # noqa: E402
from design_core.tokens import list_brands  # noqa: E402

DOCS_DIR = REPO_ROOT / "docs"
DB_PATH = DEFAULT_DB_PATH
EXPORTS_DIR = REPO_ROOT / "web_studio" / "exports"
REMOTE_CACHE_DIR = EXPORTS_DIR / "_remote_cache"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
from query_assets import query_assets  # noqa: E402


def ensure_db_ready() -> int:
    if not DB_PATH.exists():
        subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "ingest_assets.py"), "--db", str(DB_PATH)],
            check=False,
            capture_output=True,
        )
    if not DB_PATH.exists():
        return 0
    conn = sqlite3.connect(str(DB_PATH))
    try:
        return int(conn.execute("SELECT COUNT(*) FROM assets").fetchone()[0])
    finally:
        conn.close()


def lookup_asset_row(asset_id: int) -> Optional[Dict[str, Any]]:
    if not DB_PATH.exists():
        return None
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        row = conn.execute("SELECT * FROM assets WHERE id = ?", (asset_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def _fetch_or_cache_remote_asset(asset_id: int, url: str, fmt: Optional[str] = None) -> Optional[Path]:
    """Download and cache a remote http(s) asset locally so <img> renders SVGs with proper MIME."""
    import requests

    REMOTE_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ext = (fmt or Path(urlparse(url).path).suffix.lstrip(".") or "bin").lower().strip(".")
    cache_path = REMOTE_CACHE_DIR / f"asset_{asset_id}.{ext}"
    if cache_path.exists() and cache_path.stat().st_size > 0:
        return cache_path
    try:
        resp = requests.get(url, timeout=8, headers={"User-Agent": "ai-design-skills-studio/2.1"})
        if resp.status_code == 200 and resp.content:
            cache_path.write_bytes(resp.content)
            return cache_path
    except Exception:
        return None
    return None


def rewrite_html_for_headless_render(html: str) -> str:
    """Resolve relative ../assets/... and /api/asset/<id> URLs to local file:// URIs for Playwright."""

    def repl_api_asset(match: re.Match) -> str:
        aid = int(match.group(1))
        row = lookup_asset_row(aid)
        if row:
            uri = str(row["uri"])
            if uri.startswith(("http://", "https://")):
                cached = _fetch_or_cache_remote_asset(aid, uri, row.get("format"))
                return cached.resolve().as_uri() if cached else uri
            if Path(uri).exists():
                return Path(uri).resolve().as_uri()
        return match.group(0)

    out = re.sub(r"/api/asset/(\d+)", repl_api_asset, html)
    docs_assets_uri = (DOCS_DIR / "assets").resolve().as_uri().rstrip("/")
    out = out.replace("../assets/", f"{docs_assets_uri}/")
    out = out.replace("./assets/", f"{docs_assets_uri}/")
    return out


class StudioHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DOCS_DIR), **kwargs)

    def log_message(self, format: str, *args) -> None:
        sys.stderr.write(f"[studio] {self.address_string()} - {format % args}\n")

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            has_pw = True
            try:
                __import__("playwright")
            except ImportError:
                has_pw = False
            self._send_json(
                {
                    "mode": "studio",
                    "version": __version__,
                    "db_assets": ensure_db_ready(),
                    "playwright": has_pw,
                    "ffmpeg": shutil.which("ffmpeg") is not None,
                    "browser_pool": get_browser_pool().stats(),
                }
            )
            return

        if path == "/api/templates":
            self._send_json(load_template_manifest())
            return

        if path == "/api/brands":
            self._send_json({"brands": list_brands()})
            return

        if path == "/api/blocks":
            self._send_json(api.list_atomic_blocks())
            return

        if path == "/api/assets":
            qs = parse_qs(parsed.query)
            q = (qs.get("query", [""])[0] or "").strip() or None
            t = (qs.get("type", ["any"])[0] or "any").strip()
            bri = (qs.get("brightness", [""])[0] or "").strip() or None
            zone = (qs.get("prefer_zone", [""])[0] or "").strip() or None
            hex_c = (qs.get("target_hex", [""])[0] or "").strip() or None
            top_k = int(qs.get("top_k", ["24"])[0] or "24")

            ensure_db_ready()
            res = query_assets(
                db_path=DB_PATH,
                query=q,
                asset_type=t,
                prefer_zone=zone,
                target_hex=hex_c,
                brightness=bri,
                top_k=top_k,
            )
            conn = sqlite3.connect(str(DB_PATH))
            conn.row_factory = sqlite3.Row
            grid_map = {}
            for row in conn.execute("SELECT id, safe_zones_json FROM assets"):
                sz = json.loads(row["safe_zones_json"] or "{}")
                grid_map[int(row["id"])] = sz.get("grid_3x3_edge_variance")
            conn.close()

            for item in res.get("results", []):
                item["preview_url"] = f"/api/asset/{item['id']}"
                item["filename"] = Path(item["uri"]).name
                item["grid_3x3_edge_variance"] = grid_map.get(item["id"])
            self._send_json(res)
            return

        if path.startswith("/api/asset/"):
            try:
                aid = int(path.rsplit("/", 1)[-1])
            except ValueError:
                self.send_error(HTTPStatus.BAD_REQUEST, "Invalid asset id")
                return
            row = lookup_asset_row(aid)
            if not row:
                self.send_error(HTTPStatus.NOT_FOUND, "Asset record not found")
                return
            uri = str(row["uri"])
            fpath: Optional[Path] = None
            if uri.startswith(("http://", "https://")):
                fpath = _fetch_or_cache_remote_asset(aid, uri, row.get("format"))
                if fpath is None:
                    # Fallback to redirect if offline/timeout
                    self.send_response(302)
                    self.send_header("Location", uri)
                    self.end_headers()
                    return
            else:
                cand = Path(uri)
                if cand.exists():
                    fpath = cand
            if not fpath or not fpath.exists():
                self.send_error(HTTPStatus.NOT_FOUND, "Asset file not found")
                return
            ext = fpath.suffix.lower()
            ctype = "image/svg+xml" if ext == ".svg" else (mimetypes.guess_type(str(fpath))[0] or "application/octet-stream")
            data = fpath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "public, max-age=86400")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if path.startswith("/api/wechat-file/"):
            rel_parts = [p for p in unquote(path[len("/api/wechat-file/"):]).split("/") if p and p not in (".", "..")]
            if len(rel_parts) != 2 or not rel_parts[0].startswith("wechat_"):
                self.send_error(HTTPStatus.BAD_REQUEST, "Invalid wechat artifact path")
                return
            fpath = (EXPORTS_DIR / rel_parts[0] / rel_parts[1]).resolve()
            if not str(fpath).startswith(str(EXPORTS_DIR.resolve())) or not fpath.exists() or not fpath.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "WeChat artifact not found")
                return
            ctype = mimetypes.guess_type(str(fpath))[0] or "application/octet-stream"
            data = fpath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if path.startswith("/api/launch-kit-file/"):
            rel_parts = [p for p in unquote(path[len("/api/launch-kit-file/"):]).split("/") if p and p not in (".", "..")]
            if len(rel_parts) != 2 or not rel_parts[0].startswith("launch_kit_"):
                self.send_error(HTTPStatus.BAD_REQUEST, "Invalid launch kit file path")
                return
            fpath = (EXPORTS_DIR / rel_parts[0] / rel_parts[1]).resolve()
            if not str(fpath).startswith(str(EXPORTS_DIR.resolve())) or not fpath.exists() or not fpath.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Launch kit artifact not found")
                return
            ctype = mimetypes.guess_type(str(fpath))[0] or "application/octet-stream"
            data = fpath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            if fpath.suffix.lower() in (".pptx", ".zip"):
                self.send_header("Content-Disposition", f'attachment; filename="{fpath.name}"')
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        if path.startswith("/api/download/"):
            fname = Path(unquote(path.rsplit("/", 1)[-1])).name
            fpath = EXPORTS_DIR / fname
            if not fpath.exists():
                self.send_error(HTTPStatus.NOT_FOUND, "Exported file not found")
                return
            ctype = mimetypes.guess_type(str(fpath))[0] or "application/octet-stream"
            data = fpath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Disposition", f'attachment; filename="{fname}"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/upload":
            try:
                ctype = self.headers.get("Content-Type", "")
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length)
                msg = email.message_from_bytes(
                    f"Content-Type: {ctype}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8") + raw,
                    policy=email.policy.default,
                )
                saved_path: Optional[Path] = None
                for part in msg.iter_parts():
                    fname = part.get_filename()
                    if not fname:
                        continue
                    safe_name = re.sub(r"[^A-Za-z0-9._\-\u4e00-\u9fff]+", "_", Path(fname).name)
                    ext = Path(safe_name).suffix.lower()
                    sub = "icon" if ext == ".svg" else ("video_ref" if ext in (".mp4", ".mov", ".webm") else "bg")
                    dest_dir = LIBRARY_DIR / sub
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    saved_path = dest_dir / safe_name
                    saved_path.write_bytes(part.get_payload(decode=True) or b"")
                    break

                if not saved_path:
                    self._send_json({"error": "No file found in upload payload"}, status=400)
                    return

                proc = subprocess.run(
                    [sys.executable, str(SCRIPTS_DIR / "ingest_assets.py"), "--db", str(DB_PATH)],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                self._send_json(
                    {
                        "status": "ok",
                        "saved_path": str(saved_path),
                        "ingest_output": json.loads(proc.stdout)
                        if proc.returncode == 0 and proc.stdout.strip()
                        else proc.stderr,
                    }
                )
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        if path == "/api/assemble":
            try:
                body = self._read_json_body()
                spec = body.get("spec") or body
                brand = body.get("brand")
                ratio = body.get("ratio")
                run_audit = bool(body.get("audit", False))
                export_fmt = str(body.get("export_format", "") or "").lower()

                EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
                stamp = time.strftime("%Y%m%d_%H%M%S")
                out_html = EXPORTS_DIR / f"deck_{stamp}.html"

                # Browser preview uses ./assets/library/...; headless audit/PPTX uses file:// resolved paths
                preview_res = api.assemble_design_deck(
                    spec=spec,
                    brand=brand,
                    ratio=ratio,
                    return_html=True,
                    web_asset_prefix="./assets/library",
                )
                payload: Dict[str, Any] = {
                    "status": "ok",
                    "title": preview_res["title"],
                    "ratio": preview_res["ratio"],
                    "size": preview_res["size"],
                    "brand": preview_res["brand"],
                    "slide_count": preview_res["slide_count"],
                    "html": preview_res["html"],
                }

                if run_audit or export_fmt in ("pptx", "html"):
                    out_pptx = str(EXPORTS_DIR / f"deck_{stamp}.pptx") if export_fmt == "pptx" else None
                    disk_res = api.assemble_design_deck(
                        spec=spec,
                        out_path=str(out_html),
                        brand=brand,
                        ratio=ratio,
                        run_audit=run_audit,
                        export_pptx_path=out_pptx,
                    )
                    if run_audit and "audit" in disk_res:
                        payload["audit"] = disk_res["audit"]
                    if export_fmt == "pptx" and "pptx" in disk_res:
                        pptx_name = Path(disk_res["pptx"]["pptx_path"]).name
                        payload["pptx"] = disk_res["pptx"]
                        payload["download_url"] = f"/api/download/{pptx_name}"
                        payload["filename"] = pptx_name
                    elif export_fmt == "html":
                        payload["download_url"] = f"/api/download/{out_html.name}"
                        payload["filename"] = out_html.name

                self._send_json(payload)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/wechat":
            try:
                body = self._read_json_body()
                md_src = str(body.get("markdown") or "").strip()
                if not md_src:
                    self._send_json({"error": "Markdown content cannot be empty"}, status=400)
                    return
                job_id = f"wechat_{time.strftime('%Y%m%d_%H%M%S')}"
                out_dir = EXPORTS_DIR / job_id
                res = api.render_wechat_article(
                    markdown_source=md_src,
                    theme=str(body.get("theme") or "editorial_serif"),
                    hex_color=str(body["hex_color"]) if body.get("hex_color") else None,
                    account_name=str(body.get("account_name") or "AI Design Skills"),
                    author=str(body.get("author") or "编辑部"),
                    issue_label=str(body["issue_label"]) if body.get("issue_label") else None,
                    out_dir=str(out_dir),
                    export_long_img=bool(body.get("export_long_img", True)),
                    export_cover=bool(body.get("export_cover", True)),
                    scale=float(body.get("scale", 2.0)),
                )

                def _wc_url(abs_p: Optional[str]) -> Optional[str]:
                    if not abs_p:
                        return None
                    return f"/api/wechat-file/{job_id}/{Path(abs_p).name}"

                arts = res.get("artifacts", {})
                res["job_id"] = job_id
                res["urls"] = {
                    "inline_html": _wc_url(arts.get("inline_html_path")),
                    "preview_html": _wc_url(arts.get("preview_html_path")),
                    "long_image_png": _wc_url(arts.get("long_image_png")),
                    "cover_235_png": _wc_url(arts.get("cover_235_png")),
                }
                self._send_json(res)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/launch-kit":
            try:
                body = self._read_json_body()
                source = str(body.get("source") or str(REPO_ROOT)).strip()
                raw_readme = body.get("raw_readme")
                brand = str(body.get("brand") or "default_tech").strip()
                hex_color = body.get("hex_color") or body.get("hex")
                mode = body.get("mode")
                lang = str(body.get("lang") or "auto").strip()
                with_video = bool(body.get("with_video", False))
                with_ph = bool(body.get("with_ph", True))
                with_changelog = bool(body.get("with_changelog", True))
                make_zip = bool(body.get("make_zip", True))
                scale = float(body.get("scale", 2.0))
                provider = str(body.get("provider") or "smart-local").strip()
                api_key = body.get("api_key")
                base_url = body.get("base_url")
                model = body.get("model")
                kit_id = f"launch_kit_{time.strftime('%Y%m%d_%H%M%S')}"
                out_dir = EXPORTS_DIR / kit_id
                res = api.generate_launch_kit(
                    source=source,
                    out_dir=str(out_dir),
                    brand=brand,
                    hex_color=str(hex_color) if hex_color else None,
                    mode=str(mode) if mode else None,
                    lang=lang,
                    with_video=with_video,
                    with_ph=with_ph,
                    with_changelog=with_changelog,
                    make_zip=make_zip,
                    scale=scale,
                    raw_readme=str(raw_readme) if raw_readme else None,
                    provider=provider,
                    api_key=api_key,
                    base_url=base_url,
                    model=model,
                )

                def _kit_url(abs_p: Optional[str]) -> Optional[str]:
                    if not abs_p:
                        return None
                    return f"/api/launch-kit-file/{kit_id}/{Path(abs_p).name}"

                arts = res.get("artifacts", {})
                res["kit_id"] = kit_id
                res["urls"] = {
                    "og_card_png": _kit_url(arts.get("og_card_png")),
                    "architecture_png": _kit_url(arts.get("architecture_png")),
                    "ph_gallery_pngs": [_kit_url(p) for p in arts.get("ph_gallery_pngs", [])],
                    "changelog_png": _kit_url(arts.get("changelog_png")),
                    "deck_html": _kit_url(arts.get("deck_html")),
                    "deck_pptx": _kit_url(arts.get("deck_pptx")),
                    "deck_pdf": _kit_url(arts.get("deck_pdf")),
                    "preview_board_html": _kit_url(arts.get("preview_board_html")),
                    "promo_video_mp4": _kit_url(arts.get("promo_video_mp4")),
                    "bundle_zip": _kit_url(arts.get("bundle_zip")),
                    "social_carousel_pngs": [_kit_url(p) for p in arts.get("social_carousel_pngs", [])],
                }
                if arts.get("brand_tokens_json") and Path(arts["brand_tokens_json"]).exists():
                    res["brand_tokens"] = json.loads(Path(arts["brand_tokens_json"]).read_text(encoding="utf-8"))
                self._send_json(res)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/copilot":
            try:
                body = self._read_json_body()
                res = copilot.run_design_copilot(
                    prompt=str(body.get("prompt", "")),
                    current_template=body.get("current_template"),
                    current_slots=body.get("current_slots"),
                    provider=str(body.get("provider", "auto")),
                    api_key=body.get("api_key"),
                    base_url=body.get("base_url"),
                    model=body.get("model"),
                )
                self._send_json(res)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/brand/generate":
            try:
                body = self._read_json_body()
                name = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(body.get("name", "custom_brand")).strip()) or "custom_brand"
                hex_color = body.get("hex") or body.get("hex_color")
                mode = body.get("mode")
                with tempfile.TemporaryDirectory(prefix="studio_brand_") as tmp:
                    res = api.generate_brand_tokens(
                        name=name,
                        hex_color=str(hex_color) if hex_color else None,
                        mode=str(mode) if mode else None,
                        out_dir=tmp,
                        no_preview=True,
                    )
                    tokens_json = json.loads(Path(res["json_path"]).read_text(encoding="utf-8"))
                    res["tokens"] = tokens_json
                    self._send_json(res)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/voice":
            try:
                body = self._read_json_body()
                text = str(body.get("text", "")).strip()
                if not text:
                    self._send_json({"error": "Voice script text cannot be empty"}, status=400)
                    return
                EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
                stamp = time.strftime("%Y%m%d_%H%M%S")
                res = api.build_voice_package(
                    text=text,
                    out_dir=str(EXPORTS_DIR),
                    voice=body.get("voice") or None,
                    rate=str(body.get("rate") or "+0%"),
                    shots=int(body.get("shots", 3)),
                    prefix=f"studio_voice_{stamp}",
                )
                mp3_name = Path(res["mp3_path"]).name
                srt_text = Path(res["srt_path"]).read_text(encoding="utf-8")
                timeline_spec = json.loads(Path(res["timeline_json_path"]).read_text(encoding="utf-8"))
                self._send_json(
                    {
                        "status": "ok",
                        "provider": res.get("provider"),
                        "duration_sec": res.get("duration_sec"),
                        "audio_filename": mp3_name,
                        "audio_url": f"/api/download/{mp3_name}",
                        "srt_text": srt_text,
                        "timeline_spec": timeline_spec,
                    }
                )
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path == "/api/sync-srt":
            try:
                body = self._read_json_body()
                spec = api.sync_srt_timeline(
                    srt_input=str(body.get("srt", "")).strip(),
                    fps=int(body.get("fps", 30)),
                    shots=int(body.get("shots", 3)),
                    lead_ms=int(body.get("lead_ms", 60)),
                )
                self._send_json(spec)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=400)
            return

        if path in ("/api/audit", "/api/export"):
            try:
                body = self._read_json_body()
                html = rewrite_html_for_headless_render(str(body.get("html", "")))
                width = int(body.get("width", 1920))
                height = int(body.get("height", 1080))
                is_motion = bool(body.get("is_motion", False))
                fmt = str(body.get("format", "png")).lower()
                srt_text = body.get("srt")
                bgm_style = str(body.get("bgm") or "none").lower().strip()
                mix_sfx = bool(body.get("mix_sfx", True))
                audio_filename = body.get("audio_filename")
                auto_fix = bool(body.get("auto_fix", False))
                max_fix_rounds = int(body.get("max_fix_rounds", 3))
                brand = body.get("brand")

                EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
                stamp = int(time.time())
                prefix = f"studio_{stamp}"

                with tempfile.NamedTemporaryFile(mode="w", suffix=".html", encoding="utf-8", delete=False) as tf:
                    tf.write(html)
                    tmp_html = Path(tf.name)

                tmp_srt: Optional[Path] = None
                tmp_fixed: Optional[Path] = None
                try:
                    if is_motion:
                        if srt_text and str(srt_text).strip():
                            with tempfile.NamedTemporaryFile(mode="w", suffix=".srt", encoding="utf-8", delete=False) as sf:
                                sf.write(str(srt_text))
                                tmp_srt = Path(sf.name)
                        audio_p: Optional[str] = None
                        if audio_filename:
                            cand_a = (EXPORTS_DIR / Path(str(audio_filename)).name).resolve()
                            if str(cand_a).startswith(str(EXPORTS_DIR.resolve())) and cand_a.exists():
                                audio_p = str(cand_a)
                        target_size = (
                            f"{min(width, 1280)}x{min(height, 720)}"
                            if width >= height
                            else f"{min(width, 720)}x{min(height, 1280)}"
                        )
                        report = api.render_motion_preview(
                            html_path=str(tmp_html),
                            size=target_size,
                            fps=24,
                            brand=brand,
                            srt_path=str(tmp_srt) if tmp_srt else None,
                            audio_path=audio_p,
                            mix_sfx=mix_sfx,
                            bgm=bgm_style if bgm_style in ("ambient", "pulse") else "none",
                            export_formats=(fmt if fmt in ("mp4", "gif") else "mp4") if path == "/api/export" else None,
                            out_dir=str(EXPORTS_DIR),
                        )
                    elif path == "/api/export" and fmt == "pptx":
                        out_pptx = EXPORTS_DIR / f"{prefix}_{width}x{height}.pptx"
                        report = api.export_editable_pptx(
                            html_path=str(tmp_html),
                            out_path=str(out_pptx),
                            size=f"{width}x{height}",
                            brand=brand,
                        )
                        self._send_json(
                            {
                                "status": "ok",
                                "filename": out_pptx.name,
                                "download_url": f"/api/download/{out_pptx.name}",
                                "report": report,
                            }
                        )
                        return
                    else:
                        if auto_fix:
                            tmp_fixed = Path(tempfile.mkstemp(suffix="_healed.html")[1])
                        report = api.render_and_audit_static(
                            html_path=str(tmp_html),
                            size=f"{width}x{height}",
                            scale=2.0 if path == "/api/export" else 1.0,
                            brand=brand,
                            export_formats=(fmt if fmt in ("png", "pdf", "pptx") else "png") if path == "/api/export" else None,
                            out_dir=str(EXPORTS_DIR),
                            auto_fix=auto_fix,
                            max_fix_rounds=max_fix_rounds,
                            fixed_html_out=str(tmp_fixed) if tmp_fixed else None,
                        )
                        if tmp_fixed and tmp_fixed.exists():
                            report["healed_html"] = tmp_fixed.read_text(encoding="utf-8")

                    if path == "/api/export":
                        exports = report.get("exports") or (report.get("runs", [{}])[0].get("exports", []))
                        if not exports:
                            self._send_json({"error": "No export artifact generated", "report": report}, status=500)
                            return
                        exp_path = Path(exports[0]["path"])
                        self._send_json(
                            {
                                "status": "ok",
                                "filename": exp_path.name,
                                "download_url": f"/api/download/{exp_path.name}",
                                "report": report,
                            }
                        )
                    else:
                        self._send_json(report)
                finally:
                    tmp_html.unlink(missing_ok=True)
                    if tmp_srt:
                        tmp_srt.unlink(missing_ok=True)
                    if tmp_fixed:
                        tmp_fixed.unlink(missing_ok=True)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Unknown API endpoint")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Asset-Driven Designer v2.0 Local Web Studio server.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    args = parser.parse_args()

    asset_count = ensure_db_ready()
    server = ThreadingHTTPServer((args.host, args.port), StudioHandler)
    print(f"Asset-Driven Designer Web Studio v{__version__} running at http://{args.host}:{args.port} (SQLite assets: {asset_count})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Web Studio.")
    finally:
        server.server_close()
        get_browser_pool().close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
