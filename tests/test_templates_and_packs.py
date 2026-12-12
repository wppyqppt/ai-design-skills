#!/usr/bin/env python3
"""Unit & integration tests for P03 (Registry/Query), P04 (5 new masters), P05 (Compiler/Blocks), and P06 (Remote Packs/PR CI)."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILL_ROOT = REPO_ROOT / "skills" / "asset-driven-designer"
SCRIPTS_DIR = SKILL_ROOT / "scripts"
sys.path.insert(0, str(REPO_ROOT / "packages"))
sys.path.insert(0, str(SCRIPTS_DIR))

import assemble_blocks  # noqa: E402
import build_templates  # noqa: E402
import query_templates  # noqa: E402
import sync_templates  # noqa: E402
from design_core import packs  # noqa: E402


class _FakeResp:
    def __init__(self, content: bytes, status_code: int = 200):
        self.content = content
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class TestTemplatesAndPacks(unittest.TestCase):
    def test_p03_registry_and_docs_100_percent_synced(self) -> None:
        reg = json.loads((SKILL_ROOT / "references" / "templates_registry.json").read_text(encoding="utf-8"))
        docs_reg = json.loads((REPO_ROOT / "docs" / "templates_registry.json").read_text(encoding="utf-8"))
        self.assertEqual(reg, docs_reg)
        self.assertGreaterEqual(reg["total_templates"], 16)

        src_names = {p.name for p in (SKILL_ROOT / "templates").glob("*.html")}
        docs_names = {p.name for p in (REPO_ROOT / "docs" / "templates").glob("*.html")}
        self.assertEqual(src_names, docs_names)

        # Verify P04 5 new masters + P05 compiled master are all present with slots & tags
        ids = {t["id"] for t in reg["templates"]}
        for expected in (
            "pricing_comparison_grid",
            "speaker_event_poster",
            "timeline_roadmap_master",
            "quote_editorial_card",
            "ecommerce_product_card",
            "developer_cli_launch",
        ):
            self.assertIn(expected, ids)

    def test_web_templates_survive_docs_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sync_templates.sync_templates(registry_path=root / "registry.json", docs_dir=root,
                                          templates_dir=self._copy_templates(root))
            manifest = json.loads((root / "templates/manifest.json").read_text())
            web = [t for t in manifest["templates"] if t["tag"] == "WEB"]
            self.assertGreaterEqual(len(web), 4)
            for t in web:
                self.assertFalse(t["supports_pptx"])
                self.assertTrue(t["slots"])
                self.assertIn("390x844", [v["size"] for v in t["audit_views"]])
                self.assertTrue((REPO_ROOT / t["thumbnail"]).is_file())
            self.assertTrue((root / "assets/library/illustration/food_bakery/bakery_sourdough_boule.webp").is_file())
            self.assertTrue((root / "assets/library/overlay/crt_scanlines_pixel/ovl_crt_scanline_50gray_1x1.png").is_file())

    def _copy_templates(self, root: Path) -> Path:
        import shutil
        src = root / "source"
        shutil.copytree(SKILL_ROOT / "templates", src / "templates")
        (src / "assets").symlink_to(SKILL_ROOT / "assets", target_is_directory=True)
        return src / "templates"

    def test_p03_bilingual_query_templates(self) -> None:
        r1 = query_templates.query_templates(query="SaaS 定价", ratio="16:9", top_k=3)
        self.assertGreaterEqual(r1["returned"], 1)
        self.assertEqual(r1["results"][0]["id"], "pricing_comparison_grid")

        r2 = query_templates.query_templates(query="金句访谈", ratio="1:1", top_k=3)
        self.assertGreaterEqual(r2["returned"], 1)
        self.assertEqual(r2["results"][0]["id"], "quote_editorial_card")

        r3 = query_templates.query_templates(query="论文", include_remote=True, top_k=3)
        self.assertGreaterEqual(r3["returned"], 1)
        self.assertEqual(r3["results"][0]["source"], "remote")

    def test_p05_compiler_and_16_atomic_blocks(self) -> None:
        manifest = json.loads(
            (SKILL_ROOT / "templates_src" / "blocks" / "blocks_manifest.json").read_text(encoding="utf-8")
        )
        self.assertEqual(manifest["total_blocks"], 16)
        for blk in manifest["blocks"]:
            self.assertTrue((SKILL_ROOT / "templates_src" / "blocks" / f"{blk['type']}.html").exists())

        # Compile source template to temp dir without touching repo
        with tempfile.TemporaryDirectory(prefix="ads_build_") as tmp:
            res = build_templates.build_all_templates(out_dir=Path(tmp), sync=False)
            self.assertEqual(res["status"], "PASS")
            self.assertGreaterEqual(res["compiled_count"], 1)
            compiled_html = (Path(tmp) / "developer_cli_launch.html").read_text(encoding="utf-8")
            self.assertIn("--bg-canvas", compiled_html)
            self.assertIn("window.applyBrandTokens", compiled_html)
            self.assertNotIn("@include", compiled_html)
            self.assertNotIn("@component", compiled_html)

        # Assemble both demo decks into temp dir and verify slide count
        with tempfile.TemporaryDirectory(prefix="ads_asm_") as tmp:
            for spec_name, expected_slides in [
                ("tech_launch_deck_6slides.json", 6),
                ("xiaohongshu_guide_5cards.json", 5),
            ]:
                spec = json.loads((SKILL_ROOT / "templates_src" / "examples" / spec_name).read_text(encoding="utf-8"))
                out_html = Path(tmp) / spec_name.replace(".json", ".html")
                res = assemble_blocks.assemble_deck(spec, out_path=out_html)
                self.assertEqual(res["status"], "PASS")
                self.assertEqual(res["slide_count"], expected_slides)
                text = out_html.read_text(encoding="utf-8")
                self.assertEqual(text.count('class="slide-page deck-slide'), expected_slides)

    def test_p06_remote_packs_search_pull_and_contract_validation(self) -> None:
        pack_list = packs.list_template_packs()
        self.assertEqual(pack_list["total_packs"], 5)
        self.assertGreaterEqual(pack_list["total_remote_templates"], 20)

        # Search merges local + remote
        sres = packs.search_templates(query="SaaS", top_k=10)
        sources = {r["source"] for r in sres["results"]}
        self.assertIn("local", sources)
        self.assertIn("remote", sources)

        # Contract validator: valid vs invalid (CDN + missing tokens + bad SHA)
        valid_html = (
            b"<!DOCTYPE html><html><head><style>:root{--bg-canvas:#070B14;--text-primary:#fff;--accent-primary:#38BDF8;}</style></head>"
            b"<body><script>window.applyBrandTokens=function(){};</script></body></html>"
        )
        valid_sha = hashlib.sha256(valid_html).hexdigest()
        self.assertTrue(packs.validate_template_contract(valid_html, expected_sha256=valid_sha)["valid"])
        self.assertFalse(packs.validate_template_contract(valid_html, expected_sha256="0" * 64)["valid"])

        bad_cdn_html = valid_html.replace(b"</body>", b'<script src="https://cdn.tailwindcss.com"></script></body>')
        bad_check = packs.validate_template_contract(bad_cdn_html)
        self.assertFalse(bad_check["valid"])
        self.assertTrue(any("CDN" in e for e in bad_check["errors"]))

        # Pull real pack template bytes mocked with strict SHA256 verification enabled
        real_saas_bytes = (REPO_ROOT / "packs" / "pack-saas" / "saas_feature_matrix.html").read_bytes()
        with tempfile.TemporaryDirectory(prefix="ads_pull_") as tmp:
            cache_dir = Path(tmp)
            with mock.patch("design_core.packs.requests.get", return_value=_FakeResp(real_saas_bytes)):
                pulled = packs.pull_template_or_pack("saas_feature_matrix", cache_dir=cache_dir, verify_sha256=True)
            self.assertEqual(pulled["status"], "PASS")
            self.assertEqual(pulled["pulled_count"], 1)
            self.assertTrue((cache_dir / "saas_feature_matrix.html").exists())
            self.assertTrue((cache_dir / "cached_templates_registry.json").exists())

            after = packs.search_templates(query="saas_feature_matrix", cache_dir=cache_dir, top_k=5)
            matched = [r for r in after["results"] if r["id"] == "saas_feature_matrix"]
            self.assertEqual(len(matched), 1)
            self.assertEqual(matched[0]["source"], "cached")

    def test_p06_cli_and_pr_workflow_yaml(self) -> None:
        proc = subprocess.run(
            [sys.executable, "-m", "design_core.cli", "template", "packs"],
            cwd=str(REPO_ROOT),
            env={**dict(__import__("os").environ), "PYTHONPATH": str(REPO_ROOT / "packages")},
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertEqual(data["total_packs"], 5)

        wf_path = REPO_ROOT / ".github" / "workflows" / "template-pr-check.yml"
        self.assertTrue(wf_path.exists())
        wf = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
        self.assertIn("jobs", wf)
        self.assertIn("template-matrix-audit", wf["jobs"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
