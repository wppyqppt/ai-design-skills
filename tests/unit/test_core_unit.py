#!/usr/bin/env python3
"""Fast (<1s) pure-Python unit tests for `design_core` v2.0 (zero Chromium/FFmpeg required)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "packages"))

from design_core import api, color, plugins, registry, tokens  # noqa: E402
from design_core.js import load_js  # noqa: E402


class TestDesignCoreUnit(unittest.TestCase):
    def test_color_math_and_wcag(self) -> None:
        self.assertEqual(color.parse_hex("#0F172A"), (15, 23, 42))
        self.assertEqual(color.parse_hex("#fff"), (255, 255, 255))
        self.assertEqual(color.rgb_to_hex((56, 189, 248)), "#38BDF8")
        self.assertAlmostEqual(color.wcag_contrast_ratio((255, 255, 255), (0, 0, 0)), 21.0, places=1)
        self.assertAlmostEqual(color.wcag_contrast_ratio((100, 100, 100), (100, 100, 100)), 1.0, places=3)
        self.assertAlmostEqual(color.delta_e_lab((56, 189, 248), (56, 189, 248)), 0.0, places=4)
        self.assertGreater(color.delta_e_lab((255, 0, 0), (0, 255, 0)), 60.0)
        h, s, l = color.rgb_to_hsl((56, 189, 248))
        self.assertTrue(190 <= h <= 205 and s > 0.8 and 0.5 <= l <= 0.7)

    def test_tokens_and_size_parsing(self) -> None:
        self.assertEqual(tokens.parse_size("1920x1080"), (1920, 1080))
        self.assertEqual(tokens.parse_size("1200×630"), (1200, 630))
        with self.assertRaises(ValueError):
            tokens.parse_size("invalid")

        brands = tokens.list_brands()
        self.assertGreaterEqual(len(brands), 3)
        for b in brands:
            self.assertEqual(b["variable_count"], 96)
            loaded = tokens.load_brand_tokens(b["id"])
            self.assertIn("--bg-canvas", loaded["css_variables"])

    def test_template_manifest_ssot(self) -> None:
        manifest = registry.load_template_manifest()
        all_tpls = manifest["templates"]
        self.assertGreaterEqual(len(all_tpls), 10)
        for t in all_tpls:
            self.assertTrue(Path(t["path"]).exists(), f"Missing template on disk: {t['path']}")
        static_tpls = registry.list_templates(category="static")
        motion_tpls = registry.list_templates(category="motion")
        self.assertGreaterEqual(len(static_tpls), 9)
        self.assertGreaterEqual(len(motion_tpls), 1)
        self.assertEqual(registry.get_template("og_card_master")["width"], 1200)

    def test_bundled_js_engines_loaded(self) -> None:
        for fname in ("audit.js", "autofix.js", "extract_pptx.js"):
            src = load_js(fname)
            self.assertGreater(len(src), 500)

    def test_plugin_registry_lifecycle(self) -> None:
        @plugins.register_audit_rule("unit_dummy_rule")
        def _dummy_rule(report, png_bytes, width, height):
            return [{"code": "CUSTOM_WARN", "severity": "warning", "message": "hello plugin"}]

        try:
            self.assertIn("unit_dummy_rule", plugins.summary()["audit_rules"])
            fake_report = {"status": "PASS", "errors": [], "warnings": [], "summary": {"error_count": 0, "warning_count": 0}}
            plugins.run_audit_rules(fake_report, b"", 1280, 720)
            self.assertEqual(fake_report["summary"]["warning_count"], 1)
            self.assertEqual(fake_report["warnings"][0]["code"], "CUSTOM_WARN")
            self.assertEqual(fake_report["status"], "PASS")
        finally:
            plugins.unregister_audit_rule("unit_dummy_rule")
        self.assertNotIn("unit_dummy_rule", plugins.summary()["audit_rules"])

    def test_in_process_srt_sync(self) -> None:
        srt = (
            "1\n00:00:00,100 --> 00:00:01,800\n第一镜开场。\n\n"
            "2\n00:00:02,300 --> 00:00:04,000\n第二镜数据。\n\n"
            "3\n00:00:04,500 --> 00:00:06,200\n第三镜总结。\n"
        )
        spec = api.sync_srt_timeline(srt, fps=30, shots=3)
        self.assertEqual(len(spec["shots"]), 3)
        self.assertGreaterEqual(len(spec["sfx_cues"]), 2)

    def test_copilot_routing_brand_and_smart_local_slots(self) -> None:
        from design_core import copilot

        hx, mode, _ = copilot.infer_brand_intent("帮我做一张 AI 代码评审工具的 3 档定价页，深祖母绿暗黑风")
        self.assertEqual(hx, "#0D9488")
        self.assertEqual(mode, "dark")

        res = copilot.run_design_copilot(
            prompt="帮我做一张 AI 代码评审工具的 3 档定价页，深祖母绿暗黑风",
            provider="smart-local",
        )
        self.assertEqual(res["status"], "PASS")
        self.assertEqual(res["template"], "pricing_comparison_grid.html")
        self.assertEqual(res["brand_hex"], "#0D9488")
        self.assertEqual(len(res["brand_tokens"]["css_variables"]), 96)
        self.assertGreaterEqual(res["slot_count"], 2)
        self.assertNotIn("做一张", res["slots"].get("headline", ""))

        # Style-only edit on current page preserves existing copy (empty slot overrides)
        res_keep = copilot.run_design_copilot(
            prompt="把当前页改成黑金奢华主题，主色 #D97706",
            current_template="og_card_master.html",
            provider="smart-local",
        )
        self.assertEqual(res_keep["template"], "og_card_master.html")
        self.assertEqual(res_keep["brand_hex"], "#D97706")
        self.assertEqual(res_keep["slot_count"], 0)

    def test_launch_kit_brief_extraction(self) -> None:
        from design_core import launch_kit

        brief = launch_kit.extract_project_brief(str(REPO_ROOT))
        self.assertEqual(brief["name"], "ai-design-skills")
        self.assertTrue(brief["version"].startswith("v2."))
        self.assertGreaterEqual(len(brief["features"]), 3)
        self.assertIn("Python", brief["tech_stack"])
        self.assertTrue(brief["install_cmd"])
        self.assertTrue(brief["repo_url"].startswith("https://github.com/"))
        # Ensure smart truncation never leaves an unclosed parenthesis in titles
        for feat in brief["features"]:
            self.assertEqual(feat["title"].count("（"), feat["title"].count("）"))

        # Verify raw_readme extraction, 9-node architecture enrichment & semantic Hero asset selection
        custom_md = (
            "# RustFlow CLI\n\n"
            "Ultra-fast local build & deployment orchestrator for Rust microservices.\n\n"
            "- Zero-Config Pipelines: Automatically discovers Cargo workspaces and runs parallel checks.\n"
            "- Live Flamegraph Profiler: Captures CPU and memory bottlenecks in under 10ms.\n"
            "- Atomic Rollbacks: Snapshots every deployment artifact for instant recovery.\n\n"
            "```bash\ncargo install rustflow-cli\n```\n"
        )
        raw_brief = launch_kit.extract_project_brief("rustflow-cli", raw_readme=custom_md)
        self.assertEqual(raw_brief["display_title"], "RustFlow CLI")
        self.assertIn("Rust", raw_brief["tech_stack"])
        enriched = launch_kit.enrich_brief_with_llm(raw_brief, provider="smart-local")
        self.assertEqual(enriched["enrichment_engine"], "smart-local")
        for lk in ("lane_1", "lane_2", "lane_3"):
            self.assertEqual(len(enriched["architecture"][lk]["nodes"]), 3)
            for node in enriched["architecture"][lk]["nodes"]:
                self.assertTrue(node["title"])
                self.assertTrue(node["proto"])
                self.assertTrue(node["desc"])
        heroes_dark = launch_kit.select_hero_assets(enriched, theme_mode="dark")
        heroes_light = launch_kit.select_hero_assets(enriched, theme_mode="light")
        self.assertNotEqual(heroes_dark["landscape"], heroes_light["landscape"])
        self.assertTrue(heroes_dark["portrait"].startswith("bg/"))

    def test_wechat_inline_html_generation(self) -> None:
        from design_core import wechat_article

        md = (
            "# 公众号测试文章\n\n"
            "这是测试摘要段落，验证行内样式烘焙。\n\n"
            "> [!TIP]\n> 重点提示：不含外部 style 标签。\n\n"
            "## 核心功能\n\n"
            "- **自动换行**：支持 `inline code` 与 ==高亮==。\n\n"
            "| 列A | 列B |\n| --- | --- |\n| 值1 | 值2 |\n"
        )
        res = wechat_article.markdown_to_wechat_inline_html(md, theme="editorial_serif", hex_color="#0D9488")
        html = res["inline_html"]
        self.assertNotIn("<style", html.lower())
        self.assertNotIn("var(--", html)
        self.assertIn("style=", html)
        self.assertIn("公众号测试文章", html)
        self.assertIn("01", html)
        self.assertIn("<table", html)
        self.assertGreaterEqual(res["meta"]["char_count"], 20)


if __name__ == "__main__":
    unittest.main(verbosity=2)
