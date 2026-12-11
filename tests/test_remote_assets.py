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

    def test_fts_prefix_cap_brand_filter_force_remote_and_icon_set(self) -> None:
        sample_svg = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            b'stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="2"/></svg>'
        )
        with tempfile.TemporaryDirectory(prefix="ads_fts_prefix_") as tmp:
            db_path = Path(tmp) / "assets.db"
            icon_dir = Path(tmp) / "icon"
            icon_dir.mkdir(parents=True, exist_ok=True)
            conn = ingest_assets.init_db(db_path)

            # Seed: (1) a brand logo `discord.svg`, (2) a non-brand prefix-collision icon `discovery.svg`,
            # and (3) an exact match icon `star.svg`
            for fname, src_type, tags in (
                ("svgl-discord.svg", "github", "discord brand logo svgl icon svg"),
                ("discovery.svg", "local", "discovery explore icon svg"),
                ("star.svg", "local", "star favorite icon svg"),
            ):
                p = icon_dir / fname
                p.write_bytes(sample_svg)
                ingest_assets.upsert_asset(
                    conn,
                    {
                        "source_type": src_type,
                        "uri": str(p.resolve()),
                        "file_hash": ingest_assets.md5_bytes(sample_svg + fname.encode()),
                        "format": "svg",
                        "width": 24,
                        "height": 24,
                        "aspect_ratio_label": "1:1",
                        "dominant_hex_list": [],
                        "brightness_score": 50.0,
                        "safe_zones_json": {},
                        "tags": tags,
                        "folder_category": "icon",
                        "asset_type": "icon",
                        "svg_viewbox": "0 0 24 24",
                        "supports_current_color": 1,
                    },
                )
            conn.commit()
            conn.close()

            # 1. Default --type icon filters out svgl-discord.svg AND caps prefix-only `discovery.svg` <= 0.50
            local_only = query_assets.query_assets(
                db_path=db_path,
                query="disc vinyl",
                asset_type="icon",
                top_k=5,
            )
            self.assertEqual(local_only["brand_logos_filtered"], 1)
            self.assertTrue(all("discord" not in r["uri"].lower() for r in local_only["results"]))
            self.assertLessEqual(local_only["max_score"], 0.50)
            self.assertEqual(local_only["recommended_tier"], "tier2_or_tier3")

            # 2. Explicit --include-brands reveals discord.svg, still capped <= 0.50 for prefix-only `disc vinyl`
            with_brands = query_assets.query_assets(
                db_path=db_path,
                query="disc vinyl",
                asset_type="icon",
                include_brands=True,
                top_k=5,
            )
            self.assertTrue(any("discord" in r["uri"].lower() for r in with_brands["results"]))
            self.assertLessEqual(with_brands["max_score"], 0.50)

            # 3. Federated query triggers Iconify locked to single prefix (lucide) instead of short-circuiting
            seen_prefixes = []

            def fake_iconify_get(url, **kwargs):
                if "api.iconify.design/search" in url:
                    seen_prefixes.append(kwargs["params"].get("prefix"))
                    q = kwargs["params"].get("query", "")
                    if q == "disc vinyl":
                        return _FakeResp(200, json_data={"icons": []})
                    pref = kwargs["params"].get("prefix", "lucide")
                    return _FakeResp(200, json_data={"icons": [f"{pref}:disc", f"{pref}:disc-3", "coolicons:disc-bulk"]})
                return _FakeResp(200, content=sample_svg)

            with mock.patch("query_assets.requests.get", side_effect=fake_iconify_get):
                fed = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="disc vinyl",
                    asset_type="icon",
                    fetch_iconify=True,
                    icon_set="lucide",
                    iconify_dir=icon_dir,
                    top_k=3,
                )

            self.assertIn("iconify_fallback", fed)
            self.assertEqual(fed["iconify_fallback"]["icon_set"], "lucide")
            self.assertEqual(fed["iconify_fallback"]["prefix"], "lucide")
            self.assertTrue(all(p == "lucide" for p in seen_prefixes))
            self.assertTrue(all("iconify_lucide_" in f for f in fed["iconify_fallback"]["fetched"]))
            self.assertTrue("iconify_lucide_disc" in fed["results"][0]["uri"])
            self.assertNotIn("discord", fed["results"][0]["uri"].lower())

            # 4. --force-remote forces Iconify even when local exact match (`star.svg`) has score >= 0.90,
            # and --icon-set phosphor maps to Iconify prefix `ph`.
            seen_prefixes.clear()
            with mock.patch("query_assets.requests.get", side_effect=fake_iconify_get):
                forced = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="star",
                    asset_type="icon",
                    fetch_iconify=True,
                    force_remote=True,
                    icon_set="phosphor",
                    iconify_dir=icon_dir,
                    top_k=3,
                )
            self.assertIn("iconify_fallback", forced)
            self.assertEqual(forced["iconify_fallback"]["prefix"], "ph")
            self.assertEqual(seen_prefixes, ["ph"])

    def test_offline_24px_linear_icon_library_coverage(self) -> None:
        icon_dir = REPO_ROOT / "skills" / "asset-driven-designer" / "assets" / "library" / "icon"
        required = (
            "star", "git_branch", "clock", "calendar", "flame", "sparkles",
            "external_link", "heart", "bookmark", "copy", "compass", "map_pin",
            "activity", "award", "layers",
        )
        for name in required:
            p = icon_dir / f"{name}.svg"
            self.assertTrue(p.exists(), f"Missing offline 24px linear icon: {p.name}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn('viewBox="0 0 24 24"', txt)
            self.assertIn('stroke-width="2"', txt)
            self.assertIn("currentColor", txt)

    def test_icon_set_filters_local_sqlite_families_and_prevents_iconify_shortcut(self) -> None:
        svg_24 = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            b'stroke="currentColor" stroke-width="2"><path d="M3 17l6-6 4 4 8-8"/></svg>'
        )
        svg_256 = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256"><path d="M0 0h256v256H0z"/></svg>'
        svg_15 = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 15 15"><path d="M1 1h13v13H1z"/></svg>'

        with tempfile.TemporaryDirectory(prefix="ads_icon_set_") as tmp:
            db_path = Path(tmp) / "assets.db"
            icon_dir = Path(tmp) / "icon"
            icon_dir.mkdir(parents=True, exist_ok=True)
            conn = ingest_assets.init_db(db_path)

            seeded = [
                (
                    "https://raw.githubusercontent.com/phosphor-icons/core/main/assets/duotone/chart-line-up-duotone.svg",
                    "github",
                    "phosphor-duotone",
                    "0 0 256 256",
                    "phosphor duotone ui icon svg phosphor-icons core github phosphor-duotone chart line up",
                ),
                (
                    "https://raw.githubusercontent.com/radix-ui/icons/master/packages/radix-icons/icons/component-1.svg",
                    "github",
                    "radix-icons",
                    "0 0 15 15",
                    "radix minimal linear ui icon svg radix-ui icons github radix-icons component 1",
                ),
                (
                    str((icon_dir / "iconify_tabler_droplets.svg").resolve()),
                    "local",
                    "icon",
                    "0 0 24 24",
                    "local icon svg iconify tabler droplets",
                ),
                (
                    "https://raw.githubusercontent.com/phosphor-icons/core/main/assets/regular/compass.svg",
                    "github",
                    "phosphor-regular",
                    "0 0 256 256",
                    "phosphor regular outline ui icon svg phosphor-icons core github phosphor-regular compass",
                ),
                (
                    str((icon_dir / "arrow_right.svg").resolve()),
                    "local",
                    "icon",
                    "0 0 24 24",
                    "local icon svg 1:1 arrow right currentcolor",
                ),
            ]
            (icon_dir / "iconify_tabler_droplets.svg").write_bytes(svg_24)
            (icon_dir / "arrow_right.svg").write_bytes(svg_24)

            for idx, (uri, src_type, folder_cat, vb, tags) in enumerate(seeded):
                raw_b = svg_256 if "256" in vb else (svg_15 if "15" in vb else svg_24)
                ingest_assets.upsert_asset(
                    conn,
                    {
                        "source_type": src_type,
                        "uri": uri,
                        "file_hash": ingest_assets.md5_bytes(raw_b + f"{idx}".encode()),
                        "format": "svg",
                        "width": 256 if "256" in vb else (15 if "15" in vb else 24),
                        "height": 256 if "256" in vb else (15 if "15" in vb else 24),
                        "aspect_ratio_label": "1:1",
                        "dominant_hex_list": [],
                        "brightness_score": 50.0,
                        "safe_zones_json": {},
                        "tags": tags,
                        "folder_category": folder_cat,
                        "asset_type": "icon",
                        "svg_viewbox": vb,
                        "supports_current_color": 1,
                    },
                )
            conn.commit()
            conn.close()

            # 1. Without --icon-set (and with local_only=False to include GitHub URLs), phosphor-duotone & radix match
            unfiltered = query_assets.query_assets(
                db_path=db_path, query="chart line up", asset_type="icon", local_only=False, top_k=3
            )
            self.assertGreaterEqual(unfiltered["max_score"], 0.90)
            self.assertEqual(unfiltered["results"][0]["icon_family"], "phosphor-duotone")

            # 2. With --icon-set lucide, phosphor-duotone & radix are excluded -> triggers Iconify lucide fetch!
            seen_prefixes = []

            def fake_iconify(url, **kwargs):
                if "api.iconify.design/search" in url:
                    pref = kwargs["params"].get("prefix")
                    seen_prefixes.append(pref)
                    return _FakeResp(200, json_data={"icons": [f"{pref}:chart-line"]})
                return _FakeResp(200, content=svg_24)

            with mock.patch("query_assets.requests.get", side_effect=fake_iconify):
                fed_lucide = query_assets.query_assets_federated(
                    db_path=db_path,
                    query="chart line up",
                    asset_type="icon",
                    icon_set="lucide",
                    local_only=False,
                    fetch_iconify=True,
                    iconify_dir=icon_dir,
                    top_k=3,
                )
            self.assertIn("iconify_fallback", fed_lucide)
            self.assertEqual(seen_prefixes, ["lucide"])
            self.assertGreaterEqual(fed_lucide["icon_set_filtered"], 4)
            self.assertTrue(all(r["icon_family"] == "lucide" for r in fed_lucide["results"]))
            self.assertTrue(any("iconify_lucide_chart-line" in r["uri"] for r in fed_lucide["results"]))

            # 3. Radix (0 0 15 15) is excluded under --icon-set lucide
            radix_excluded = query_assets.query_assets(
                db_path=db_path,
                query="component",
                asset_type="icon",
                icon_set="lucide",
                local_only=False,
                top_k=3,
            )
            self.assertEqual(radix_excluded["returned"], 0)

            # 4. --icon-set tabler returns only tabler; --icon-set phosphor excludes phosphor-duotone
            tabler_only = query_assets.query_assets(
                db_path=db_path,
                query="droplets",
                asset_type="icon",
                icon_set="tabler",
                local_only=False,
                top_k=3,
            )
            self.assertEqual(tabler_only["returned"], 1)
            self.assertEqual(tabler_only["results"][0]["icon_family"], "tabler")

            phosphor_only = query_assets.query_assets(
                db_path=db_path,
                query="compass",
                asset_type="icon",
                icon_set="phosphor",
                local_only=False,
                top_k=3,
            )
            self.assertEqual(phosphor_only["returned"], 1)
            self.assertEqual(phosphor_only["results"][0]["icon_family"], "phosphor")
            phosphor_no_duotone = query_assets.query_assets(
                db_path=db_path,
                query="chart line up",
                asset_type="icon",
                icon_set="phosphor",
                local_only=False,
                top_k=3,
            )
            self.assertEqual(phosphor_no_duotone["returned"], 0)

    def test_compound_icon_score_cap_and_batch_icons_retrieval(self) -> None:
        svg_24 = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            b'stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/></svg>'
        )
        with tempfile.TemporaryDirectory(prefix="ads_batch_icons_") as tmp:
            db_path = Path(tmp) / "assets.db"
            icon_dir = Path(tmp) / "icon"
            icon_dir.mkdir(parents=True, exist_ok=True)
            conn = ingest_assets.init_db(db_path)

            # Seed only compound matches for sun/moon/check, and exact matches for copy/zap
            seeded = [
                ("iconify_lucide_thermometer-sun.svg", "local icon svg iconify lucide thermometer sun"),
                ("cloud-moon.svg", "lucide outline ui icon svg cloud moon"),
                ("check_circle.svg", "local icon svg check circle"),
                ("copy.svg", "local icon svg copy"),
                ("zap.svg", "local icon svg zap"),
            ]
            for fname, tags in seeded:
                p = icon_dir / fname
                p.write_bytes(svg_24)
                ingest_assets.upsert_asset(
                    conn,
                    {
                        "source_type": "local",
                        "uri": str(p.resolve()),
                        "file_hash": ingest_assets.md5_bytes(svg_24 + fname.encode()),
                        "format": "svg",
                        "width": 24,
                        "height": 24,
                        "aspect_ratio_label": "1:1",
                        "dominant_hex_list": [],
                        "brightness_score": 50.0,
                        "safe_zones_json": {},
                        "tags": tags,
                        "folder_category": "icon",
                        "asset_type": "icon",
                        "svg_viewbox": "0 0 24 24",
                        "supports_current_color": 1,
                    },
                )
            conn.commit()
            conn.close()

            # 1. Compound partial matches (`thermometer-sun`, `cloud-moon`, `check_circle`) are capped <= 0.55
            for q_name in ("sun", "moon", "check"):
                res = query_assets.query_assets(db_path=db_path, query=q_name, asset_type="icon", icon_set="lucide", top_k=3)
                self.assertLessEqual(res["max_score"], 0.55, f"{q_name} compound match exceeded 0.55: {res['results']}")
                self.assertEqual(res["recommended_tier"], "tier2_or_tier3")
                self.assertEqual(res["results"][0]["score_breakdown"]["match_tier"], "compound_partial")

            # 2. Batch `--icons sun,moon,copy,check,zap` fetches missing exact icons via Iconify lucide and caches them
            fetched_queries = []

            def fake_iconify(url, **kwargs):
                if "api.iconify.design/search" in url:
                    q = kwargs["params"]["query"]
                    pref = kwargs["params"]["prefix"]
                    fetched_queries.append((pref, q))
                    # Return compound distractors BEFORE exact icon to also test exact-slug ranking in Iconify fetcher
                    return _FakeResp(200, json_data={"icons": [f"{pref}:cloud-{q}", f"{pref}:{q}-dim", f"{pref}:{q}"]})
                return _FakeResp(200, content=svg_24)

            with mock.patch("query_assets.requests.get", side_effect=fake_iconify):
                batch = query_assets.query_icons_batch(
                    icons=["sun", "moon", "copy", "check", "zap"],
                    db_path=db_path,
                    icon_set="lucide",
                    iconify_dir=icon_dir,
                    top_k=3,
                )

            self.assertEqual(batch["mode"], "batch_icons")
            self.assertEqual(batch["icon_set"], "lucide")
            self.assertEqual(batch["found_count"], 5)
            self.assertEqual(batch["exact_count"], 5)
            self.assertEqual(batch["remote_fetched_count"], 3)
            self.assertEqual(batch["missing"], [])
            self.assertEqual(fetched_queries, [("lucide", "sun"), ("lucide", "moon"), ("lucide", "check")])

            for name in ("sun", "moon", "check"):
                info = batch["icons"][name]
                self.assertTrue(info["exact_match"])
                self.assertTrue(info["fetched_remote"])
                self.assertEqual(info["match_tier"], "exact_stem")
                self.assertIn(f"iconify_lucide_{name}.svg", info["uri"])
            for name in ("copy", "zap"):
                info = batch["icons"][name]
                self.assertTrue(info["exact_match"])
                self.assertFalse(info["fetched_remote"])
                self.assertEqual(info["match_tier"], "exact_stem")

            # 3. Second run resolves all 5 locally from cache with zero remote fetches
            fetched_queries.clear()
            with mock.patch("query_assets.requests.get", side_effect=fake_iconify):
                batch2 = query_assets.query_icons_batch(
                    icons=["sun", "moon", "copy", "check", "zap"],
                    db_path=db_path,
                    icon_set="lucide",
                    iconify_dir=icon_dir,
                    top_k=3,
                )
            self.assertEqual(batch2["remote_fetched_count"], 0)
            self.assertEqual(batch2["exact_count"], 5)
            self.assertEqual(fetched_queries, [])

        # 4. Verify newly added offline brand-visual 24px linear icons exist in library
        icon_lib = REPO_ROOT / "skills" / "asset-driven-designer" / "assets" / "library" / "icon"
        for name in ("sun", "moon", "check", "contrast", "type", "droplet", "swatch_book", "ruler", "frame", "grid"):
            p = icon_lib / f"{name}.svg"
            self.assertTrue(p.exists(), f"Missing brand-visual 24px icon: {p.name}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn('viewBox="0 0 24 24"', txt)
            self.assertIn('stroke-width="2"', txt)
            self.assertIn("currentColor", txt)

    def test_icon_local_only_default_local_first_priority_and_web_ui_icons(self) -> None:
        svg_24 = (
            b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
            b'stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/></svg>'
        )
        with tempfile.TemporaryDirectory(prefix="ads_local_first_") as tmp:
            db_path = Path(tmp) / "assets.db"
            icon_dir = Path(tmp) / "icon"
            icon_dir.mkdir(parents=True, exist_ok=True)
            conn = ingest_assets.init_db(db_path)

            local_p = icon_dir / "circle_alert.svg"
            local_p.write_bytes(svg_24)
            missing_p = icon_dir / "deleted_stale_alert.svg"  # intentionally never created on disk

            seeded = [
                # Remote GitHub Raw exact match seeded FIRST (lower id)
                (
                    "https://raw.githubusercontent.com/lucide-icons/lucide/main/icons/circle-alert.svg",
                    "github",
                    "ui-icons",
                    "lucide outline icon svg circle alert",
                ),
                # Stale missing local file
                (
                    str(missing_p.resolve()),
                    "local",
                    "icon",
                    "local icon svg deleted stale alert circle",
                ),
                # Real local on-disk SVG
                (
                    str(local_p.resolve()),
                    "local",
                    "icon",
                    "local icon svg circle alert",
                ),
            ]
            for idx, (uri, src_type, fc, tags) in enumerate(seeded):
                ingest_assets.upsert_asset(
                    conn,
                    {
                        "source_type": src_type,
                        "uri": uri,
                        "file_hash": ingest_assets.md5_bytes(svg_24 + f"lf_{idx}".encode()),
                        "format": "svg",
                        "width": 24,
                        "height": 24,
                        "aspect_ratio_label": "1:1",
                        "dominant_hex_list": [],
                        "brightness_score": 50.0,
                        "safe_zones_json": {},
                        "tags": tags,
                        "folder_category": fc,
                        "asset_type": "icon",
                        "svg_viewbox": "0 0 24 24",
                        "supports_current_color": 1,
                    },
                )
            conn.commit()
            conn.close()

            # 1. Default `--type icon` enables local_only=True, filters GitHub Raw & stale missing files, returns local_path
            default_res = query_assets.query_assets(db_path=db_path, query="circle alert", asset_type="icon", top_k=5)
            self.assertTrue(default_res["query_params"]["local_only"])
            self.assertEqual(default_res["remote_urls_filtered"], 1)
            self.assertEqual(default_res["stale_missing_filtered"], 1)
            self.assertEqual(default_res["returned"], 1)
            self.assertEqual(default_res["results"][0]["local_path"], str(local_p.resolve()))

            # 2. Even with local_only=False (--no-local-only), local on-disk SVG sorts strictly BEFORE GitHub Raw URL
            both_res = query_assets.query_assets(
                db_path=db_path, query="circle alert", asset_type="icon", local_only=False, top_k=5
            )
            self.assertEqual(both_res["returned"], 2)
            self.assertEqual(both_res["results"][0]["local_path"], str(local_p.resolve()))
            self.assertIsNone(both_res["results"][1]["local_path"])
            self.assertTrue(both_res["results"][1]["uri"].startswith("https://raw.githubusercontent.com/"))

        # 3. Verify high-frequency Web interaction icons exist on disk in local icon library
        icon_lib = REPO_ROOT / "skills" / "asset-driven-designer" / "assets" / "library" / "icon"
        for name in ("filter", "close", "x", "shopping_bag", "alert_circle", "circle_alert", "sliders"):
            p = icon_lib / f"{name}.svg"
            self.assertTrue(p.exists(), f"Missing Web interaction 24px icon: {p.name}")
            txt = p.read_text(encoding="utf-8")
            self.assertIn('viewBox="0 0 24 24"', txt)
            self.assertIn("currentColor", txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
