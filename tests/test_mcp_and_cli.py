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
                        "scale": 1.0,
                    },
                )
            )
            data = _extract_json(raw)
            self.assertEqual(data["status"], "PASS")
            self.assertEqual(data["total_audit_errors"], 0)
            arts = data["artifacts"]
            self.assertTrue(Path(arts["og_card_png"]).exists())
            self.assertTrue(Path(arts["architecture_png"]).exists())
            self.assertTrue(Path(arts["deck_html"]).exists())
            self.assertTrue(Path(arts["deck_pptx"]).exists())
            self.assertTrue(Path(arts["deck_pdf"]).exists())
            self.assertEqual(len(arts["social_carousel_pngs"]), 4)
            for p in arts["social_carousel_pngs"]:
                self.assertTrue(Path(p).exists())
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
