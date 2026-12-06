#!/usr/bin/env python3
"""
Asset-Driven Designer — Local Dual-Mode Web Studio Server (Zero Extra Dependencies).

Serves the static frontend in `docs/` AND exposes live backend APIs backed by the real
SQLite+FTS5 asset database, Playwright DOM/Refactoring UI auditor, and FFmpeg exporter.

Usage:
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
DOCS_DIR = REPO_ROOT / "docs"
SKILL_DIR = REPO_ROOT / "skills" / "asset-driven-designer"
SCRIPTS_DIR = SKILL_DIR / "scripts"
DB_PATH = SKILL_DIR / "references" / "assets.db"
EXPORTS_DIR = REPO_ROOT / "web_studio" / "exports"

sys.path.insert(0, str(SCRIPTS_DIR))
from query_assets import query_assets  # noqa: E402
from sync_timeline_srt import build_timeline_spec, parse_srt_or_vtt  # noqa: E402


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


def rewrite_html_for_headless_render(html: str) -> str:
    """Resolve relative ../assets/... and /api/asset/<id> URLs to local file:// URIs for Playwright."""
    def repl_api_asset(match: re.Match) -> str:
        aid = int(match.group(1))
        row = lookup_asset_row(aid)
        if row and Path(row["uri"]).exists():
            return Path(row["uri"]).resolve().as_uri()
        return match.group(0)

    out = re.sub(r"/api/asset/(\d+)", repl_api_asset, html)
    # Rewrite ../assets/ to docs/assets/ absolute file:// URI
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
            self._send_json({
                "mode": "studio",
                "db_assets": ensure_db_ready(),
                "playwright": has_pw,
                "ffmpeg": shutil.which("ffmpeg") is not None,
            })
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
            # Attach web-accessible preview URL + 3x3 heatmap matrix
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
            if not row or not Path(row["uri"]).exists():
                self.send_error(HTTPStatus.NOT_FOUND, "Asset file not found")
                return
            fpath = Path(row["uri"])
            ctype = mimetypes.guess_type(str(fpath))[0] or "application/octet-stream"
            data = fpath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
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
                    dest_dir = SKILL_DIR / "assets" / "library" / sub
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
                self._send_json({
                    "status": "ok",
                    "saved_path": str(saved_path),
                    "ingest_output": json.loads(proc.stdout) if proc.returncode == 0 and proc.stdout.strip() else proc.stderr,
                })
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        if path == "/api/sync-srt":
            try:
                body = self._read_json_body()
                srt_text = str(body.get("srt", "")).strip()
                fps = int(body.get("fps", 30))
                lead_ms = int(body.get("lead_ms", 60))
                with tempfile.NamedTemporaryFile(mode="w", suffix=".srt", encoding="utf-8", delete=False) as tf:
                    tf.write(srt_text)
                    tmp_srt = Path(tf.name)
                try:
                    cues = parse_srt_or_vtt(tmp_srt)
                    spec = build_timeline_spec(cues=cues, fps=fps, lead_ms=lead_ms)
                    self._send_json(spec)
                finally:
                    tmp_srt.unlink(missing_ok=True)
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

                EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
                stamp = int(time.time())
                prefix = f"studio_{stamp}"

                with tempfile.NamedTemporaryFile(mode="w", suffix=".html", encoding="utf-8", delete=False) as tf:
                    tf.write(html)
                    tmp_html = Path(tf.name)

                tmp_srt: Optional[Path] = None
                try:
                    if is_motion:
                        cmd = [
                            sys.executable, str(SCRIPTS_DIR / "render_motion.py"),
                            str(tmp_html),
                            "--size", f"{min(width, 1280)}x{min(height, 720)}" if width >= height else f"{width}x{height}",
                            "--fps", "24",
                            "--out-dir", str(EXPORTS_DIR),
                            "--prefix", prefix,
                        ]
                        if srt_text and str(srt_text).strip():
                            with tempfile.NamedTemporaryFile(mode="w", suffix=".srt", encoding="utf-8", delete=False) as sf:
                                sf.write(str(srt_text))
                                tmp_srt = Path(sf.name)
                            cmd += ["--srt", str(tmp_srt)]
                        if path == "/api/export":
                            cmd += ["--export", fmt if fmt in ("mp4", "gif") else "mp4"]
                    else:
                        cmd = [
                            sys.executable, str(SCRIPTS_DIR / "render_and_audit.py"),
                            str(tmp_html),
                            "--size", f"{width}x{height}",
                            "--scale", "2",
                            "--out-dir", str(EXPORTS_DIR),
                            "--prefix", prefix,
                        ]
                        if path == "/api/export":
                            cmd += ["--export", fmt if fmt in ("png", "pdf") else "png"]

                    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
                    if proc.returncode != 0:
                        self._send_json({"error": proc.stderr or proc.stdout}, status=500)
                        return

                    report = json.loads(proc.stdout)
                    if path == "/api/export":
                        exports = report.get("exports") or (report.get("runs", [{}])[0].get("exports", []))
                        if not exports:
                            self._send_json({"error": "No export artifact generated", "report": report}, status=500)
                            return
                        exp_path = Path(exports[0]["path"])
                        self._send_json({
                            "status": "ok",
                            "filename": exp_path.name,
                            "download_url": f"/api/download/{exp_path.name}",
                            "report": report,
                        })
                    else:
                        self._send_json(report)
                finally:
                    tmp_html.unlink(missing_ok=True)
                    if tmp_srt:
                        tmp_srt.unlink(missing_ok=True)
            except Exception as exc:
                self._send_json({"error": str(exc)}, status=500)
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Unknown API endpoint")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Asset-Driven Designer Local Web Studio server.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    args = parser.parse_args()

    asset_count = ensure_db_ready()
    server = ThreadingHTTPServer((args.host, args.port), StudioHandler)
    print(f"Asset-Driven Designer Web Studio running at http://{args.host}:{args.port} (SQLite assets: {asset_count})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Web Studio.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
