#!/usr/bin/env python3
"""Unit & integration tests for P01 (GitHub repo registry/filters) & P02 (Remote API fetchers)."""

from __future__ import annotations

import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "skills" / "asset-driven-designer" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import ingest_assets  # noqa: E402
import query_assets  # noqa: E402


def _make_png_bytes(width: int = 2400, height: int = 1350, color=(15, 23, 42)) -> bytes:
    img = Image.new("RGB", (width, height), color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class _FakeResp:
    def __init__(self, status_code: int = 200, json_data=None, content: bytes = b"", headers=None):
        self.status_code = status_code
        self._json = json_data
        self.content = content
        self.headers = headers or {}

    def json(self):
        return self._json

    def raise_for_status(self):
        if self.status_code >= 400:
            import requests

            err = requests.HTTPError(f"HTTP {self.status_code}")
            err.response = self
            raise err


class TestP01AndP02(unittest.TestCase):
    def test_directory_mapping_path_contains_and_exclude(self) -> None:
        mappings = [
            {
                "path_prefix": "assets",
                "path_contains": ["/3D/"],
                "exclude_contains": ["/High Contrast/"],
                "extensions": [".png"],
                "asset_type": "illustration",
            }
        ]
        self.assertIsNotNone(
            ingest_assets._match_directory_mapping("assets/Rocket/3D/rocket_3d.png", mappings)
        )
        self.assertIsNone(
            ingest_assets._match_directory_mapping("assets/Rocket/Flat/rocket_flat.svg", mappings)
        )
        self.assertIsNone(
            ingest_assets._match_directory_mapping("assets/Rocket/3D/High Contrast/rocket.png", mappings)
        )

    def test_github_rate_limit_graceful_handling(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ads_rl_") as tmp:
            conn = ingest_assets.init_db(Path(tmp) / "assets.db")
            fake_403 = _FakeResp(
                status_code=403,
                headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1893456000"},
            )
            with mock.patch("ingest_assets.requests.get", return_value=fake_403):
                stats = ingest_assets.ingest_github_repo(
                    conn,
                    {
                        "name": "test-repo",
                        "repo": "org/repo",
                        "branch": "main",
                        "directory_mappings": [],
                    },
                )
            conn.close()
            self.assertEqual(stats["errors"], 1)
            self.assertEqual(stats["inserted_or_updated"], 0)

    def test_fetch_lobe_icon_mocked_and_queried(self) -> None:
        sample_svg = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
            b'<circle cx="12" cy="12" r="10" fill="#4D6BFE"/></svg>'
        )
        with tempfile.TemporaryDirectory(prefix="ads_lobe_") as tmp:
            db_path = Path(tmp) / "assets.db"
            icon_dir = Path(tmp) / "icon"
            conn = ingest_assets.init_db(db_path)
            conn.close()

            with mock.patch("query_assets.requests.get", return_value=_FakeResp(200, content=sample_svg)):
                res = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="deepseek logo",
                    asset_type="icon",
                    fetch_lobe_icon=True,
                    iconify_dir=icon_dir,
                    top_k=3,
                )

            self.assertIn("lobe_icon_fallback", res)
            self.assertEqual(len(res["lobe_icon_fallback"]["fetched"]), 1)
            self.assertTrue((icon_dir / "lobe_deepseek.svg").exists())
            self.assertGreaterEqual(res["returned"], 1)
            self.assertEqual(res["results"][0]["source_type"], "lobe_icons")
            self.assertGreaterEqual(res["max_score"], 0.65)

    def test_fetch_openverse_cc0_resizes_and_computes_safe_zones(self) -> None:
        big_png = _make_png_bytes(2560, 1440, color=(18, 28, 52))
        openverse_json = {
            "results": [
                {
                    "id": "ov-abc-123",
                    "title": "Minimal Night Architecture",
                    "url": "https://cdn.example.org/arch.png",
                    "width": 2560,
                    "height": 1440,
                    "license": "cc0",
                    "license_url": "https://creativecommons.org/publicdomain/zero/1.0/",
                    "creator": "Public Author",
                    "foreign_landing_url": "https://example.org/arch",
                    "tags": [{"name": "architecture"}, {"name": "minimal"}],
                }
            ]
        }

        def fake_get(url, **kwargs):
            if "api.openverse.org" in url:
                self.assertEqual(kwargs["params"]["license"], "cc0,pdm")
                self.assertEqual(kwargs["params"]["aspect_ratio"], "wide")
                return _FakeResp(200, json_data=openverse_json)
            return _FakeResp(200, content=big_png)

        with tempfile.TemporaryDirectory(prefix="ads_ov_") as tmp:
            db_path = Path(tmp) / "assets.db"
            bg_dir = Path(tmp) / "bg"
            conn = ingest_assets.init_db(db_path)
            conn.close()

            with mock.patch("query_assets.requests.get", side_effect=fake_get):
                res = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="minimal night architecture",
                    asset_type="bg",
                    ratio="16:9",
                    fetch_openverse=True,
                    cache_dir=bg_dir,
                    top_k=3,
                )

            self.assertIn("openverse_fallback", res)
            self.assertEqual(len(res["openverse_fallback"]["fetched"]), 1)
            self.assertGreaterEqual(res["returned"], 1)
            top = res["results"][0]
            self.assertEqual(top["source_type"], "openverse")
            self.assertLessEqual(max(top["width"], top["height"]), 1920)
            self.assertTrue(len(top["dominant_hex_list"]) >= 1)
            self.assertTrue(top["best_safe_zone"])

    def test_fetch_stock_no_keys_and_pexels_mocked(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ads_stock_") as tmp:
            db_path = Path(tmp) / "assets.db"
            bg_dir = Path(tmp) / "bg"
            conn = ingest_assets.init_db(db_path)
            conn.close()

            clean_env = {k: v for k, v in os.environ.items() if k not in ("PEXELS_API_KEY", "PIXABAY_API_KEY", "UNSPLASH_ACCESS_KEY")}
            with mock.patch.dict(os.environ, clean_env, clear=True):
                res_nokey = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="desert dunes",
                    asset_type="bg",
                    fetch_stock=True,
                    cache_dir=bg_dir,
                )
            self.assertFalse(res_nokey["stock_fallback"]["attempted"])

            img_bytes = _make_png_bytes(1600, 900, color=(210, 175, 130))
            pexels_json = {
                "photos": [
                    {
                        "id": 998877,
                        "alt": "Warm desert dunes",
                        "photographer": "Jane Doe",
                        "url": "https://www.pexels.com/photo/998877",
                        "src": {"large2x": "https://images.pexels.com/photos/998877.jpeg"},
                    }
                ]
            }

            def fake_get(url, **kwargs):
                if "api.pexels.com" in url:
                    return _FakeResp(200, json_data=pexels_json)
                return _FakeResp(200, content=img_bytes)

            with mock.patch.dict(os.environ, {**clean_env, "PEXELS_API_KEY": "test-key"}, clear=True):
                with mock.patch("query_assets.requests.get", side_effect=fake_get):
                    res_ok = query_assets.query_assets_federated(
                        db_path=db_path,
                        query="desert dunes",
                        asset_type="bg",
                        ratio="16:9",
                        fetch_stock=True,
                        cache_dir=bg_dir,
                    )

            self.assertTrue(res_ok["stock_fallback"]["attempted"])
            self.assertEqual(len(res_ok["stock_fallback"]["fetched"]), 1)
            self.assertEqual(res_ok["results"][0]["source_type"], "pexels")
            # Verify remote_meta persisted in DB
            conn = sqlite3.connect(str(db_path))
            raw_sz = conn.execute("SELECT safe_zones_json FROM assets WHERE source_type='pexels'").fetchone()[0]
            conn.close()
            self.assertEqual(json.loads(raw_sz)["remote_meta"]["license"], "Pexels License (Free commercial, no attribution required)")


if __name__ == "__main__":
    unittest.main(verbosity=2)
