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
    "generate_brand_tokens",
    "render_and_audit_static",
    "render_motion_preview",
    "sync_srt_timeline",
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
        for cmd in ("ingest", "query", "brand", "audit", "motion", "voice", "srt", "mcp", "studio"):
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


if __name__ == "__main__":
    unittest.main(verbosity=2)
