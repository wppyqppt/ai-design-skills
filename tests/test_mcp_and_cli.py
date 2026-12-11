#!/usr/bin/env python3
"""Unit & end-to-end tests for M09 (`ads` CLI + FastMCP Server JSON Schemas & tool execution)."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "packages"))

from design_core.mcp_server import mcp  # noqa: E402
from design_core.paths import TEMPLATES_DIR  # noqa: E402

EXPECTED_TOOLS = {
    "query_design_assets",
    "query_design_templates",
    "list_atomic_blocks",
    "assemble_design_deck",
    "generate_brand_tokens",
    "render_and_audit_static",
    "export_editable_pptx",
    "render_motion_preview",
    "sync_srt_timeline",
    "generate_launch_kit",
    "render_wechat_article",
    "open_design_studio",
    "app_load_template",
    "app_run_audit",
    "app_synthesize_brand",
    "app_export_artifact",
}


def _extract_json(raw) -> dict:
    """Normalize tool result across mcp 2.x (`CallToolResult`) and mcp 1.x (`list` / `tuple`)."""
    if hasattr(raw, "content"):
        text = raw.content[0].text
    elif isinstance(raw, list):
        text = raw[0].text
    elif isinstance(raw, tuple):
        text = raw[0][0].text
    else:
        raise TypeError(f"Unsupported MCP call_tool return type: {type(raw)!r}")
    return json.loads(text)


class TestMcpAndCli(unittest.TestCase):
    def test_ads_cli_help(self) -> None:
        proc = subprocess.run(["ads", "--help"], capture_output=True, text=True, check=True)
        for cmd in ("launch-kit", "wechat", "ingest", "query", "brand", "audit", "pptx", "motion", "voice", "srt", "mcp", "studio"):
            self.assertIn(cmd, proc.stdout)

    def test_mcp_tool_registration_and_schemas(self) -> None:
        tools = asyncio.run(mcp.list_tools())
        names = {t.name for t in tools}
        self.assertEqual(names, EXPECTED_TOOLS)
        for tool in tools:
            schema = getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None)
            self.assertIsInstance(schema, dict)
            self.assertEqual(schema.get("type"), "object")
            self.assertIn("properties", schema)
            self.assertTrue(len(tool.description or "") > 20, f"Tool {tool.name} missing description")

    def test_mcp_tool_query_design_templates(self) -> None:
        raw = asyncio.run(
            mcp.call_tool(
                "query_design_templates",
                {"query": "架构拓扑", "top_k": 3},
            )
        )
        data = _extract_json(raw)
        self.assertGreaterEqual(data["returned"], 1)
        self.assertEqual(data["results"][0]["id"], "architecture_diagram_master")
        self.assertIsInstance(data["results"][0]["slots"], list)

    def test_mcp_tool_list_and_assemble_design_deck(self) -> None:
        raw_blocks = asyncio.run(mcp.call_tool("list_atomic_blocks", {}))
        blocks_data = _extract_json(raw_blocks)
        self.assertEqual(blocks_data["total_blocks"], 16)
        self.assertIn("tech_launch_deck_6slides", blocks_data["presets"])

        spec = {
            "title": "MCP Atomic Deck Test",
            "ratio": "16:9",
            "brand": "editorial_minimal",
            "blocks": [
                {
                    "type": "cover_swiss",
                    "slots": {
                        "eyebrow": "MCP TEST",
                        "headline": "通过 MCP 一键拼装多页演示文稿",
                        "subheadline": "零误差像素质检 + 可编辑 PPTX 自动导出。",
                    },
                },
                {
                    "type": "story_cta_end",
                    "slots": {
                        "eyebrow": "CLOSING",
                        "headline": "端到端测试通过",
                        "subheadline": "全部页面通过 Playwright 严格审计。",
                        "cta": "查看详情 →",
                        "url": "github.com/wppyqppt/ai-design-skills",
                    },
                },
            ],
        }
        with tempfile.TemporaryDirectory(prefix="ads_mcp_deck_") as tmp:
            out_html = Path(tmp) / "mcp_deck.html"
            out_pptx = Path(tmp) / "mcp_deck.pptx"
            raw_res = asyncio.run(
                mcp.call_tool(
                    "assemble_design_deck",
                    {
                        "deck_spec_json": json.dumps(spec, ensure_ascii=False),
                        "out_html_path": str(out_html),
                        "run_audit": True,
                        "export_pptx_path": str(out_pptx),
                    },
                )
            )
            data = _extract_json(raw_res)
            self.assertEqual(data["status"], "PASS")
            self.assertEqual(data["slide_count"], 2)
            self.assertTrue(out_html.exists())
            self.assertTrue(out_pptx.exists())
            self.assertEqual(data["audit"]["total_errors"], 0)
            self.assertEqual(data["pptx"]["slides_exported"], 2)

    def test_mcp_tool_query_design_assets(self) -> None:
        raw = asyncio.run(
            mcp.call_tool(
                "query_design_assets",
                {"query": "tech hero", "asset_type": "bg", "ratio": "16:9", "top_k": 2},
            )
        )
        data = _extract_json(raw)
        self.assertGreaterEqual(data["returned"], 1)
        self.assertTrue(data["results"][0]["best_safe_zone"])

    def test_mcp_tool_generate_brand_tokens(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ads_mcp_brand_") as tmp:
            raw = asyncio.run(
                mcp.call_tool(
                    "generate_brand_tokens",
                    {"name": "mcp_ocean", "hex_color": "#0284C7", "mode": "dark", "out_dir": tmp},
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["status"], "PASS")
            self.assertGreaterEqual(data["css_variable_count"], 90)
            self.assertTrue(Path(data["json_path"]).exists())

    def test_mcp_tool_sync_srt_timeline(self) -> None:
        srt = (
            "1\n00:00:00,200 --> 00:00:02,000\n第一幕开场。\n\n"
            "2\n00:00:02,500 --> 00:00:04,500\n第二幕指标。\n\n"
            "3\n00:00:05,000 --> 00:00:07,000\n第三幕落版。\n"
        )
        raw = asyncio.run(mcp.call_tool("sync_srt_timeline", {"srt_text_or_path": srt, "fps": 30}))
        data = _extract_json(raw)
        self.assertEqual(len(data["shots"]), 3)
        self.assertEqual(len(data["subtitles"]), 3)
        self.assertGreaterEqual(len(data["sfx_cues"]), 2)

    def test_mcp_tool_render_and_audit_static(self) -> None:
        raw = asyncio.run(
            mcp.call_tool(
                "render_and_audit_static",
                {
                    "html_path": str(TEMPLATES_DIR / "og_card_master.html"),
                    "size": "1200x630",
                    "scale": 1.0,
                },
            )
        )
        data = _extract_json(raw)
        self.assertEqual(data["overall_status"], "PASS")
        self.assertEqual(data["total_errors"], 0)

    def test_mcp_tool_auto_fix_self_healing(self) -> None:
        broken_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; background: #070B14; font-family: sans-serif; position: relative; overflow: hidden; }
.edge { position: absolute; left: 6px; top: 6px; color: #1E293B; font-size: 40px; line-height: 1.9; font-weight: 700; }
.ovf { position: absolute; left: 120px; top: 200px; width: 180px; white-space: nowrap; color: #F8FAFC; font-size: 26px; overflow: hidden; }
</style></head><body>
  <h1 class="edge">边缘低对比标题</h1>
  <div class="ovf">这是一段故意横向溢出的超长单行文本测试</div>
</body></html>"""
        with tempfile.TemporaryDirectory(prefix="ads_mcp_autofix_") as tmp:
            src = Path(tmp) / "broken.html"
            healed = Path(tmp) / "healed.html"
            src.write_text(broken_html, encoding="utf-8")
            raw = asyncio.run(
                mcp.call_tool(
                    "render_and_audit_static",
                    {
                        "html_path": str(src),
                        "size": "1280x720",
                        "scale": 1.0,
                        "auto_fix": True,
                        "max_fix_rounds": 4,
                        "fixed_html_out": str(healed),
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["overall_status"], "PASS")
            self.assertEqual(data["total_errors"], 0)
            af = data["runs"][0]["auto_fix"]
            self.assertTrue(af["healed"])
            self.assertGreaterEqual(af["initial_errors"], 3)
            self.assertTrue(healed.exists())

    def test_mcp_tool_export_editable_pptx(self) -> None:
        from pptx import Presentation

        with tempfile.TemporaryDirectory(prefix="ads_mcp_pptx_") as tmp:
            out_pptx = Path(tmp) / "deck.pptx"
            raw = asyncio.run(
                mcp.call_tool(
                    "export_editable_pptx",
                    {
                        "html_path": str(TEMPLATES_DIR / "slide_deck_master.html"),
                        "out_path": str(out_pptx),
                        "brand": "editorial_minimal",
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["status"], "PASS")
            self.assertEqual(data["slides_exported"], 3)
            self.assertGreaterEqual(data["total_editable_textboxes"], 30)
            self.assertTrue(out_pptx.exists())
            prs = Presentation(str(out_pptx))
            self.assertEqual(len(prs.slides), 3)

    def test_mcp_tool_render_motion_preview(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ads_mcp_motion_") as tmp:
            raw = asyncio.run(
                mcp.call_tool(
                    "render_motion_preview",
                    {
                        "html_path": str(TEMPLATES_DIR / "motion_showreel_master.html"),
                        "size": "1280x720",
                        "fps": 24,
                        "out_dir": tmp,
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["overall_status"], "PASS")
            self.assertTrue(data["determinism"]["passed"])
            self.assertTrue(Path(data["contact_sheet"]).exists())

            # Also verify new 9:16 vertical shorts & 16:9 CLI typewriter demo + procedural BGM MP4 export
            raw_v = asyncio.run(
                mcp.call_tool(
                    "render_motion_preview",
                    {
                        "html_path": str(TEMPLATES_DIR / "motion_vertical_shorts.html"),
                        "size": "720x1280",
                        "fps": 12,
                        "bgm": "pulse",
                        "out_dir": tmp,
                    },
                )
            )
            data_v = _extract_json(raw_v)
            self.assertEqual(data_v["overall_status"], "PASS")
            self.assertEqual(data_v["total_errors"], 0)
            self.assertTrue(data_v["determinism"]["passed"])

            raw_cli = asyncio.run(
                mcp.call_tool(
                    "render_motion_preview",
                    {
                        "html_path": str(TEMPLATES_DIR / "motion_cli_product_demo.html"),
                        "size": "1280x720",
                        "fps": 12,
                        "bgm": "ambient",
                        "export_formats": "mp4",
                        "out_dir": tmp,
                    },
                )
            )
            data_cli = _extract_json(raw_cli)
            self.assertEqual(data_cli["overall_status"], "PASS")
            self.assertEqual(data_cli["total_errors"], 0)
            self.assertTrue(data_cli["determinism"]["passed"])
            self.assertTrue(any(e["format"] == "mp4" and Path(e["path"]).exists() for e in data_cli["exports"]))

    def test_mcp_resources_templates_and_brands(self) -> None:
        resources = asyncio.run(mcp.list_resources())
        uris = {str(r.uri) for r in resources}
        self.assertIn("design://templates", uris)
        self.assertIn("design://brands", uris)
        self.assertIn("ui://ai-design-skills/studio.html", uris)

    def test_mcp_app_ui_resource_and_entrypoint(self) -> None:
        resources = asyncio.run(mcp.list_resources())
        ui_res = next(r for r in resources if str(r.uri) == "ui://ai-design-skills/studio.html")
        mime = getattr(ui_res, "mime_type", None) or getattr(ui_res, "mimeType", None)
        self.assertEqual(mime, "text/html;profile=mcp-app")

        # Entrypoint launch must work with empty {} arguments
        raw = asyncio.run(mcp.call_tool("open_design_studio", {}))
        sc = getattr(raw, "structured_content", None) or getattr(raw, "structuredContent", None)
        self.assertIsInstance(sc, dict)
        self.assertGreaterEqual(len(sc["templates"]), 10)
        self.assertGreaterEqual(len(sc["brands"]), 3)

        # App-only template loader returns CSP-safe HTML with inlined assets
        loaded_raw = asyncio.run(
            mcp.call_tool("app_load_template", {"template": "poster_hero_composite.html", "brand": "default_tech"})
        )
        loaded = _extract_json(loaded_raw)
        self.assertIn("<html", loaded["html"].lower())
        self.assertIn("data:image/", loaded["html"])

    def test_mcp_tool_generate_launch_kit(self) -> None:
        import zipfile
        from pptx import Presentation

        with tempfile.TemporaryDirectory(prefix="ads_mcp_launch_kit_") as tmp:
            raw = asyncio.run(
                mcp.call_tool(
                    "generate_launch_kit",
                    {
                        "source": str(REPO_ROOT),
                        "out_dir": tmp,
                        "hex_color": "#0D9488",
                        "mode": "dark",
                        "lang": "en",
                        "with_ph": True,
                        "with_changelog": True,
                        "make_zip": True,
                        "scale": 1.0,
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["status"], "PASS")
            self.assertEqual(data["lang"], "en")
            self.assertEqual(data["total_audit_errors"], 0)
            arts = data["artifacts"]
            self.assertTrue(Path(arts["og_card_png"]).exists())
            self.assertTrue(Path(arts["architecture_png"]).exists())
            self.assertEqual(len(arts["ph_gallery_pngs"]), 3)
            for p in arts["ph_gallery_pngs"]:
                self.assertTrue(Path(p).exists())
            self.assertTrue(Path(arts["changelog_png"]).exists())
            self.assertTrue(Path(arts["deck_html"]).exists())
            self.assertTrue(Path(arts["deck_pptx"]).exists())
            self.assertTrue(Path(arts["deck_pdf"]).exists())
            self.assertEqual(len(arts["social_carousel_pngs"]), 4)
            for p in arts["social_carousel_pngs"]:
                self.assertTrue(Path(p).exists())
            self.assertTrue(Path(arts["launch_post_md"]).exists())
            self.assertTrue(Path(arts["bundle_zip"]).exists())
            with zipfile.ZipFile(arts["bundle_zip"]) as zf:
                self.assertGreaterEqual(len(zf.namelist()), 10)
            self.assertTrue(Path(arts["preview_board_html"]).exists())
            prs = Presentation(arts["deck_pptx"])
            self.assertEqual(len(prs.slides), 5)

    def test_mcp_tool_render_wechat_article(self) -> None:
        md = "# MCP 公众号测试\n\n一段用于验证 MCP 渲染公众号行内排版、长图与 2.35:1 封面的正文。\n\n## 核心特点\n\n- 纯行内 CSS 粘贴不失效。\n"
        with tempfile.TemporaryDirectory(prefix="ads_mcp_wechat_") as tmp:
            raw = asyncio.run(
                mcp.call_tool(
                    "render_wechat_article",
                    {
                        "markdown_source": md,
                        "theme": "tech_blueprint",
                        "out_dir": tmp,
                        "export_long_img": True,
                        "export_cover": True,
                        "scale": 1.0,
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["status"], "PASS")
            self.assertGreater(data["inline_html_length"], 200)
            arts = data["artifacts"]
            self.assertTrue(Path(arts["inline_html_path"]).exists())
            self.assertTrue(Path(arts["long_image_png"]).exists())
            self.assertTrue(Path(arts["cover_235_png"]).exists())

    def test_plugin_audit_rule_end_to_end(self) -> None:
        from design_core import api, plugins

        @plugins.register_audit_rule("e2e_check_og")
        def _rule(report, png_bytes, width, height):
            if width == 1200 and height == 630 and len(png_bytes) > 1000:
                return [{"code": "PLUGIN_OG_TAG", "severity": "warning", "message": "OG verified by plugin"}]
            return []

        try:
            rep = api.render_and_audit_static(
                html_path=str(TEMPLATES_DIR / "og_card_master.html"),
                size="1200x630",
                scale=1.0,
            )
            self.assertEqual(rep["overall_status"], "PASS")
            warn_codes = [w["code"] for w in rep["runs"][0]["warnings"]]
            self.assertIn("PLUGIN_OG_TAG", warn_codes)
        finally:
            plugins.unregister_audit_rule("e2e_check_og")

    def test_audit_all_slides_social_carousel_and_generic_data_slide(self) -> None:
        from design_core import api

        rep = api.render_and_audit_static(
            html_path=str(TEMPLATES_DIR / "social_carousel_master.html"),
            size="1200x1600",
            scale=1.0,
            all_slides=True,
        )
        self.assertEqual(rep["overall_status"], "PASS")
        self.assertEqual(rep["total_errors"], 0)
        self.assertEqual(len(rep["runs"]), 4)
        self.assertEqual(
            [r["ratio"] for r in rep["runs"]],
            ["1200x1600_slide1", "1200x1600_slide2", "1200x1600_slide3", "1200x1600_slide4"],
        )
        self.assertEqual(rep["runs"][0]["summary"]["total_slides_in_doc"], 4)

        generic_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 100vw; height: 100vh; background: #0F172A; color: #F8FAFC; font-family: sans-serif; }
.card { display: none; width: 100vw; height: 100vh; padding: 80px; }
.card.active { display: block; }
</style></head><body>
  <article class="card active" data-slide="1"><h1>通用第一页</h1></article>
  <article class="card" data-slide="2"><h1>通用第二页</h1></article>
  <script>
    const s = new URLSearchParams(location.search).get('slide');
    if (s) document.querySelectorAll('[data-slide]').forEach((el) => el.classList.toggle('active', el.getAttribute('data-slide') === s));
  </script>
</body></html>"""
        with tempfile.TemporaryDirectory(prefix="ads_generic_slides_") as tmp:
            p = Path(tmp) / "generic.html"
            p.write_text(generic_html, encoding="utf-8")
            rep2 = api.render_and_audit_static(html_path=str(p), size="800x600", scale=1.0, all_slides=True)
            self.assertEqual(rep2["overall_status"], "PASS")
            self.assertEqual(len(rep2["runs"]), 2)
            self.assertEqual(rep2["runs"][0]["summary"]["total_slides_in_doc"], 2)

    def test_audit_svg_text_fill_and_pixel_contrast(self) -> None:
        from design_core import api

        # Outer body is white with white CSS `color` so any naive DOM check reading `color`
        # against outer HTML background would falsely fail or miss real SVG fill contrast.
        svg_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 960px; height: 540px; background: #FFFFFF; color: #FFFFFF; padding: 60px; font-family: sans-serif; }
</style></head><body>
  <svg width="840" height="420" viewBox="0 0 840 420" xmlns="http://www.w3.org/2000/svg">
    <rect x="0" y="0" width="840" height="420" rx="16" fill="#0F172A" />
    <text id="goodFill" x="60" y="100" fill="#F8FAFC" font-size="24" font-weight="700">SVG Fill White On Dark</text>
    <g style="color: #E2E8F0">
      <text id="goodCurrent" x="60" y="180" fill="currentColor" font-size="20">SVG currentColor Fallback</text>
    </g>
    <text id="badFill" x="60" y="260" fill="#1E293B" font-size="18">SVG Low Contrast Fill</text>
  </svg>
</body></html>"""
        with tempfile.TemporaryDirectory(prefix="ads_svg_contrast_") as tmp:
            p = Path(tmp) / "svg_contrast.html"
            p.write_text(svg_html, encoding="utf-8")
            rep = api.render_and_audit_static(html_path=str(p), size="960x540", scale=1.0)
            run0 = rep["runs"][0]
            dom_low_contrast = [e for e in run0["errors"] if e["code"] == "LOW_CONTRAST"]
            self.assertEqual(dom_low_contrast, [])
            pixel_warns = [w for w in run0["warnings"] if w["code"] == "PIXEL_LOW_CONTRAST"]
            warned_selectors = [w["selector"] for w in pixel_warns]
            self.assertIn("text#badFill", warned_selectors)
            self.assertNotIn("text#goodFill", warned_selectors)
            self.assertNotIn("text#goodCurrent", warned_selectors)

    def test_audit_layout_mode_web_and_full_page_cli(self) -> None:
        web_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; min-height: 2000px; background: #0F172A; color: #F8FAFC; font-family: sans-serif; }
header { padding: 14px 24px; background: #1E293B; }
main { padding: 40px 24px; }
.fold-card { margin-top: 760px; padding: 20px; background: #1E293B; }
</style></head><body>
  <header><span>顶部导航栏</span></header>
  <main>
    <h1>可滚动网页首屏标题</h1>
    <div class="fold-card"><p>跨越首屏折叠线的内容模块，不应在 web 模式下触发安全边距误报。</p></div>
  </main>
</body></html>"""

        broken_web_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; min-height: 1800px; background: #0F172A; color: #F8FAFC; font-family: sans-serif; }
header { padding: 12px 20px; }
.ovf { width: 140px; white-space: nowrap; overflow: hidden; font-size: 20px; }
.low { color: #1E293B; font-size: 16px; }
</style></head><body>
  <header><span>顶栏</span></header>
  <div class="ovf">这是一段在网页模式下依然必须被拦截的横向溢出文本</div>
  <p class="low">低对比度正文依然要拦截</p>
  <img src="file:///nonexistent_ads_broken_img.png" width="200" height="120" alt="broken" />
</body></html>"""

        with tempfile.TemporaryDirectory(prefix="ads_layout_mode_") as tmp:
            web_path = Path(tmp) / "web_ok.html"
            web_path.write_text(web_html, encoding="utf-8")
            broken_path = Path(tmp) / "web_broken.html"
            broken_path.write_text(broken_web_html, encoding="utf-8")

            # --full-page without --layout-mode auto-switches to web mode
            proc_web = subprocess.run(
                [sys.executable, str(REPO_ROOT / "skills/asset-driven-designer/scripts/render_and_audit.py"),
                 str(web_path), "--size", "1280x900", "--scale", "1", "--full-page"],
                capture_output=True, text=True, check=True,
            )
            data_web = json.loads(proc_web.stdout)
            self.assertEqual(data_web["layout_mode"], "web")
            self.assertEqual(data_web["overall_status"], "PASS")
            self.assertNotIn("SAFE_MARGIN_VIOLATION", [e["code"] for e in data_web["runs"][0]["errors"]])

            # Explicit --layout-mode poster still enforces 6% safe margin even with --full-page
            proc_poster = subprocess.run(
                [sys.executable, str(REPO_ROOT / "skills/asset-driven-designer/scripts/render_and_audit.py"),
                 str(web_path), "--size", "1280x900", "--scale", "1", "--full-page", "--layout-mode", "poster"],
                capture_output=True, text=True, check=True,
            )
            data_poster = json.loads(proc_poster.stdout)
            self.assertEqual(data_poster["layout_mode"], "poster")
            self.assertIn("SAFE_MARGIN_VIOLATION", [e["code"] for e in data_poster["runs"][0]["errors"]])

            # --layout-mode web preserves horizontal overflow, broken image, and contrast checks
            proc_broken = subprocess.run(
                [sys.executable, str(REPO_ROOT / "skills/asset-driven-designer/scripts/render_and_audit.py"),
                 str(broken_path), "--size", "1280x900", "--scale", "1", "--layout-mode", "web"],
                capture_output=True, text=True, check=True,
            )
            data_broken = json.loads(proc_broken.stdout)
            err_codes = {e["code"] for e in data_broken["runs"][0]["errors"]}
            self.assertNotIn("SAFE_MARGIN_VIOLATION", err_codes)
            self.assertIn("TEXT_HORIZONTAL_OVERFLOW", err_codes)
            self.assertIn("BROKEN_IMAGE", err_codes)
            self.assertIn("LOW_CONTRAST", err_codes)

    def test_audit_cjk_display_riso_stamp_and_body_leading_narrowing(self) -> None:
        from design_core import api

        poster_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1080px; height: 1440px; background: #F6F3EC; color: #1C1917; font-family: 'PingFang SC', 'Noto Sans SC', sans-serif; padding: 96px; position: relative; }
.hero { font-size: 76px; font-weight: 900; line-height: 1.06; color: #1C1917; margin-bottom: 32px; }
.riso-a { position: absolute; left: 100px; top: 360px; font-size: 40px; font-weight: 800; color: rgba(214, 72, 46, 0.55); mix-blend-mode: multiply; }
.riso-b { position: absolute; left: 112px; top: 370px; font-size: 40px; font-weight: 800; color: rgba(29, 98, 178, 0.55); mix-blend-mode: multiply; }
.stamp { position: absolute; right: 100px; top: 360px; width: 46px; border: 2px solid #C83E2B; color: #C83E2B; font-size: 13px; line-height: 1.05; text-align: center; padding: 3px; }
.badge { display: inline-block; margin-top: 140px; width: 92px; padding: 6px 8px; background: #1C1917; color: #F6F3EC; font-size: 12px; line-height: 1.1; }
.short-meta { margin-top: 20px; width: 64px; font-size: 14px; line-height: 1.1; color: #44403C; }
.tight-body { margin-top: 28px; width: 260px; font-size: 15px; line-height: 1.15; color: #1C1917; }
</style></head><body>
  <h1 class="hero">东方活字印刷展</h1>
  <div class="riso-a" data-riso-overprint>孔版叠印图层</div>
  <div class="riso-b" data-riso-overprint>孔版叠印图层</div>
  <div class="stamp" data-audit-role="stamp">特展印章</div>
  <div class="badge" data-audit-role="badge">LIMITED EDITION 01</div>
  <div class="short-meta" data-audit-role="meta">二零二六年春季刊</div>
  <p class="tight-body">这是一段超过二十个字的真实正文段落文本，用来验证紧行高规则依然能准确捕捉真正正文排版问题。</p>
</body></html>"""

        with tempfile.TemporaryDirectory(prefix="ads_cjk_stamp_") as tmp:
            p = Path(tmp) / "poster.html"
            p.write_text(poster_html, encoding="utf-8")
            rep = api.render_and_audit_static(html_path=str(p), size="1080x1440", scale=1.0)
            run0 = rep["runs"][0]
            self.assertEqual(run0["errors"], [])

            pixel_low = [w for w in run0["warnings"] if w["code"] == "PIXEL_LOW_CONTRAST"]
            self.assertEqual(pixel_low, [])

            tight_warns = [w for w in run0["warnings"] if w["code"] == "BODY_TIGHT_LEADING"]
            self.assertEqual(len(tight_warns), 1)
            self.assertEqual(tight_warns[0]["selector"], "p.tight-body")

    def test_mcp_brand_decoupled_temp_and_wechat_editorial_photo_and_templates(self) -> None:
        from design_core import api

        # 1. MCP generate_brand_tokens with --neutral-temp paper & --accent-hex
        with tempfile.TemporaryDirectory(prefix="ads_mcp_brand_v24_") as tmp:
            raw_b = asyncio.run(
                mcp.call_tool(
                    "generate_brand_tokens",
                    {
                        "name": "riso_prussian",
                        "hex_color": "#1D3E6E",
                        "mode": "light",
                        "neutral_temp": "paper",
                        "accent_hex": "#FF4D2E",
                        "out_dir": tmp,
                    },
                )
            )
            b_data = _extract_json(raw_b)
            self.assertEqual(b_data["status"], "PASS")
            self.assertEqual(b_data["neutral_temp"], "paper")
            self.assertEqual(b_data["accent_hex"], "#FF4D2E")
            self.assertEqual(b_data["css_variable_count"], 118)

            # 2. MCP render_wechat_article with stone_monograph + custom CTA + editorial-photo cover
            md = "# 2026 建筑石材画册\n\n一段用于验证石材画册皮肤、交互式预览壳与纯摄影编辑风封面的正文。\n\n## I. 序言\n\n正文内容。\n"
            raw_w = asyncio.run(
                mcp.call_tool(
                    "render_wechat_article",
                    {
                        "markdown_source": md,
                        "theme": "stone_monograph",
                        "cta_text": "欢迎转发给同好。",
                        "cover_variant": "editorial-photo",
                        "out_dir": tmp,
                        "export_long_img": True,
                        "export_cover": True,
                        "scale": 1.0,
                    },
                )
            )
            w_data = _extract_json(raw_w)
            self.assertEqual(w_data["status"], "PASS")
            self.assertEqual(w_data["cover_variant"], "editorial-photo")
            preview_txt = Path(w_data["artifacts"]["preview_html_path"]).read_text(encoding="utf-8")
            self.assertIn("ClipboardItem", preview_txt)
            self.assertIn("toggleCropGuideBtn", preview_txt)
            self.assertIn("night_darkroom", preview_txt)
            inline_txt = Path(w_data["artifacts"]["inline_html_path"]).read_text(encoding="utf-8")
            self.assertIn("欢迎转发给同好。", inline_txt)
            self.assertNotIn("转发给正在做视觉/效率自动化的朋友", inline_txt)
            self.assertTrue(Path(w_data["artifacts"]["long_image_png"]).exists())
            self.assertTrue(Path(w_data["artifacts"]["cover_235_png"]).exists())

        # 3. Verify wechat_cover_master.html?variant=editorial-photo passes Playwright audit with 0 errors
        cov_rep = api.render_and_audit_static(
            html_path=str(TEMPLATES_DIR / "wechat_cover_master.html"),
            size="900x383",
            scale=1.0,
            query_string="variant=editorial-photo",
        )
        self.assertEqual(cov_rep["overall_status"], "PASS")
        self.assertEqual(cov_rep["total_errors"], 0)

        # 4. Verify og_card_master.html and social_carousel_master.html have .stage & carousel nav controls
        og_txt = (TEMPLATES_DIR / "og_card_master.html").read_text(encoding="utf-8")
        self.assertIn('class="stage"', og_txt)
        self.assertIn("--stage-scale", og_txt)
        sc_txt = (TEMPLATES_DIR / "social_carousel_master.html").read_text(encoding="utf-8")
        self.assertIn('class="stage"', sc_txt)
        self.assertIn("carouselPrev", sc_txt)
        self.assertIn("carouselNext", sc_txt)
        self.assertIn("carouselDots", sc_txt)
        # Also confirm social_carousel_master.html passes audit even without ?slide= (interactive mode)
        sc_interactive = api.render_and_audit_static(
            html_path=str(TEMPLATES_DIR / "social_carousel_master.html"),
            size="1200x1600",
            scale=1.0,
            all_slides=False,
        )
        self.assertEqual(sc_interactive["overall_status"], "PASS")
        self.assertEqual(sc_interactive["total_errors"], 0)

    def test_audit_svg_scaled_overflow_cad_frame_ticks_and_thumbnail_1x(self) -> None:
        from design_core import api

        # 1. Native 1920x1080 CAD / SVG infographic audited in a half-size 960x540 @1x thumbnail viewport:
        #    - Scaled SVG <text> must NOT trigger false TEXT_HORIZONTAL_OVERFLOW
        #    - Outer CAD coordinate ticks (`frame-tick`) & crop marks (`crop-mark`) must be exempt from SAFE_MARGIN_VIOLATION
        #    - Compact <14px scaled SVG node labels at @1x must NOT trigger false PIXEL_LOW_CONTRAST / PIXEL_HIGH_VARIANCE_BG
        cad_ok_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 100%; height: 100%; background: #F4F5F7; overflow: hidden; font-family: monospace; }
svg { display: block; width: 100vw; height: 100vh; }
</style></head><body>
  <svg viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg">
    <rect x="0" y="0" width="1920" height="1080" fill="#F4F5F7" />
    <rect x="32" y="32" width="1856" height="1016" fill="none" stroke="#1E293B" stroke-width="2" />
    <g data-audit-role="frame-tick">
      <text x="160" y="24" fill="#1E293B" font-size="18" font-weight="700">A</text>
      <text x="960" y="24" fill="#1E293B" font-size="18" font-weight="700">F</text>
      <text x="12" y="200" fill="#1E293B" font-size="18" font-weight="700">1</text>
      <text x="12" y="880" fill="#1E293B" font-size="18" font-weight="700">6</text>
    </g>
    <text data-audit-role="crop-mark" x="1876" y="1072" fill="#1E293B" font-size="14">+</text>
    <g transform="translate(220, 220)">
      <rect x="0" y="0" width="320" height="56" rx="8" fill="#0F172A" />
      <text x="24" y="35" fill="#F8FAFC" font-size="22" font-weight="700">TELEMETRY BUS 01</text>
    </g>
    <g transform="translate(220, 340)">
      <rect x="0" y="0" width="320" height="56" rx="8" fill="#0F172A" />
      <text x="24" y="35" fill="#F8FAFC" font-size="22" font-weight="700">PROPULSION CORE</text>
    </g>
  </svg>
</body></html>"""

        # 2. Negative case: SVG <text> genuinely overflows outside viewBox AND normal text violates safe margin
        cad_bad_html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { width: 100%; height: 100%; background: #0F172A; overflow: hidden; font-family: sans-serif; }
svg { display: block; width: 100vw; height: 100vh; }
</style></head><body>
  <svg viewBox="0 0 800 400" xmlns="http://www.w3.org/2000/svg">
    <rect x="0" y="0" width="800" height="400" fill="#0F172A" />
    <text id="edgeUnmarked" x="12" y="18" fill="#F8FAFC" font-size="16">UNEXEMPT EDGE TEXT</text>
    <text id="svgOverflow" x="720" y="200" fill="#F8FAFC" font-size="28" font-weight="700">OVERFLOWING_BEYOND_VIEWBOX_EDGE</text>
  </svg>
</body></html>"""

        with tempfile.TemporaryDirectory(prefix="ads_svg_cad_") as tmp:
            ok_path = Path(tmp) / "cad_ok.html"
            ok_path.write_text(cad_ok_html, encoding="utf-8")
            bad_path = Path(tmp) / "cad_bad.html"
            bad_path.write_text(cad_bad_html, encoding="utf-8")

            rep_ok = api.render_and_audit_static(html_path=str(ok_path), size="960x540", scale=1.0)
            self.assertEqual(rep_ok["overall_status"], "PASS", f"Unexpected errors: {rep_ok['runs'][0]['errors']}")
            self.assertEqual(rep_ok["total_errors"], 0)
            self.assertEqual(rep_ok["total_warnings"], 0, f"Unexpected warnings: {rep_ok['runs'][0]['warnings']}")

            rep_bad = api.render_and_audit_static(html_path=str(bad_path), size="800x400", scale=1.0)
            err_codes = {e["code"] for e in rep_bad["runs"][0]["errors"]}
            self.assertIn("TEXT_HORIZONTAL_OVERFLOW", err_codes)
            self.assertIn("SAFE_MARGIN_VIOLATION", err_codes)

    def test_brand_cli_out_json_file_and_stage_light_templates(self) -> None:
        from design_core import api

        # 1. Verify `ads brand --out /path/to/custom.json` writes directly to file (no nested folder)
        with tempfile.TemporaryDirectory(prefix="ads_brand_out_json_") as tmp:
            target_json = Path(tmp) / "custom_brand.json"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "skills/asset-driven-designer/scripts/generate_brand.py"),
                    "--hex", "#1D3E6E",
                    "--accent-hex", "#FF4D2E",
                    "--mode", "light",
                    "--neutral-temp", "paper",
                    "--name", "custom_paper",
                    "--out", str(target_json),
                    "--no-preview",
                ],
                capture_output=True,
                text=True,
                check=True,
            )
            out_data = json.loads(proc.stdout)
            self.assertEqual(out_data["status"], "PASS")
            self.assertTrue(target_json.is_file(), f"Expected file at {target_json}, not directory")
            self.assertEqual(Path(out_data["json_path"]).resolve(), target_json.resolve())
            loaded = json.loads(target_json.read_text(encoding="utf-8"))
            self.assertIn("--accent-secondary-soft", loaded["css_variables"])
            self.assertIn("--accent-secondary-text", loaded["css_variables"])
            self.assertIn("Baskerville", loaded["css_variables"]["--font-display"])

        # 2. Verify all 4 upgraded templates have .stage scaling and slide_deck_master has nav & @media print
        for fname in (
            "data_chart_infographic.html",
            "changelog_infographic.html",
            "architecture_diagram_master.html",
            "slide_deck_master.html",
        ):
            txt = (TEMPLATES_DIR / fname).read_text(encoding="utf-8")
            self.assertIn('class="stage"', txt, f"{fname} missing .stage container")
            self.assertIn("--stage-scale", txt, f"{fname} missing --stage-scale scaling")
        deck_txt = (TEMPLATES_DIR / "slide_deck_master.html").read_text(encoding="utf-8")
        self.assertIn("@media print", deck_txt)
        self.assertIn("deckNavBar", deck_txt)

        # 3. Audit both new non-dark light templates at native 1920x1080 AND half-scale 960x540 @1x
        for fname in ("science_dual_axis_infographic.html", "cad_swimlane_architecture.html"):
            for sz in ("1920x1080", "960x540"):
                rep = api.render_and_audit_static(html_path=str(TEMPLATES_DIR / fname), size=sz, scale=1.0)
                self.assertEqual(rep["overall_status"], "PASS", f"{fname} ({sz}) errors: {rep['runs'][0]['errors']}")
                self.assertEqual(rep["total_errors"], 0)
                self.assertEqual(rep["total_warnings"], 0, f"{fname} ({sz}) warnings: {rep['runs'][0]['warnings']}")

    def test_audit_overflow_hidden_marquee_mask_and_player_controls(self) -> None:
        """Overflow-hidden clipped marquee/mask text and `player-controls` bar must not trigger false positives."""
        html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 1280px;
      height: 720px;
      overflow: hidden;
      background: #0F172A;
      color: #F8FAFC;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .hero-mask {
      position: absolute;
      left: 120px;
      top: 120px;
      width: 1040px;
      height: 72px;
      overflow: hidden;
    }
    .hero-visible {
      font-size: 48px;
      font-weight: 700;
      line-height: 72px;
      color: #F8FAFC;
    }
    .hero-hidden-below {
      position: absolute;
      left: 0;
      top: 0;
      font-size: 48px;
      font-weight: 700;
      line-height: 72px;
      color: #F8FAFC;
      transform: translateY(120px);
    }
    .marquee-window {
      position: absolute;
      left: 120px;
      top: 280px;
      width: 1040px;
      height: 64px;
      overflow: hidden;
      background: #1E293B;
    }
    .marquee-offscreen-left {
      position: absolute;
      left: -420px;
      top: 14px;
      font-size: 28px;
      font-weight: 600;
      white-space: nowrap;
      color: #E2E8F0;
    }
    .marquee-partial-left {
      position: absolute;
      left: -90px;
      top: 14px;
      font-size: 28px;
      font-weight: 600;
      white-space: nowrap;
      color: #F8FAFC;
    }
    .marquee-visible-center {
      position: absolute;
      left: 420px;
      top: 14px;
      font-size: 28px;
      font-weight: 600;
      white-space: nowrap;
      color: #F8FAFC;
    }
    .marquee-offscreen-right {
      position: absolute;
      left: 1240px;
      top: 14px;
      font-size: 28px;
      font-weight: 600;
      white-space: nowrap;
      color: #E2E8F0;
    }
    .player-bar {
      position: fixed;
      left: 16px;
      right: 16px;
      bottom: 8px;
      height: 36px;
      display: flex;
      align-items: center;
      gap: 16px;
      padding: 0 14px;
      background: #1E293B;
      border-radius: 8px;
      font-size: 13px;
      color: #F8FAFC;
    }
  </style>
</head>
<body>
  <div class="hero-mask">
    <h1 class="hero-visible">Deterministic Motion Pipeline</h1>
    <h1 class="hero-hidden-below">Next Shot Hidden Below Mask</h1>
  </div>
  <div class="marquee-window">
    <span class="marquee-offscreen-left">OFFSCREEN-LEFT-ITEM</span>
    <span class="marquee-partial-left">PARTIAL-CLIPPED-ITEM</span>
    <span class="marquee-visible-center">VISIBLE-MARQUEE-TRACK</span>
    <span class="marquee-offscreen-right">OFFSCREEN-RIGHT-ITEM</span>
  </div>
  <div class="player-bar" data-audit-role="player-controls">
    <span data-audit-role="player-controls">PLAY / PAUSE</span>
    <span data-audit-role="player-controls">00:02.4 / 00:06.0</span>
  </div>
</body>
</html>
"""
        from design_core import api

        with tempfile.TemporaryDirectory() as td:
            html_p = Path(td) / "marquee_motion.html"
            html_p.write_text(html, encoding="utf-8")
            rep = api.render_and_audit_static(html_path=str(html_p), size="1280x720", scale=1.0)
            self.assertEqual(rep["overall_status"], "PASS", f"Unexpected audit errors: {rep['runs'][0]['errors']}")
            self.assertEqual(rep["total_errors"], 0, f"Unexpected audit errors: {rep['runs'][0]['errors']}")

    def test_render_motion_legacy_sfx_time_key_rgb_determinism_and_error_handling(self) -> None:
        """render_motion.py supports `time` alias in `sfx_cues`, passes RGB determinism, and fails cleanly on missing time."""
        script_path = REPO_ROOT / "skills/asset-driven-designer/scripts/render_motion.py"
        base_html = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 1280px;
      height: 720px;
      overflow: hidden;
      background: #0F172A;
      color: #F8FAFC;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .stage-title {
      position: absolute;
      left: 120px;
      top: 240px;
      font-size: 56px;
      font-weight: 700;
      color: #F8FAFC;
    }
    .stage-bar {
      position: absolute;
      left: 120px;
      top: 340px;
      height: 12px;
      width: 400px;
      background: #38BDF8;
      border-radius: 6px;
      transform-origin: left center;
    }
    .controls {
      position: fixed;
      left: 20px;
      bottom: 8px;
      font-size: 13px;
      color: #E2E8F0;
      background: #1E293B;
      padding: 6px 12px;
      border-radius: 6px;
    }
  </style>
</head>
<body>
  <h1 class="stage-title" id="title">Track B Deterministic Scene</h1>
  <div class="stage-bar" id="bar"></div>
  <div class="controls" data-audit-role="player-controls">PREVIEW CONTROLS 00:00</div>
  <script>
    window.TIMELINE_SPEC = __SPEC_JSON__;
    window.renderAt = function(t) {
      const p = Math.max(0, Math.min(1, t / 3.0));
      document.getElementById('bar').style.transform = 'scaleX(' + (0.2 + 0.8 * p).toFixed(4) + ')';
    };
    window.renderAt(0);
  </script>
</body>
</html>
"""
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            # 1. Valid spec using legacy `time` key in sfx_cues
            valid_spec = {
                "duration": 3.0,
                "fps": 30,
                "shots": [
                    {"id": 1, "name": "intro", "start": 0.0, "end": 1.5, "peak_t": 0.75},
                    {"id": 2, "name": "resolve", "start": 1.5, "end": 3.0, "peak_t": 2.25},
                ],
                "holds": [],
                "subtitles": [],
                "sfx_cues": [
                    {"time": 0.0, "type": "soft_riser_in"},
                    {"time": 1.6, "type": "warm_sub_resolve"},
                ],
            }
            valid_html = td_path / "motion_valid.html"
            valid_html.write_text(base_html.replace("__SPEC_JSON__", json.dumps(valid_spec)), encoding="utf-8")
            out_dir = td_path / "out_valid"
            proc = subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    str(valid_html),
                    "--out-dir",
                    str(out_dir),
                    "--size",
                    "1280x720",
                    "--samples",
                    "3",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"render_motion failed: stdout={proc.stdout}\nstderr={proc.stderr}")
            data = json.loads(proc.stdout)
            self.assertEqual(data["overall_status"], "PASS", f"Unexpected motion QA failure: {data}")
            self.assertTrue(data["determinism"]["passed"])
            self.assertTrue(data["determinism"]["exact_sha256_match"])
            self.assertEqual(data["determinism"]["hash_basis"], "decoded_rgb_bytes")
            self.assertEqual(data["sfx_cue_count"], 2)
            cue_sheet = json.loads(Path(data["sfx_cue_sheet"]).read_text(encoding="utf-8"))
            self.assertEqual([c["t"] for c in cue_sheet["sfx_cues"]], [0.0, 1.6])

            # 2. Malformed cue missing both `t` and `time` must return exit code 1 with clear JSON error (no KeyError)
            bad_spec = dict(valid_spec, sfx_cues=[{"type": "soft_riser_in"}])
            bad_html = td_path / "motion_bad.html"
            bad_html.write_text(base_html.replace("__SPEC_JSON__", json.dumps(bad_spec)), encoding="utf-8")
            proc_bad = subprocess.run(
                [
                    sys.executable,
                    str(script_path),
                    str(bad_html),
                    "--out-dir",
                    str(td_path / "out_bad"),
                    "--size",
                    "1280x720",
                    "--samples",
                    "3",
                ],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc_bad.returncode, 1)
            self.assertNotIn("KeyError", proc_bad.stderr)
            err_payload = json.loads(proc_bad.stderr.strip())
            self.assertEqual(err_payload["status"], "ERROR")
            self.assertIn("missing required timestamp key 't'", err_payload["message"])

    def test_upgraded_motion_masters_stage_player_bar_raf_pause_and_canvas_camera(self) -> None:
        """Verify unified .stage, docked .motion-player-bar, rAF pause, CLI continuity, Bauhaus shorts, and Canvas 2D camera master."""
        from playwright.sync_api import sync_playwright

        motion_templates = [
            ("motion_showreel_master.html", 1280, 720),
            ("motion_cli_product_demo.html", 1280, 720),
            ("motion_vertical_shorts.html", 600, 960),
            ("motion_canvas_camera_master.html", 1280, 720),
        ]

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception:
                browser = p.chromium.launch(channel="chromium", headless=True)

            # 1. Interactive preview mode checks across all 4 motion masters
            for fname, vw, vh in motion_templates:
                ctx = browser.new_context(viewport={"width": vw, "height": vh}, device_scale_factor=1.0)
                page = ctx.new_page()
                uri = (TEMPLATES_DIR / fname).resolve().as_uri()
                page.goto(uri, wait_until="domcontentloaded", timeout=15000)
                page.wait_for_timeout(120)

                geom = page.evaluate("""() => {
                    const stage = document.getElementById('stage').getBoundingClientRect();
                    const bar = document.getElementById('motionPlayerBar').getBoundingClientRect();
                    const barStyle = getComputedStyle(document.getElementById('motionPlayerBar'));
                    const barChildren = Array.from(document.querySelectorAll('#motionPlayerBar > *')).map(el => {
                        const r = el.getBoundingClientRect();
                        return { top: r.top, bottom: r.bottom, right: r.right };
                    });
                    return {
                        scrollW: document.documentElement.scrollWidth,
                        scrollH: document.documentElement.scrollHeight,
                        innerW: window.innerWidth,
                        innerH: window.innerHeight,
                        stage: { left: stage.left, top: stage.top, right: stage.right, bottom: stage.bottom },
                        bar: { display: barStyle.display, top: bar.top, bottom: bar.bottom, right: bar.right, height: bar.height },
                        barChildren,
                    };
                }""")
                self.assertLessEqual(geom["scrollW"], geom["innerW"] + 1, f"{fname} horizontal scrollbar detected")
                self.assertLessEqual(geom["scrollH"], geom["innerH"] + 1, f"{fname} vertical scrollbar detected")
                self.assertNotEqual(geom["bar"]["display"], "none", f"{fname} player bar should be visible in preview")
                self.assertGreaterEqual(geom["bar"]["top"], geom["stage"]["bottom"] - 1.5, f"{fname} player bar occludes stage")
                self.assertLessEqual(geom["bar"]["height"], 56, f"{fname} player bar wrapped vertically")
                for ch in geom["barChildren"]:
                    self.assertLessEqual(ch["right"], geom["innerW"] + 2, f"{fname} player bar overflowed width")

                # Calling window.renderAt(t) must immediately pause rAF playback
                page.evaluate("() => window.renderAt(2.4)")
                t_after_call = page.evaluate("() => document.getElementById('playerTimeReadout').textContent")
                btn_label = page.evaluate("() => document.getElementById('playerPlayBtn').textContent")
                page.wait_for_timeout(180)
                t_later = page.evaluate("() => document.getElementById('playerTimeReadout').textContent")
                self.assertEqual(btn_label, "PLAY", f"{fname} renderAt() did not pause playback")
                self.assertEqual(t_after_call, t_later, f"{fname} rAF kept advancing after renderAt()")

                # Headless ?manual=1 and ?t= modes must hide .motion-player-bar
                for q in ("?manual=1", "?t=1.5"):
                    page.goto(f"{uri}{q}", wait_until="domcontentloaded", timeout=15000)
                    disp = page.evaluate("() => getComputedStyle(document.getElementById('motionPlayerBar')).display")
                    self.assertEqual(disp, "none", f"{fname}{q} must hide player bar")
                ctx.close()

            # 2. Verify motion_cli_product_demo Shot 2 -> Shot 3 continuous terminal glide (no display:none hard cut)
            ctx = browser.new_context(viewport={"width": 1280, "height": 720}, device_scale_factor=1.0)
            page = ctx.new_page()
            cli_uri = (TEMPLATES_DIR / "motion_cli_product_demo.html").resolve().as_uri()
            page.goto(f"{cli_uri}?manual=1", wait_until="domcontentloaded", timeout=15000)
            page.evaluate("() => window.renderAt(4.7)")
            s2_state = page.evaluate("""() => {
                const term = document.getElementById('s2Terminal');
                const res = document.getElementById('s3ResultPane');
                return {
                    termDisp: getComputedStyle(term).display,
                    termLeft: term.getBoundingClientRect().left,
                    resVis: getComputedStyle(res).visibility,
                };
            }""")
            page.evaluate("() => window.renderAt(7.8)")
            s3_state = page.evaluate("""() => {
                const term = document.getElementById('s2Terminal');
                const res = document.getElementById('s3ResultPane');
                const tr = term.getBoundingClientRect();
                const rr = res.getBoundingClientRect();
                return {
                    termDisp: getComputedStyle(term).display,
                    termLeft: tr.left,
                    termRight: tr.right,
                    resVis: getComputedStyle(res).visibility,
                    resLeft: rr.left,
                };
            }""")
            self.assertNotEqual(s2_state["termDisp"], "none")
            self.assertNotEqual(s3_state["termDisp"], "none")
            self.assertEqual(s2_state["resVis"], "hidden")
            self.assertEqual(s3_state["resVis"], "visible")
            self.assertLess(s3_state["termLeft"], s2_state["termLeft"] - 180, "Terminal did not glide left into Shot 3")
            self.assertGreaterEqual(s3_state["resLeft"], s3_state["termRight"] - 1, "Result pane overlapped terminal")
            ctx.close()

            # 3. Verify motion_vertical_shorts Bauhaus light theme & Douyin/XHS safe-zone toggle + ?manual=1 hiding
            ctx = browser.new_context(viewport={"width": 540, "height": 960}, device_scale_factor=1.0)
            page = ctx.new_page()
            shorts_uri = (TEMPLATES_DIR / "motion_vertical_shorts.html").resolve().as_uri()
            page.goto(shorts_uri, wait_until="domcontentloaded", timeout=15000)
            page.click("#themeToggleBtn")
            page.click("#safeZoneToggleBtn")
            sh_state = page.evaluate("""() => ({
                theme: document.body.getAttribute('data-theme'),
                bg: getComputedStyle(document.getElementById('stage')).backgroundColor,
                szDisp: getComputedStyle(document.getElementById('platformSafeZoneOverlay')).display,
            })""")
            self.assertEqual(sh_state["theme"], "bauhaus")
            self.assertEqual(sh_state["szDisp"], "block")
            page.goto(f"{shorts_uri}?manual=1&theme=bauhaus&safezone=1", wait_until="domcontentloaded", timeout=15000)
            headless_sz = page.evaluate("() => getComputedStyle(document.getElementById('platformSafeZoneOverlay')).display")
            self.assertEqual(headless_sz, "none", "Safe-zone guide must be hidden when ?manual=1")
            ctx.close()

            browser.close()

        # 4. Run render_motion.py end-to-end on all 4 motion masters (including new Canvas 2D camera master)
        script_path = REPO_ROOT / "skills/asset-driven-designer/scripts/render_motion.py"
        with tempfile.TemporaryDirectory() as td:
            for fname, sz in (
                ("motion_showreel_master.html", "1280x720"),
                ("motion_cli_product_demo.html", "1280x720"),
                ("motion_vertical_shorts.html", "540x960"),
                ("motion_canvas_camera_master.html", "1280x720"),
            ):
                proc = subprocess.run(
                    [
                        sys.executable,
                        str(script_path),
                        str(TEMPLATES_DIR / fname),
                        "--size",
                        sz,
                        "--samples",
                        "3",
                        "--out-dir",
                        str(Path(td) / fname.replace(".html", "")),
                    ],
                    capture_output=True,
                    text=True,
                )
                self.assertEqual(proc.returncode, 0, f"{fname} render_motion failed: {proc.stderr}")
                rep = json.loads(proc.stdout)
                self.assertEqual(rep["overall_status"], "PASS", f"{fname} QA failed: {rep['keyframe_audits']}")
                self.assertEqual(rep["total_errors"], 0, f"{fname} errors: {rep['keyframe_audits']}")
                self.assertEqual(rep["total_warnings"], 0, f"{fname} warnings: {rep['keyframe_audits']}")
                self.assertTrue(rep["determinism"]["exact_sha256_match"], f"{fname} determinism failed")

    def test_audit_skips_hidden_opacity_ancestors_svg_layers_and_sandbox_ap18(self) -> None:
        """Nodes under opacity<0.05 or visibility:hidden ancestors (DOM & SVG) must be skipped by DOM & pixel audit."""
        from design_core import api

        clean_html = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 1280px;
      height: 720px;
      overflow: hidden;
      background: #0F172A;
      color: #F8FAFC;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    .canvas {
      padding: 96px 110px;
      display: flex;
      flex-direction: column;
      gap: 28px;
    }
    h1 { font-size: 48px; line-height: 1.15; font-weight: 800; color: #F8FAFC; }
    .toast-hidden {
      position: fixed;
      left: 6px;
      bottom: 6px;
      opacity: 0;
      padding: 8px 14px;
      background: #0F172A;
      color: #0F172A;
      font-size: 14px;
    }
    .nested-op-a { opacity: 0.2; }
    .nested-op-b { opacity: 0.2; }
    .nested-hidden-text { color: #0F172A; font-size: 14px; }
    .vis-hidden-ancestor { visibility: hidden; }
    .vis-child { visibility: visible; color: #0F172A; font-size: 14px; }
    .sandbox-row { display: flex; gap: 16px; }
    .btn-primary {
      padding: 12px 22px;
      border-radius: 8px;
      background: #38BDF8;
      color: #030712;
      font-size: 15px;
      font-weight: 700;
    }
  </style>
</head>
<body>
  <div class="canvas">
    <h1>Visible Editorial Heading</h1>

    <svg width="520" height="140" viewBox="0 0 520 140" xmlns="http://www.w3.org/2000/svg">
      <rect x="0" y="0" width="520" height="140" rx="12" fill="#1E293B" />
      <g class="inactive-palette-layer" style="opacity: 0">
        <text x="24" y="42" fill="#1E293B" font-size="16" font-weight="700">Inactive Opacity-0 SVG Layer</text>
      </g>
      <g class="hidden-svg-layer" style="visibility: hidden">
        <text x="24" y="76" fill="#1E293B" font-size="16" font-weight="700">Visibility-Hidden SVG Layer</text>
      </g>
      <g class="active-svg-layer" style="opacity: 1">
        <text x="24" y="108" fill="#F8FAFC" font-size="18" font-weight="700">Active High-Contrast SVG Layer</text>
      </g>
    </svg>

    <div class="sandbox-row" data-audit-role="component-sandbox">
      <span class="btn-primary">Primary Default</span>
      <span class="btn-primary">Primary Loading</span>
    </div>

    <div class="nested-op-a">
      <div class="nested-op-b">
        <span class="nested-hidden-text">Cumulative Opacity 0.04 Hidden</span>
      </div>
    </div>

    <div class="vis-hidden-ancestor">
      <span class="vis-child">Child Under Visibility-Hidden Ancestor</span>
    </div>
  </div>

  <div class="toast-hidden"><span>Hidden Toast Edge Low Contrast</span></div>
</body>
</html>
"""
        visible_bad_svg_html = clean_html.replace(
            '<g class="inactive-palette-layer" style="opacity: 0">',
            '<g class="inactive-palette-layer" style="opacity: 0.95">',
        )

        with tempfile.TemporaryDirectory() as td:
            p_clean = Path(td) / "hidden_layers.html"
            p_clean.write_text(clean_html, encoding="utf-8")
            rep_clean = api.render_and_audit_static(html_path=str(p_clean), size="1280x720", scale=1.0)
            self.assertEqual(rep_clean["overall_status"], "PASS", f"Unexpected errors: {rep_clean['runs'][0]['errors']}")
            self.assertEqual(rep_clean["total_errors"], 0, f"Unexpected errors: {rep_clean['runs'][0]['errors']}")
            self.assertEqual(rep_clean["total_warnings"], 0, f"Unexpected warnings: {rep_clean['runs'][0]['warnings']}")

            # Control check: making that exact SVG layer visible MUST still catch PIXEL_LOW_CONTRAST
            p_bad = Path(td) / "visible_bad_svg.html"
            p_bad.write_text(visible_bad_svg_html, encoding="utf-8")
            rep_bad = api.render_and_audit_static(html_path=str(p_bad), size="1280x720", scale=1.0)
            warn_codes = [w["code"] for w in rep_bad["runs"][0]["warnings"]]
            self.assertIn("PIXEL_LOW_CONTRAST", warn_codes)

    def test_brand_cli_extended_flags_and_new_luxury_living_doc_bento_web_templates(self) -> None:
        """Verify ads brand new flags (--font-style/--bg-hex/--ink-hex/--monochrome/--style) and 3 brand/visual templates."""
        from design_core import api
        from playwright.sync_api import sync_playwright

        # 1. Verify `ads brand` CLI end-to-end with pinned bg/ink, monochrome, font-style, and neo-brutalism
        with tempfile.TemporaryDirectory() as td:
            out_brutal = Path(td) / "brutal.json"
            proc_b = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "design_core.cli",
                    "brand",
                    "--hex",
                    "#1D4ED8",
                    "--accent-hex",
                    "#EAB308",
                    "--mode",
                    "light",
                    "--bg-hex",
                    "#F6F3EC",
                    "--ink-hex",
                    "#222726",
                    "--font-style",
                    "sans",
                    "--style",
                    "neo-brutalism",
                    "--name",
                    "brutal_cli",
                    "--out",
                    str(out_brutal),
                    "--no-preview",
                ],
                cwd=str(REPO_ROOT),
                env={**dict(__import__("os").environ), "PYTHONPATH": str(REPO_ROOT / "packages")},
                capture_output=True,
                text=True,
                check=True,
            )
            b_summary = json.loads(proc_b.stdout)
            self.assertEqual(b_summary["status"], "PASS")
            self.assertEqual(b_summary["style"], "neo-brutalism")
            self.assertEqual(b_summary["pinned_bg_hex"], "#F6F3EC")
            self.assertEqual(b_summary["pinned_ink_hex"], "#222726")
            b_loaded = json.loads(out_brutal.read_text(encoding="utf-8"))
            self.assertEqual(b_loaded["css_variables"]["--elevation-3"], "5px 5px 0 #000000")
            self.assertEqual(b_loaded["css_variables"]["--border-heavy"], "3px solid #000000")
            self.assertIn("--status-success-text", b_loaded["css_variables"])
            self.assertIn("--status-danger-surface", b_loaded["css_variables"])

            out_story = Path(td) / "storybook.json"
            proc_s = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "design_core.cli",
                    "brand",
                    "--hex",
                    "#2563EB",
                    "--mode",
                    "light",
                    "--bg-hex",
                    "#FFFBF0",
                    "--palette-extra",
                    "#F59E0B,#10B981",
                    "--name",
                    "storybook_cli",
                    "--out",
                    str(out_story),
                    "--no-preview",
                ],
                cwd=str(REPO_ROOT),
                env={**dict(__import__("os").environ), "PYTHONPATH": str(REPO_ROOT / "packages")},
                capture_output=True,
                text=True,
                check=True,
            )
            s_summary = json.loads(proc_s.stdout)
            self.assertEqual(s_summary["status"], "PASS")
            self.assertEqual(s_summary["palette_extra_hexes"], ["#F59E0B", "#10B981"])
            s_loaded = json.loads(out_story.read_text(encoding="utf-8"))
            self.assertIn("--accent-3-text", s_loaded["css_variables"])
            self.assertIn("--accent-4-fill", s_loaded["css_variables"])

            out_mono = Path(td) / "lux.json"
            proc_m = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "design_core.cli",
                    "brand",
                    "--hex",
                    "#C8A96A",
                    "--mode",
                    "dark",
                    "--monochrome",
                    "--font-style",
                    "serif",
                    "--name",
                    "lux_cli",
                    "--out",
                    str(out_mono),
                    "--no-preview",
                ],
                cwd=str(REPO_ROOT),
                env={**dict(__import__("os").environ), "PYTHONPATH": str(REPO_ROOT / "packages")},
                capture_output=True,
                text=True,
                check=True,
            )
            m_summary = json.loads(proc_m.stdout)
            self.assertEqual(m_summary["status"], "PASS")
            self.assertTrue(m_summary["monochrome"])

        # 2. Audit poster_luxury_monograph.html (1920x1080 & 960x540): 0 errors, 0 warnings, no CTA, no frosted glass
        lux_txt = (TEMPLATES_DIR / "poster_luxury_monograph.html").read_text(encoding="utf-8")
        self.assertNotIn("backdrop-filter", lux_txt)
        self.assertNotIn('data-slot="cta"', lux_txt)
        self.assertIn("--stage-scale", lux_txt)
        for sz in ("1920x1080", "960x540"):
            rep = api.render_and_audit_static(html_path=str(TEMPLATES_DIR / "poster_luxury_monograph.html"), size=sz, scale=1.0)
            self.assertEqual(rep["overall_status"], "PASS", f"luxury ({sz}) errors: {rep['runs'][0]['errors']}")
            self.assertEqual(rep["total_errors"], 0)
            self.assertEqual(rep["total_warnings"], 0, f"luxury ({sz}) warnings: {rep['runs'][0]['warnings']}")

        # 3. Audit brand_spec_living_doc.html (Day & Night full-page web mode) + interactive toggle & copy toast
        for qs in (None, "mode=dark"):
            rep = api.render_and_audit_static(
                html_path=str(TEMPLATES_DIR / "brand_spec_living_doc.html"),
                size="1440x900",
                scale=1.0,
                query_string=qs,
                full_page=True,
            )
            self.assertEqual(rep["overall_status"], "PASS", f"living_doc ({qs}) errors: {rep['runs'][0]['errors']}")
            self.assertEqual(rep["total_errors"], 0)
            self.assertEqual(rep["total_warnings"], 0, f"living_doc ({qs}) warnings: {rep['runs'][0]['warnings']}")

        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception:
                browser = p.chromium.launch(channel="chromium", headless=True)
            ctx = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1.0)
            page = ctx.new_page()
            page.goto((TEMPLATES_DIR / "brand_spec_living_doc.html").resolve().as_uri(), wait_until="domcontentloaded")
            day_font = page.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--font-display').trim()")
            day_rows = page.locator("#wcagTableBody tr").count()
            self.assertGreaterEqual(day_rows, 6)
            page.click("#btnNightMode")
            night_mode = page.evaluate("() => document.body.getAttribute('data-mode')")
            night_font = page.evaluate("() => getComputedStyle(document.documentElement).getPropertyValue('--font-display').trim()")
            self.assertEqual(night_mode, "dark")
            self.assertEqual(day_font, night_font)
            page.locator(".swatch-card").first.click()
            toast_vis = page.evaluate("() => document.getElementById('copyToast').classList.contains('is-visible')")
            self.assertTrue(toast_vis)
            ctx.close()

            # 4. Verify ui_bento_showcase.html responsive Web mode breaks fixed 100vh clipping
            ctx2 = browser.new_context(viewport={"width": 768, "height": 640}, device_scale_factor=1.0)
            page2 = ctx2.new_page()
            page2.goto(f"{(TEMPLATES_DIR / 'ui_bento_showcase.html').resolve().as_uri()}?mode=web", wait_until="domcontentloaded")
            web_geom = page2.evaluate("""() => ({
                layout: document.body.getAttribute('data-layout'),
                overflowY: getComputedStyle(document.body).overflowY,
                scrollH: document.documentElement.scrollHeight,
                innerH: window.innerHeight,
            })""")
            self.assertEqual(web_geom["layout"], "web")
            self.assertNotEqual(web_geom["overflowY"], "hidden")
            self.assertGreater(web_geom["scrollH"], web_geom["innerH"])
            ctx2.close()
            browser.close()

        for sz, qs, fp in (("1920x1080", None, False), ("1440x900", "mode=web", True), ("768x900", "mode=web", True)):
            rep = api.render_and_audit_static(
                html_path=str(TEMPLATES_DIR / "ui_bento_showcase.html"),
                size=sz,
                scale=1.0,
                query_string=qs,
                full_page=fp,
            )
            self.assertEqual(rep["overall_status"], "PASS", f"bento ({sz}, {qs}) errors: {rep['runs'][0]['errors']}")
            self.assertEqual(rep["total_errors"], 0)
            self.assertEqual(rep["total_warnings"], 0, f"bento ({sz}, {qs}) warnings: {rep['runs'][0]['warnings']}")

    def test_web_full_page_below_fold_pinned_overlap_ap10_ap18_and_click_selectors(self) -> None:
        """Verify full-page web below-fold DOM+pixel audit, fixed/sticky overlap skip, AP-10/AP-18, and --click-selectors."""
        from design_core import api

        # 1. Clean multi-screen web page with sticky nav, fixed bottom taskbar, brand/pixel SVGs,
        #    and dual-entry CTAs (1 in <header>/<nav> + 1 in <main> hero), PLUS below-the-fold defects.
        tall_web_html = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      background: #0F172A;
      color: #F8FAFC;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
      line-height: 1.5;
    }
    header.top-nav {
      position: sticky;
      top: 0;
      left: 0;
      right: 0;
      height: 64px;
      padding: 0 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #1E293B;
      z-index: 20;
    }
    .brand-group { display: flex; align-items: center; gap: 12px; }
    .cta-btn {
      display: inline-flex;
      align-items: center;
      padding: 10px 18px;
      border-radius: 8px;
      background: #38BDF8;
      color: #030712;
      font-weight: 700;
      font-size: 14px;
      border: 0;
      cursor: pointer;
    }
    main { padding: 32px 48px 120px; display: flex; flex-direction: column; gap: 48px; }
    .hero {
      min-height: 680px;
      display: flex;
      flex-direction: column;
      gap: 18px;
      align-items: flex-start;
    }
    .hero h1 { font-size: 46px; line-height: 1.15; font-weight: 800; }
    .below-fold-section {
      margin-top: 640px;
      padding: 36px;
      border-radius: 14px;
      background: #111827;
      display: flex;
      flex-direction: column;
      gap: 20px;
    }
    .below-low-contrast { color: #1F2937; font-size: 16px; }
    .below-overflow {
      width: 120px;
      white-space: nowrap;
      overflow: hidden;
      color: #F8FAFC;
      font-size: 18px;
    }
    .fixed-taskbar {
      position: fixed;
      left: 0;
      right: 0;
      bottom: 0;
      height: 52px;
      padding: 0 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      background: #1E293B;
      color: #F8FAFC;
      font-size: 14px;
      z-index: 30;
    }
  </style>
</head>
<body>
  <header class="top-nav">
    <div class="brand-group">
      <!-- AP-10 exempt brand mark, multicolor icon, and crispEdges pixel icon -->
      <svg data-brand-mark viewBox="0 0 24 24" width="24" height="24"><rect width="24" height="24" rx="4" fill="#FF5500"/><circle cx="12" cy="12" r="5" fill="#10B981"/></svg>
      <svg data-multicolor viewBox="0 0 24 24" width="20" height="20"><circle cx="9" cy="12" r="6" fill="#38BDF8"/><circle cx="15" cy="12" r="6" fill="#F59E0B"/></svg>
      <svg shape-rendering="crispEdges" viewBox="0 0 16 16" width="16" height="16"><rect x="2" y="2" width="12" height="12" fill="#EAB308"/></svg>
      <span>ACME STUDIO</span>
    </div>
    <nav>
      <button type="button" class="cta-btn">预约演示</button>
    </nav>
  </header>

  <main>
    <section class="hero">
      <h1>多屏官网全页审计测试页</h1>
      <p>首屏清晰排版，包含吸顶导航与底部任务栏，不产生跨层重叠误报。</p>
      <button type="button" class="cta-btn">立即开始</button>
      <p style="margin-top: 460px;">这一段文档流正文刚好落在底部 fixed 任务栏的 y 坐标附近用于验证不误报跨层重叠。</p>
    </section>

    <section class="below-fold-section">
      <h2>折叠以下深层内容区</h2>
      <p class="below-low-contrast">折叠以下隐藏的低对比度文本应当在 full-page web 模式下被检出</p>
      <div class="below-overflow">折叠以下故意横向溢出的超长单行文本测试内容</div>
      <svg width="360" height="60" viewBox="0 0 360 60" xmlns="http://www.w3.org/2000/svg">
        <rect width="360" height="60" rx="8" fill="#111827" />
        <text x="16" y="36" fill="#1B2433" font-size="16" font-weight="700">BELOW FOLD LOW CONTRAST SVG</text>
      </svg>
    </section>
  </main>

  <footer class="fixed-taskbar">
    <span>SYSTEM STATUS: ONLINE</span>
    <span>TASKBAR DOCK</span>
  </footer>
</body>
</html>
"""

        # 2. Interactive page for `--click-selectors`: clean initial state, #openCartBtn opens clean drawer,
        #    #openRiskBtn opens drawer with hidden-until-opened LOW_CONTRAST + internal TEXT_OVERLAP!
        interactive_html = """<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 100%;
      min-height: 100vh;
      background: #0F172A;
      color: #F8FAFC;
      font-family: -apple-system, BlinkMacSystemFont, sans-serif;
    }
    main { padding: 48px 56px; display: flex; flex-direction: column; gap: 20px; align-items: flex-start; }
    h1 { font-size: 40px; line-height: 1.15; }
    .btn-row { display: flex; gap: 14px; }
    .trigger {
      padding: 10px 18px;
      border-radius: 8px;
      background: #38BDF8;
      color: #030712;
      font-weight: 700;
      border: 0;
      cursor: pointer;
    }
    .drawer {
      position: fixed;
      top: 0;
      right: 0;
      width: 420px;
      height: 100vh;
      padding: 36px 28px;
      background: #1E293B;
      color: #F8FAFC;
      display: none;
      flex-direction: column;
      gap: 16px;
      z-index: 40;
    }
    .drawer.is-open { display: flex; }
    .risk-bad-contrast { color: #293548; font-size: 15px; }
    .overlap-wrap { position: relative; height: 44px; }
    .ov-a, .ov-b { position: absolute; left: 0; top: 0; font-size: 18px; color: #F8FAFC; }
  </style>
</head>
<body>
  <main>
    <h1>交互式抽屉审计测试</h1>
    <p>首轮画面零报错；点击触发器后逐个复检展开的抽屉弹层。</p>
    <div class="btn-row">
      <button type="button" id="openCartBtn" class="trigger">打开购物车抽屉</button>
      <button type="button" id="openRiskBtn" class="trigger">打开风控详情抽屉</button>
    </div>
  </main>

  <aside class="drawer" id="cartDrawer">
    <h2>购物车抽屉</h2>
    <p>共 2 件商品，高对比度正常排版。</p>
  </aside>

  <aside class="drawer" id="riskDrawer">
    <h2>风控详情抽屉</h2>
    <p class="risk-bad-contrast">弹层内低对比度风险说明文本</p>
    <div class="overlap-wrap">
      <span class="ov-a">弹层内部重叠标题 A</span>
      <span class="ov-b">弹层内部重叠标题 B</span>
    </div>
  </aside>

  <script>
    document.getElementById('openCartBtn').addEventListener('click', () => {
      document.getElementById('riskDrawer').classList.remove('is-open');
      document.getElementById('cartDrawer').classList.add('is-open');
    });
    document.getElementById('openRiskBtn').addEventListener('click', () => {
      document.getElementById('cartDrawer').classList.remove('is-open');
      document.getElementById('riskDrawer').classList.add('is-open');
    });
  </script>
</body>
</html>
"""

        with tempfile.TemporaryDirectory() as td:
            p_tall = Path(td) / "tall_web.html"
            p_tall.write_text(tall_web_html, encoding="utf-8")
            rep_tall = api.render_and_audit_static(
                html_path=str(p_tall),
                size="1280x720",
                scale=1.0,
                full_page=True,
                layout_mode="web",
            )
            run0 = rep_tall["runs"][0]
            err_codes = [e["code"] for e in run0["errors"]]
            warn_codes = [w["code"] for w in run0["warnings"]]
            self.assertTrue(run0["viewport"]["full_page"])
            self.assertGreater(run0["viewport"]["audit_height"], 1200)
            self.assertIn("LOW_CONTRAST", err_codes)
            self.assertIn("TEXT_HORIZONTAL_OVERFLOW", err_codes)
            self.assertIn("PIXEL_LOW_CONTRAST", warn_codes)
            self.assertNotIn("TEXT_OVERLAP", err_codes)
            self.assertNotIn("SAFE_MARGIN_VIOLATION", err_codes)
            self.assertNotIn("ICON_HARDCODED_COLOR", warn_codes)
            self.assertNotIn("MULTIPLE_PRIMARY_CTAS", warn_codes)

            # Control: 2 Primary CTAs inside <main> hero must still trigger MULTIPLE_PRIMARY_CTAS
            p_dual_hero = Path(td) / "dual_hero_cta.html"
            p_dual_hero.write_text(
                tall_web_html.replace(
                    '<button type="button" class="cta-btn">立即开始</button>',
                    '<button type="button" class="cta-btn">立即开始</button><button type="button" class="cta-btn">次级主按钮</button>',
                ),
                encoding="utf-8",
            )
            rep_dual = api.render_and_audit_static(html_path=str(p_dual_hero), size="1280x720", scale=1.0, layout_mode="web")
            self.assertIn("MULTIPLE_PRIMARY_CTAS", [w["code"] for w in rep_dual["runs"][0]["warnings"]])

            # Interactive `--click-selectors` CLI end-to-end check
            p_inter = Path(td) / "interactive_drawers.html"
            p_inter.write_text(interactive_html, encoding="utf-8")
            proc = subprocess.run(
                [
                    sys.executable,
                    "-m",
                    "design_core.cli",
                    "audit",
                    str(p_inter),
                    "--size",
                    "1280x720",
                    "--scale",
                    "1.0",
                    "--layout-mode",
                    "web",
                    "--click-selectors",
                    "#openCartBtn,#openRiskBtn",
                ],
                cwd=str(REPO_ROOT),
                env={**dict(__import__("os").environ), "PYTHONPATH": str(REPO_ROOT / "packages")},
                capture_output=True,
                text=True,
                check=True,
            )
            inter_rep = json.loads(proc.stdout)
            inter_run = inter_rep["runs"][0]
            self.assertEqual(len(inter_run["interactive_audits"]), 2)
            self.assertEqual(inter_run["interactive_audits"][0]["selector"], "#openCartBtn")
            self.assertEqual(inter_run["interactive_audits"][0]["status"], "PASS")
            self.assertEqual(inter_run["interactive_audits"][1]["selector"], "#openRiskBtn")
            self.assertEqual(inter_run["interactive_audits"][1]["status"], "FAIL")
            risk_err_codes = [e["code"] for e in inter_run["interactive_audits"][1]["errors"]]
            self.assertIn("LOW_CONTRAST", risk_err_codes)
            self.assertIn("TEXT_OVERLAP", risk_err_codes)
            self.assertEqual(inter_rep["overall_status"], "FAIL")
            self.assertTrue(any(e.get("interaction_selector") == "#openRiskBtn" for e in inter_run["errors"]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
