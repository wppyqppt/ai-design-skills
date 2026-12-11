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
            self.assertGreaterEqual(b["variable_count"], 96)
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
        self.assertEqual(len(res["brand_tokens"]["css_variables"]), 118)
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

    def test_layout_mode_resolution_and_slide_selector(self) -> None:
        from design_core.audit.runner import SLIDE_SELECTOR, resolve_layout_mode

        self.assertEqual(resolve_layout_mode(None, full_page=False), "poster")
        self.assertEqual(resolve_layout_mode(None, full_page=True), "web")
        self.assertEqual(resolve_layout_mode("poster", full_page=True), "poster")
        self.assertEqual(resolve_layout_mode("web", full_page=False), "web")
        with self.assertRaises(ValueError):
            resolve_layout_mode("mobile", full_page=False)

        for sel_part in (".slide-page[data-slide]", ".carousel-slide[data-slide]", "[data-slide]"):
            self.assertIn(sel_part, SLIDE_SELECTOR)
            self.assertIn(sel_part, load_js("audit.js"))

    def test_pixel_audit_stroke_filtering_svg_and_roles(self) -> None:
        import io
        import numpy as np
        from PIL import Image
        from design_core.audit.pixel import run_pixel_level_audit

        def _make_png(arr: np.ndarray) -> bytes:
            buf = io.BytesIO()
            Image.fromarray(arr.astype(np.uint8), mode="RGB").save(buf, format="PNG")
            return buf.getvalue()

        # 1. >=60px bold CJK text whose dark ink bleeds 3px outside rect into the 1-4px ring,
        # while the true canvas background (4-8px outer ring) is warm light paper #F6F3EC.
        arr = np.full((220, 420, 3), (246, 243, 236), dtype=np.uint8)
        arr[57:133, 77:323] = (28, 25, 23)  # dark ink overhanging 3px around [80..320, 60..130]
        report = {
            "warnings": [],
            "summary": {"warning_count": 0},
            "_pixel_text_samples": [
                {
                    "selector": "h1.cjk-hero",
                    "text": "粗体大号中文标题",
                    "rect": {"left": 80, "top": 60, "right": 320, "bottom": 130},
                    "fg_rgb": [28, 25, 23],
                    "font_size": 72.0,
                    "min_ratio": 3.0,
                    "already_warned": False,
                }
            ],
            "_pixel_img_samples": [],
        }
        run_pixel_level_audit(_make_png(arr), logical_w=420, logical_h=220, report=report)
        self.assertEqual(report["summary"]["pixel_contrast_checked"], 1)
        self.assertEqual(report["warnings"], [])

        # 2. Genuine low contrast (dark text on dark bg across both 1-4px and 4-8px rings) must still warn,
        # including SVG text nodes with translucent fill compositing.
        dark_arr = np.full((200, 300, 3), (15, 23, 42), dtype=np.uint8)
        dark_report = {
            "warnings": [],
            "summary": {"warning_count": 0},
            "_pixel_text_samples": [
                {
                    "selector": "text.good-svg",
                    "text": "SVG OK",
                    "rect": {"left": 40, "top": 40, "right": 140, "bottom": 64},
                    "fg_rgb": [255, 255, 255],
                    "fg_alpha": 0.9,
                    "is_svg": True,
                    "font_size": 16.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "text.bad-svg",
                    "text": "SVG LOW",
                    "rect": {"left": 40, "top": 100, "right": 140, "bottom": 124},
                    "fg_rgb": [28, 36, 54],
                    "fg_alpha": 1.0,
                    "is_svg": True,
                    "font_size": 16.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "span.riso",
                    "text": "OVERPRINT",
                    "rect": {"left": 160, "top": 40, "right": 260, "bottom": 64},
                    "fg_rgb": [15, 23, 42],
                    "riso_overprint": True,
                    "font_size": 16.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "span.stamp",
                    "text": "印章",
                    "rect": {"left": 160, "top": 100, "right": 220, "bottom": 124},
                    "fg_rgb": [15, 23, 42],
                    "audit_role": "stamp",
                    "font_size": 12.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
            ],
            "_pixel_img_samples": [],
        }
        run_pixel_level_audit(_make_png(dark_arr), logical_w=300, logical_h=200, report=dark_report)
        self.assertEqual(len(dark_report["warnings"]), 1)
        self.assertEqual(dark_report["warnings"][0]["code"], "PIXEL_LOW_CONTRAST")
        self.assertEqual(dark_report["warnings"][0]["selector"], "text.bad-svg")
        self.assertTrue(dark_report["warnings"][0]["details"].get("is_svg"))

    def test_brand_synthesis_neutral_temp_tint_dual_accent_and_low_sat(self) -> None:
        # 1. Prussian blue ink on warm cotton paper (decoupled neutral temperature)
        paper_json, paper_wcag = tokens.synthesize_brand_tokens(
            name="prussian_paper",
            base_hex="#1D3E6E",
            mode="light",
            neutral_temp="paper",
        )
        self.assertEqual(len(paper_json["css_variables"]), 118)
        self.assertTrue(all(w["pass"] for w in paper_wcag))
        self.assertIn("Baskerville", paper_json["css_variables"]["--font-display"])
        self.assertIn("Songti SC", paper_json["css_variables"]["--font-display"])
        bg_h, bg_s, _ = color.hex_to_hsl(paper_json["css_variables"]["--bg-canvas"])
        acc_h, _, _ = color.hex_to_hsl(paper_json["css_variables"]["--accent-primary"])
        self.assertTrue(25.0 <= bg_h <= 55.0 and bg_s >= 10.0, f"Expected warm paper canvas, got H={bg_h}, S={bg_s}")
        self.assertTrue(195.0 <= acc_h <= 235.0, f"Expected Prussian blue accent, got H={acc_h}")

        # 2. Neon green on pure carbon graphite substrate -> geometric sans display font
        graph_json, graph_wcag = tokens.synthesize_brand_tokens(
            name="acid_graphite",
            base_hex="#39FF14",
            mode="dark",
            neutral_temp="graphite",
        )
        self.assertTrue(all(w["pass"] for w in graph_wcag))
        self.assertEqual(graph_json["meta"]["neutral_tint"], "none")
        self.assertIn("Space Grotesk", graph_json["css_variables"]["--font-display"])
        _, g_sat, _ = color.hex_to_hsl(graph_json["css_variables"]["--bg-surface"])
        self.assertLessEqual(g_sat, 2.0)

        # 3. High-saturation green in dark mode auto-drops neutral_tint to 'low' (no deep forest green cast)
        green_json, green_wcag = tokens.synthesize_brand_tokens(
            name="acid_auto",
            base_hex="#22C55E",
            mode="dark",
        )
        self.assertTrue(all(w["pass"] for w in green_wcag))
        self.assertEqual(green_json["meta"]["neutral_tint"], "low")
        _, surf_sat, _ = color.hex_to_hsl(green_json["css_variables"]["--bg-surface"])
        self.assertLessEqual(surf_sat, 10.0)

        # 4. Dual-accent clash (moss green + signal orange) -> >=5.0:1 vs bg-canvas & bg-elevated,
        # paired --accent-secondary-soft / --accent-secondary-text, and complementary ecological --accent-tertiary
        for test_mode, test_temp in (("dark", "stone"), ("light", "paper")):
            clash_json, clash_wcag = tokens.synthesize_brand_tokens(
                name=f"gorpcore_{test_mode}",
                base_hex="#4A5D3F",
                accent_hex="#FF5500",
                mode=test_mode,
                neutral_temp=test_temp,
            )
            self.assertTrue(all(w["pass"] for w in clash_wcag), f"WCAG failed in {test_mode}: {[w for w in clash_wcag if not w['pass']]}")
            cv = clash_json["css_variables"]
            sec_h, sec_s, _ = color.hex_to_hsl(cv["--accent-secondary"])
            tert_h, _, _ = color.hex_to_hsl(cv["--accent-tertiary"])
            self.assertTrue(0.0 <= sec_h <= 40.0 and sec_s >= 55.0, f"Expected signal orange secondary accent, got H={sec_h}, S={sec_s}")
            # Verify >= 5.0:1 against BOTH bg-canvas and bg-elevated
            self.assertGreaterEqual(color.hex_contrast_ratio(cv["--accent-secondary"], cv["--bg-canvas"]), 5.0)
            self.assertGreaterEqual(color.hex_contrast_ratio(cv["--accent-secondary"], cv["--bg-elevated"]), 5.0)
            # Verify paired soft capsule & accessible text color
            self.assertIn("--accent-secondary-soft", cv)
            self.assertIn("--accent-secondary-text", cv)
            alpha = 0.14 if test_mode == "dark" else 0.10
            soft_bg = color.composite_rgba_over_hex(cv["--accent-secondary"], alpha, cv["--bg-elevated"])
            self.assertGreaterEqual(color.hex_contrast_ratio(cv["--accent-secondary-text"], soft_bg), 4.5)
            # Verify --accent-tertiary is a color-wheel ecological companion, NOT simply darkened secondary hue
            hue_delta = min((tert_h - sec_h) % 360.0, (sec_h - tert_h) % 360.0)
            self.assertGreaterEqual(hue_delta, 60.0, f"Expected complementary tertiary hue distinct from secondary, got delta={hue_delta}")
            self.assertGreaterEqual(color.hex_contrast_ratio(cv["--accent-tertiary"], cv["--bg-surface"]), 4.5)

        # 5. Low-saturation (<20%) stone/monochrome protection (must NOT boost saturation into corporate blue)
        stone_json, stone_wcag = tokens.synthesize_brand_tokens(
            name="monolith_stone",
            base_hex="#78716C",
            mode="light",
        )
        self.assertTrue(all(w["pass"] for w in stone_wcag))
        self.assertTrue(stone_json["meta"]["low_saturation_protected"])
        for stop in ("100", "200", "300", "400", "500", "600", "700", "800", "900"):
            _, p_sat, _ = color.hex_to_hsl(stone_json["css_variables"][f"--primary-{stop}"])
            self.assertLessEqual(p_sat, 20.5, f"--primary-{stop} saturation boosted unexpectedly: {p_sat}")

    def test_wechat_upgrades_themes_prefix_cta_preview_and_smart_truncate(self) -> None:
        from design_core import launch_kit, wechat_article

        # 1. _smart_truncate must never cut through the middle of a year
        tr = launch_kit._smart_truncate("回望中国现代书籍装帧设计从1980年到2026年的工艺流变", 21)
        self.assertLessEqual(len(tr), 21)
        self.assertFalse(tr.endswith("20"), f"Truncated mid-year: {tr!r}")
        self.assertFalse(tr.endswith("202"), f"Truncated mid-year: {tr!r}")

        # 2. New themes (stone_monograph & night_darkroom), Roman/Chinese H2 prefix suppression, neutral/custom CTA
        md = (
            "# 东亚建筑专著与暗房影像\n\n"
            "这是关于石材纹理、暖纸排版与暗房胶片色调的长文导语测试。\n\n"
            "## I. 序言：石材的沉默\n\n正文一。\n\n"
            "## 一、暖纸与墨色的层次\n\n正文二。\n\n"
            "## 延伸阅读\n\n正文三。\n"
        )
        res_stone = wechat_article.markdown_to_wechat_inline_html(md, theme="stone_monograph")
        html_stone = res_stone["inline_html"]
        self.assertNotIn("<style", html_stone.lower())
        self.assertNotIn("var(--", html_stone)
        self.assertNotIn("转发给正在做视觉/效率自动化的朋友", html_stone)
        self.assertIn("I. 序言：石材的沉默", html_stone)
        self.assertIn("一、暖纸与墨色的层次", html_stone)
        # Only "## 延伸阅读" should receive the auto "01" capsule, not Roman/Chinese-prefixed H2s
        self.assertEqual(html_stone.count(">01</span>"), 1)
        self.assertNotIn(">02</span>", html_stone)

        res_dark = wechat_article.markdown_to_wechat_inline_html(
            md,
            theme="night_darkroom",
            cta_text="欢迎留言交流你的暗房冲印配方。",
        )
        self.assertIn("#121315", res_dark["inline_html"])
        self.assertIn("欢迎留言交流你的暗房冲印配方。", res_dark["inline_html"])

        # 3. Interactive preview shell contains toolbar, theme switcher, ClipboardItem copy, and 1:1 crop guide toggle
        preview = wechat_article._wrap_mobile_preview_page(
            html_stone,
            "东亚建筑专著",
            bg_color=res_stone["palette"]["page_bg"],
            active_theme="stone_monograph",
            theme_variants={
                "stone_monograph": {
                    "name": wechat_article.WECHAT_THEMES["stone_monograph"]["name"],
                    "page_bg": res_stone["palette"]["page_bg"],
                    "accent": res_stone["palette"]["accent"],
                    "inline_html": html_stone,
                },
                "night_darkroom": {
                    "name": wechat_article.WECHAT_THEMES["night_darkroom"]["name"],
                    "page_bg": res_dark["palette"]["page_bg"],
                    "accent": res_dark["palette"]["accent"],
                    "inline_html": res_dark["inline_html"],
                },
            },
        )
        for token in ("wechatPreviewToolbar", "themeSwitcher", "stone_monograph", "night_darkroom", "ClipboardItem", "copyRichHtmlBtn", "toggleCropGuideBtn", "cropGuide1x1"):
            self.assertIn(token, preview)

    def test_pixel_audit_compact_1x_adaptive_sampling_and_cad_exemption_markers(self) -> None:
        import io
        import numpy as np
        from PIL import Image
        from design_core.audit.pixel import run_pixel_level_audit

        audit_js = load_js("audit.js")
        for marker in ("getBBox", "frame-tick", "crop-mark"):
            self.assertIn(marker, audit_js)

        def _make_png(arr: np.ndarray) -> bytes:
            buf = io.BytesIO()
            Image.fromarray(arr.astype(np.uint8), mode="RGB").save(buf, format="PNG")
            return buf.getvalue()

        # Simulate a 960x540 @1x shrunk SVG infographic: bright white outer canvas with two compact
        # dark node boxes (only 3px padding around 10px labels). A 6-8px ring would bleed into white canvas.
        arr = np.full((540, 960, 3), (255, 255, 255), dtype=np.uint8)
        # Node 1: good white text (#F8FAFC) inside compact dark box [97..113, 97..163] with 1px inner AA & edge noise
        arr[97:113, 97:163] = (15, 23, 42)
        arr[99:111, 99:161] = (248, 250, 252)  # text + 1px AA bleed right on box border
        arr[98:99, 100:115] = (220, 226, 234)  # 1px hairline border noise along a short segment
        # Node 2: genuinely low-contrast dark text (#1E293B) inside dark box [200..220, 97..163]
        arr[197:213, 97:163] = (15, 23, 42)

        report = {
            "viewport": {"width": 960, "height": 540, "device_scale_factor": 1.0},
            "warnings": [],
            "summary": {"warning_count": 0},
            "_pixel_text_samples": [
                {
                    "selector": "text.compact-good",
                    "text": "NODE-01",
                    "rect": {"left": 100, "top": 100, "right": 160, "bottom": 110},
                    "fg_rgb": [248, 250, 252],
                    "font_size": 10.0,
                    "is_svg": True,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "text.compact-bad",
                    "text": "LOW-02",
                    "rect": {"left": 100, "top": 200, "right": 160, "bottom": 210},
                    "fg_rgb": [30, 41, 59],
                    "font_size": 10.0,
                    "is_svg": True,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
            ],
            "_pixel_img_samples": [],
        }
        run_pixel_level_audit(_make_png(arr), logical_w=960, logical_h=540, report=report)
        self.assertEqual(report["summary"]["pixel_contrast_checked"], 2)
        self.assertEqual(len(report["warnings"]), 1)
        self.assertEqual(report["warnings"][0]["code"], "PIXEL_LOW_CONTRAST")
        self.assertEqual(report["warnings"][0]["selector"], "text.compact-bad")

    def test_anti_patterns_ap21_and_new_light_templates_in_manifest(self) -> None:
        ap_txt = (REPO_ROOT / "skills/asset-driven-designer/references/anti_patterns.md").read_text(encoding="utf-8")
        self.assertIn("AP-21", ap_txt)
        self.assertIn("CTA", ap_txt)

        manifest = registry.load_template_manifest()
        ids = {t["id"] for t in manifest["templates"]}
        self.assertIn("science_dual_axis_infographic", ids)
        self.assertIn("cad_swimlane_architecture", ids)

    def test_render_motion_sfx_cues_normalization_and_rgb_determinism(self) -> None:
        import hashlib
        import io
        import numpy as np
        from PIL import Image
        from PIL.PngImagePlugin import PngInfo

        scripts_dir = str(REPO_ROOT / "skills/asset-driven-designer/scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import render_motion  # noqa: E402

        # 1. Canonical `t` and legacy alias `time` both normalize to sorted canonical `t`
        cues = render_motion.normalize_sfx_cues([
            {"time": 3.4, "type": "warm_sub_resolve"},
            {"t": 0.0, "type": "soft_riser_in"},
            {"time": 1.65, "type": "air_whoosh_clean"},
        ])
        self.assertEqual([c["t"] for c in cues], [0.0, 1.65, 3.4])
        self.assertEqual([c["type"] for c in cues], ["soft_riser_in", "air_whoosh_clean", "warm_sub_resolve"])

        # 2. Missing both `t` and `time` raises clear ValueError (never raw KeyError)
        with self.assertRaises(ValueError) as ctx_missing:
            render_motion.normalize_sfx_cues([{"type": "subtle_tick"}])
        self.assertIn("'t'", str(ctx_missing.exception))
        self.assertIn("'time'", str(ctx_missing.exception))

        # 3. Non-numeric timestamp raises clear ValueError
        with self.assertRaises(ValueError) as ctx_bad:
            render_motion.normalize_sfx_cues([{"time": "not-a-number", "type": "subtle_tick"}])
        self.assertIn("numeric", str(ctx_bad.exception))

        # 4. RGB-byte determinism hash ignores PNG metadata & compression differences
        arr = np.zeros((64, 64, 3), dtype=np.uint8)
        arr[8:56, 8:56] = (56, 189, 248)
        im = Image.fromarray(arr, mode="RGB")

        meta_a = PngInfo()
        meta_a.add_text("Creation Time", "2026-01-01T00:00:00Z")
        buf_a = io.BytesIO()
        im.save(buf_a, format="PNG", pnginfo=meta_a, compress_level=1)
        bytes_a = buf_a.getvalue()

        meta_b = PngInfo()
        meta_b.add_text("Creation Time", "2026-12-07T23:59:59Z")
        buf_b = io.BytesIO()
        im.save(buf_b, format="PNG", pnginfo=meta_b, compress_level=9)
        bytes_b = buf_b.getvalue()

        # Confirm raw PNG bytes truly differ so this test actually exercises RGB decoding
        self.assertNotEqual(hashlib.sha256(bytes_a).hexdigest(), hashlib.sha256(bytes_b).hexdigest())

        det_same = render_motion.compare_frame_determinism(bytes_a, bytes_b)
        self.assertTrue(det_same["passed"])
        self.assertTrue(det_same["exact_sha256_match"])
        self.assertEqual(det_same["mean_abs_pixel_diff"], 0.0)
        self.assertEqual(det_same["hash_basis"], "decoded_rgb_bytes")

        # 5. Any actual pixel change yields exact_sha256_match == False
        arr_diff = arr.copy()
        arr_diff[10, 10] = (255, 0, 0)
        buf_c = io.BytesIO()
        Image.fromarray(arr_diff, mode="RGB").save(buf_c, format="PNG")
        det_diff = render_motion.compare_frame_determinism(bytes_a, buf_c.getvalue())
        self.assertFalse(det_diff["exact_sha256_match"])
        self.assertGreater(det_diff["mean_abs_pixel_diff"], 0.0)

    def test_code_motion_skill_schema_and_audit_js_motion_guards(self) -> None:
        skill_md = (REPO_ROOT / "skills/code-motion-director/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("window.TIMELINE_SPEC", skill_md)
        for field in ('"duration"', '"fps"', '"shots"', '"holds"', '"subtitles"', '"sfx_cues"'):
            self.assertIn(field, skill_md, f"SKILL.md missing TIMELINE_SPEC schema field {field}")
        self.assertIn('data-audit-role="player-controls"', skill_md)

        audit_js = load_js("audit.js")
        self.assertIn("computeClippedVisibleRect", audit_js)
        self.assertIn("player-controls", audit_js)

    def test_brand_vivid_accent_secondary_fill_and_motion_manifest(self) -> None:
        # 1. Light mode with Pop Yellow #EAB308: text-safe --accent-secondary is darkened,
        # while --accent-secondary-fill preserves vivid #EAB308 with #100F0C dark ink.
        pop_brand, pop_wcag = tokens.synthesize_brand_tokens(
            name="bauhaus_pop",
            base_hex="#1D4ED8",
            mode="light",
            neutral_temp="paper",
            accent_hex="#EAB308",
        )
        pop_vars = pop_brand["css_variables"]
        self.assertEqual(pop_vars["--accent-secondary-fill"], "#EAB308")
        self.assertEqual(pop_vars["--text-on-accent-secondary-fill"], "#100F0C")
        self.assertNotEqual(pop_vars["--accent-secondary"], "#EAB308")
        self.assertGreaterEqual(color.hex_contrast_ratio(pop_vars["--accent-secondary"], pop_vars["--bg-canvas"]), 5.0)
        self.assertGreaterEqual(
            color.hex_contrast_ratio(pop_vars["--text-on-accent-secondary-fill"], pop_vars["--accent-secondary-fill"]),
            9.0,
        )
        self.assertTrue(all(r["pass"] for r in pop_wcag), f"WCAG failures: {pop_wcag}")

        # 2. Dark vivid fill (Cobalt Blue #1D4ED8) picks crisp white foreground ink
        cobalt_brand, cobalt_wcag = tokens.synthesize_brand_tokens(
            name="bauhaus_cobalt",
            base_hex="#DC2626",
            mode="light",
            neutral_temp="paper",
            accent_hex="#1D4ED8",
        )
        cobalt_vars = cobalt_brand["css_variables"]
        self.assertEqual(cobalt_vars["--accent-secondary-fill"], "#1D4ED8")
        self.assertEqual(cobalt_vars["--text-on-accent-secondary-fill"], "#FFFFFF")
        self.assertTrue(all(r["pass"] for r in cobalt_wcag), f"WCAG failures: {cobalt_wcag}")

        # 3. Manifest includes new motion_canvas_camera_master and 9:16 motion_vertical_shorts
        manifest = registry.load_template_manifest()
        by_id = {t["id"]: t for t in manifest["templates"]}
        self.assertIn("motion_canvas_camera_master", by_id)
        self.assertTrue(by_id["motion_canvas_camera_master"]["supports_motion"])
        self.assertEqual(by_id["motion_vertical_shorts"]["width"], 1080)
        self.assertEqual(by_id["motion_vertical_shorts"]["height"], 1920)

    def test_pixel_audit_skips_low_effective_opacity_and_style_exemptions_documented(self) -> None:
        import io
        import numpy as np
        from PIL import Image
        from design_core.audit.pixel import run_pixel_level_audit

        arr = np.full((240, 400, 3), (15, 23, 42), dtype=np.uint8)
        buf = io.BytesIO()
        Image.fromarray(arr, mode="RGB").save(buf, format="PNG")
        png_bytes = buf.getvalue()

        report = {
            "viewport": {"device_scale_factor": 1.0},
            "warnings": [],
            "summary": {"warning_count": 0},
            "_pixel_text_samples": [
                {
                    "selector": "div.toast > span",
                    "text": "Hidden toast",
                    "rect": {"left": 40, "top": 40, "right": 180, "bottom": 64},
                    "fg_rgb": [15, 23, 42],
                    "effective_opacity": 0.0,
                    "font_size": 14.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "g.inactive > text",
                    "text": "Inactive SVG layer",
                    "rect": {"left": 40, "top": 90, "right": 180, "bottom": 114},
                    "fg_rgb": [15, 23, 42],
                    "effective_opacity": 0.04,
                    "is_svg": True,
                    "font_size": 14.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "p.real-low",
                    "text": "Visible low contrast",
                    "rect": {"left": 40, "top": 150, "right": 200, "bottom": 174},
                    "fg_rgb": [24, 34, 52],
                    "effective_opacity": 1.0,
                    "font_size": 14.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
            ],
            "_pixel_img_samples": [],
        }
        run_pixel_level_audit(png_bytes, logical_w=400, logical_h=240, report=report)
        self.assertEqual(report["summary"]["pixel_contrast_checked"], 1)
        self.assertEqual(len(report["warnings"]), 1)
        self.assertEqual(report["warnings"][0]["selector"], "p.real-low")

        # Verify AP-16, AP-17, AP-18 style anchor exemptions in both reference docs & audit.js
        ap_txt = (REPO_ROOT / "skills/asset-driven-designer/references/anti_patterns.md").read_text(encoding="utf-8")
        rui_txt = (REPO_ROOT / "skills/asset-driven-designer/references/refactoring_ui_rules.md").read_text(encoding="utf-8")
        for doc_txt in (ap_txt, rui_txt):
            self.assertIn("neo-brutalism", doc_txt)
            self.assertIn("+0.02em", doc_txt)
            self.assertIn("+0.06em", doc_txt)
            self.assertIn("-0.025em", doc_txt)
            self.assertIn("Design System", doc_txt)
            self.assertIn("AP-16", doc_txt)
            self.assertIn("AP-18", doc_txt)

        audit_js = load_js("audit.js")
        self.assertIn("getEffectiveVisibility", audit_js)
        self.assertIn("component-sandbox", audit_js)

    def test_brand_font_style_pinned_bg_ink_monochrome_and_neo_brutalism(self) -> None:
        # 1. --font-style locks display font stack across paper/stone and day/night dual modes
        day_brand, day_wcag = tokens.synthesize_brand_tokens(
            name="celadon_day",
            base_hex="#2F6F66",
            mode="light",
            neutral_temp="paper",
            bg_hex="#F6F3EC",
            ink_hex="#222726",
            font_style="serif",
        )
        night_brand, night_wcag = tokens.synthesize_brand_tokens(
            name="celadon_night",
            base_hex="#2F6F66",
            mode="dark",
            neutral_temp="graphite",
            font_style="serif",
        )
        self.assertEqual(day_brand["css_variables"]["--bg-canvas"], "#F6F3EC")
        self.assertEqual(day_brand["css_variables"]["--text-primary"], "#222726")
        self.assertEqual(
            day_brand["css_variables"]["--font-display"],
            night_brand["css_variables"]["--font-display"],
        )
        self.assertTrue(all(r["pass"] for r in day_wcag))
        self.assertTrue(all(r["pass"] for r in night_wcag))

        braun_sans, _ = tokens.synthesize_brand_tokens(
            name="braun_paper_sans",
            base_hex="#EA580C",
            mode="light",
            neutral_temp="paper",
            font_style="sans",
        )
        self.assertIn("Space Grotesk", braun_sans["css_variables"]["--font-display"])

        mono_font_brand, _ = tokens.synthesize_brand_tokens(
            name="cad_mono",
            base_hex="#38BDF8",
            mode="dark",
            font_style="mono",
        )
        self.assertIn("JetBrains Mono", mono_font_brand["css_variables"]["--font-display"])

        # 2. --monochrome suppresses clashing complementary hue on dark luxury champagne gold
        lux_brand, lux_wcag = tokens.synthesize_brand_tokens(
            name="champagne_lux",
            base_hex="#C8A96A",
            mode="dark",
            monochrome=True,
            font_style="serif",
        )
        lux_vars = lux_brand["css_variables"]
        h_pri, _, _ = color.hex_to_hsl(lux_vars["--accent-primary"])
        h_sec, s_sec, _ = color.hex_to_hsl(lux_vars["--accent-secondary"])
        h_ter, s_ter, _ = color.hex_to_hsl(lux_vars["--accent-tertiary"])
        hue_diff_sec = abs(((h_sec - h_pri + 540.0) % 360.0) - 180.0)
        hue_diff_ter = abs(((h_ter - h_pri + 540.0) % 360.0) - 180.0)
        self.assertLessEqual(hue_diff_sec, 15.0)
        self.assertLessEqual(hue_diff_ter, 15.0)
        self.assertLessEqual(s_sec, 55.0)
        self.assertLessEqual(s_ter, 45.0)
        self.assertTrue(all(r["pass"] for r in lux_wcag))

        # 3. --style neo-brutalism emits pure-black heavy borders & zero-blur offset shadows (3px / 5px / 8px)
        brutal_brand, brutal_wcag = tokens.synthesize_brand_tokens(
            name="riot_brutal",
            base_hex="#1D4ED8",
            accent_hex="#EAB308",
            mode="light",
            neutral_temp="paper",
            style="neo-brutalism",
        )
        bv = brutal_brand["css_variables"]
        self.assertEqual(bv["--border-subtle"], "#000000")
        self.assertEqual(bv["--border-card"], "2px solid #000000")
        self.assertEqual(bv["--border-heavy"], "3px solid #000000")
        self.assertEqual(bv["--elevation-1"], "3px 3px 0 #000000")
        self.assertEqual(bv["--elevation-3"], "5px 5px 0 #000000")
        self.assertEqual(bv["--elevation-4"], "8px 8px 0 #000000")
        self.assertIn("Space Grotesk", bv["--font-display"])
        self.assertTrue(all(r["pass"] for r in brutal_wcag))

        # 4. New templates registered in manifest.json
        manifest = registry.load_template_manifest()
        ids = {t["id"] for t in manifest["templates"]}
        self.assertIn("poster_luxury_monograph", ids)
        self.assertIn("brand_spec_living_doc", ids)

    def test_web_audit_full_page_pixel_coords_click_selectors_ap10_ap18_and_cli_version(self) -> None:
        import io
        import re
        import numpy as np
        from PIL import Image
        import design_core
        from design_core import cli
        from design_core.audit.pixel import run_pixel_level_audit
        from design_core.audit.runner import parse_click_selectors

        # 1. parse_click_selectors helper
        self.assertEqual(parse_click_selectors("#cartBtn, .risk-drawer , #modal"), ["#cartBtn", ".risk-drawer", "#modal"])
        self.assertEqual(parse_click_selectors(None), [])

        # 2. Full-page pixel audit samples elements far below the first viewport fold (y=1600 on 400x2000 PNG)
        arr = np.full((2000, 400, 3), (15, 23, 42), dtype=np.uint8)
        buf = io.BytesIO()
        Image.fromarray(arr, mode="RGB").save(buf, format="PNG")
        rep = {
            "viewport": {"full_page": True, "device_scale_factor": 1.0},
            "warnings": [],
            "summary": {"warning_count": 0},
            "_pixel_text_samples": [
                {
                    "selector": "section.footer text.below-fold-good",
                    "text": "Below Fold Good",
                    "rect": {"left": 40, "top": 1500, "right": 220, "bottom": 1524},
                    "fg_rgb": [248, 250, 252],
                    "is_svg": True,
                    "font_size": 16.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
                {
                    "selector": "section.footer text.below-fold-bad",
                    "text": "Below Fold Low Contrast",
                    "rect": {"left": 40, "top": 1650, "right": 240, "bottom": 1674},
                    "fg_rgb": [24, 34, 52],
                    "is_svg": True,
                    "font_size": 16.0,
                    "min_ratio": 4.5,
                    "already_warned": False,
                },
            ],
            "_pixel_img_samples": [],
        }
        run_pixel_level_audit(buf.getvalue(), logical_w=400, logical_h=2000, report=rep)
        self.assertEqual(rep["summary"]["pixel_contrast_checked"], 2)
        self.assertEqual(len(rep["warnings"]), 1)
        self.assertEqual(rep["warnings"][0]["selector"], "section.footer text.below-fold-bad")

        # 3. AP-10 & AP-18 rules documented in anti_patterns.md and enforced in audit.js
        ap_txt = (REPO_ROOT / "skills/asset-driven-designer/references/anti_patterns.md").read_text(encoding="utf-8")
        for marker in ("data-brand-mark", "data-multicolor", 'shape-rendering="crispEdges"', "--layout-mode web", "<header>", "<main>"):
            self.assertIn(marker, ap_txt)

        audit_js = load_js("audit.js")
        for marker in ("isFullPageWeb", "getPinnedLayerInfo", "isBrandOrMulticolorSvg", "headerNavCtas", "mainHeroCtas"):
            self.assertIn(marker, audit_js)

        # 4. CLI --help version matches README.md and design_core.__version__
        readme_txt = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
        m_ver = re.search(r"Version:\s*(\d+\.\d+\.\d+)", readme_txt)
        self.assertIsNotNone(m_ver, "README.md missing Version badge")
        readme_ver = m_ver.group(1)
        self.assertEqual(design_core.__version__, readme_ver)
        self.assertIn(f"v{readme_ver}", cli.HELP_TEXT)

    def test_brand_status_tokens_palette_extra_and_new_style_anchors(self) -> None:
        # 1. Default semantic status tokens calibrated against pinned --bg-hex in both light & dark modes
        for mode, bg_hx in (("light", "#FFFBF0"), ("dark", "#0E1117")):
            b_json, wcag = tokens.synthesize_brand_tokens(
                name=f"fintech_{mode}",
                base_hex="#1D4ED8",
                mode=mode,
                bg_hex=bg_hx,
                palette_extra="#F59E0B,#10B981,#EC4899,#3B82F6",
            )
            cv = b_json["css_variables"]
            self.assertEqual(cv["--bg-canvas"], bg_hx)
            for st in ("success", "warning", "danger", "info"):
                for suffix in ("", "-surface", "-border", "-text"):
                    self.assertIn(f"--status-{st}{suffix}", cv)
                self.assertGreaterEqual(color.hex_contrast_ratio(cv[f"--status-{st}"], bg_hx), 4.5)

            for idx in (3, 4, 5, 6):
                for key in (
                    f"--accent-{idx}",
                    f"--accent-{idx}-surface",
                    f"--accent-{idx}-border",
                    f"--accent-{idx}-text",
                    f"--accent-{idx}-fill",
                    f"--text-on-accent-{idx}-fill",
                ):
                    self.assertIn(key, cv)
                self.assertGreaterEqual(color.hex_contrast_ratio(cv[f"--accent-{idx}"], bg_hx), 4.5)
                self.assertGreaterEqual(
                    color.hex_contrast_ratio(cv[f"--text-on-accent-{idx}-fill"], cv[f"--accent-{idx}-fill"]),
                    4.5,
                )
            self.assertTrue(all(r["pass"] for r in wcag), f"WCAG failures ({mode}): {[r for r in wcag if not r['pass']]}")

        # 2. style_anchors.md includes storybook-playful & retro-pixel-os
        sa_txt = (REPO_ROOT / "skills/asset-driven-designer/references/style_anchors.md").read_text(encoding="utf-8")
        self.assertIn("storybook-playful", sa_txt)
        self.assertIn("retro-pixel-os", sa_txt)

    def test_launch_engine_bilingual_website_and_action_yaml(self) -> None:
        from unittest.mock import patch
        import yaml
        from design_core import launch_kit

        # 1. Verify --lang en prefers README_EN.md and produces zero CJK in architecture/social copy
        en_raw = launch_kit.extract_project_brief(str(REPO_ROOT), lang="en")
        self.assertEqual(en_raw["lang"], "en")
        self.assertFalse(en_raw["tagline"].lower().startswith(("npx ", "expand:")))
        en_enriched = launch_kit.enrich_brief_with_llm(en_raw, provider="smart-local")
        self.assertIn("Product Hunt Tagline", en_enriched["social_post"])
        self.assertIn("Show HN:", en_enriched["social_post"])

        # 2. Verify non-GitHub product website URL extraction (mocked HTTP)
        sample_html = (
            '<!doctype html><html><head>'
            '<title>ShipFast Engine — Automated Launch Assets</title>'
            '<meta name="description" content="Turn any landing page into Product Hunt slides, OG cards, and PPTX decks.">'
            '<meta name="theme-color" content="#0D9488">'
            '</head><body><h1>ShipFast Engine</h1>'
            '<h2>Instant Gallery</h2><p>Generates 1270x760 Product Hunt slides with zero overflow.</p>'
            '<h2>Editable PPTX</h2><p>Exports native slides ready for investor pitches.</p>'
            '</body></html>'
        )

        class _FakeResp:
            status_code = 200
            text = sample_html
            def raise_for_status(self):
                pass

        with patch("design_core.launch_kit.requests.get", return_value=_FakeResp()):
            web_brief = launch_kit.extract_project_brief("https://shipfast.example.com", lang="en")
        self.assertEqual(web_brief["display_title"], "ShipFast Engine")
        self.assertEqual(web_brief["detected_theme_color"], "#0D9488")
        self.assertIn("Product Hunt", web_brief["tagline"])
        self.assertGreaterEqual(len(web_brief["features"]), 3)

        # 3. Verify reusable GitHub Action action.yml & Dockerfile exist and parse cleanly
        action_path = REPO_ROOT / "action.yml"
        self.assertTrue(action_path.exists())
        action_cfg = yaml.safe_load(action_path.read_text(encoding="utf-8"))
        self.assertEqual(action_cfg["runs"]["using"], "composite")
        for inp in ("source", "lang", "hex", "with_video", "with_ph", "with_changelog", "upload_to_release"):
            self.assertIn(inp, action_cfg["inputs"])
        self.assertTrue((REPO_ROOT / "Dockerfile").exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
