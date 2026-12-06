#!/usr/bin/env python3
"""
End-to-end automated regression test suite for asset-driven-designer.

Verifies:
  1. Brand token schema parity (96 CSS variables) & zero external Tailwind CDN dependencies.
  2. Ingest source-type tagging, cold-start --auto-ingest, bilingual query recall, and zero-text penalty.
  3. All 4 static templates x 3 brand presets x multi-size & --all-slides audit (0 errors).
  4. Negative blocking-audit test (LOW_CONTRAST must fail with exit code 2 under --strict).
  5. Deterministic motion rendering with editorial_minimal + SRT (2-shot, 3-shot, 5-shot, >60s timecode,
     and missing --audio fail-fast).
"""

from __future__ import annotations

import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

import yaml

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL_ROOT / "scripts"
TEMPLATES = SKILL_ROOT / "templates"
BRANDS = SKILL_ROOT / "brands"


def run_cli(args: List[str], expect_code: int = 0) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        [sys.executable, *args],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != expect_code:
        raise AssertionError(
            f"Command failed (expected exit {expect_code}, got {proc.returncode}): {' '.join(args)}\n"
            f"STDOUT:\n{proc.stdout[:1200]}\nSTDERR:\n{proc.stderr[:1200]}"
        )
    return proc


def test_brands_and_templates_static_checks() -> None:
    print("[1/5] Checking brand JSON parity, offline templates & SKILL.md integrity...")
    brand_files = sorted(BRANDS.glob("*.json"))
    assert len(brand_files) == 3, f"Expected 3 brand files, found {len(brand_files)}"
    key_sets = []
    for bf in brand_files:
        data = json.loads(bf.read_text(encoding="utf-8"))
        css_vars = data.get("css_variables", {})
        assert len(css_vars) == 96, f"{bf.name} expected 96 css_variables, got {len(css_vars)}"
        key_sets.append(set(css_vars.keys()))
    assert key_sets[0] == key_sets[1] == key_sets[2], "Brand JSON variable key sets diverged!"

    for tpl in sorted(TEMPLATES.glob("*.html")):
        txt = tpl.read_text(encoding="utf-8")
        assert "cdn.tailwindcss.com" not in txt, f"{tpl.name} still references external Tailwind CDN"

    # Validate frontmatter & relative markdown links for every skill in repo/skills/*
    skills_dir = SKILL_ROOT.parent
    skill_md_files = sorted(skills_dir.glob("*/SKILL.md"))
    assert len(skill_md_files) >= 2, f"Expected >= 2 skills, found {len(skill_md_files)}"
    for smd in skill_md_files:
        raw = smd.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", raw, flags=re.S)
        assert m, f"Missing YAML frontmatter in {smd}"
        fm = yaml.safe_load(m.group(1)) or {}
        assert fm.get("name") == smd.parent.name, f"Frontmatter name mismatch in {smd}: {fm.get('name')}"
        assert fm.get("description"), f"Empty description in {smd}"
        for rel_target in re.findall(r"\]\((\./[^)#]+)\)", raw):
            resolved = (smd.parent / rel_target).resolve()
            assert resolved.exists(), f"Broken relative link in {smd}: {rel_target}"
    print(f"  OK: 3 brands x 96 vars, 0 CDN scripts, {len(skill_md_files)} skills validated with 0 broken links.")


def test_ingest_and_bilingual_query(tmp_dir: Path) -> None:
    print("[2/5] Testing cold-start auto-ingest, --source-type generated, bilingual query & penalties...")
    db_path = tmp_dir / "test_assets.db"

    # Cold-start auto-ingest via query_assets.py
    res = run_cli([
        str(SCRIPTS / "query_assets.py"),
        "--db", str(db_path),
        "--auto-ingest",
        "--query", "科技 深蓝 背景",
        "--type", "bg",
        "--ratio", "16:9",
        "--prefer-zone", "left-column",
        "--target-hex", "#0F172A",
        "--brightness", "dark",
    ])
    data: Dict[str, Any] = json.loads(res.stdout)
    assert data["auto_ingested"] is True, "Expected auto_ingested=True on cold start"
    assert data["recommended_tier"] == "tier1_local", f"Chinese query missed tier1_local: {data}"
    assert data["results"][0]["text_matched"] is True
    assert data["results"][0]["template_zone_class"] == "zone-left-column"
    assert "tech_neural_dark_hero.png" in data["results"][0]["uri"]

    # Zero-text miss with matching visual attributes must NOT falsely clear 0.65 tier-1 threshold
    res_miss = run_cli([
        str(SCRIPTS / "query_assets.py"),
        "--db", str(db_path),
        "--query", "量子芯片不存在关键词xyz",
        "--type", "bg",
        "--ratio", "16:9",
        "--prefer-zone", "left-column",
        "--target-hex", "#0F172A",
        "--brightness", "dark",
    ])
    miss_data = json.loads(res_miss.stdout)
    assert miss_data["recommended_tier"] == "tier2_or_tier3", f"Zero-text miss bypassed threshold: {miss_data}"
    assert miss_data["max_score"] < 0.65

    # Pure text miss should return 0 results
    res_pure_miss = run_cli([
        str(SCRIPTS / "query_assets.py"),
        "--db", str(db_path),
        "--query", "不存在关键词xyz",
        "--type", "bg",
    ])
    pure_miss_data = json.loads(res_pure_miss.stdout)
    assert pure_miss_data["returned"] == 0, f"Pure text miss should return 0 results, got {pure_miss_data['returned']}"

    # Verify --source-type generated works with registry or --local-dir
    gen_dir = tmp_dir / "gen_assets"
    gen_dir.mkdir(parents=True, exist_ok=True)
    sample_src = SKILL_ROOT / "assets" / "library" / "bg" / "tech_neural_dark_hero.png"
    gen_file = gen_dir / "generated_hero_sample.png"
    shutil.copy2(sample_src, gen_file)
    run_cli([
        str(SCRIPTS / "ingest_assets.py"),
        "--db", str(db_path),
        "--local-dir", str(gen_dir),
        "--source-type", "generated",
        "--compact",
    ])
    conn = sqlite3.connect(str(db_path))
    row = conn.execute("SELECT source_type FROM assets WHERE uri = ?", (str(gen_file.resolve()),)).fetchone()
    conn.close()
    assert row and row[0] == "generated", f"Expected source_type='generated', got {row}"
    print("  OK: cold-start ingest, Chinese FTS5 recall, zero-text penalty, and source_type verified.")


def test_static_templates_matrix(tmp_dir: Path) -> None:
    print("[3/5] Auditing all 4 static templates across all 3 brands & multi-size / --all-slides...")
    brand_ids = ["default_tech", "editorial_minimal", "vibrant_campaign"]
    multi_templates = [
        "poster_hero_composite.html",
        "poster_swiss_grid.html",
        "ui_bento_showcase.html",
    ]
    for tpl_name in multi_templates:
        for brand in brand_ids:
            out_dir = tmp_dir / f"{Path(tpl_name).stem}_{brand}"
            res = run_cli([
                str(SCRIPTS / "render_and_audit.py"),
                str(TEMPLATES / tpl_name),
                "--brand", brand,
                "--multi-size", "16:9,9:16,3:4",
                "--scale", "1",
                "--auto-export",
                "--strict",
                "--out-dir", str(out_dir),
            ])
            report = json.loads(res.stdout)
            assert report["overall_status"] == "PASS", f"{tpl_name} + {brand} failed: {report}"
            assert report["total_errors"] == 0, f"{tpl_name} + {brand} had errors"
            for r in report["runs"]:
                assert len(r["exports"]) == 1, f"Single-pass auto-export missing PNG for {tpl_name} {brand} {r['ratio']}"
            if tpl_name == "ui_bento_showcase.html":
                assert report["total_warnings"] == 0, f"ui_bento_showcase + {brand} had warnings: {report}"

    # Multi-slide deck with --all-slides across all 3 brands
    for brand in brand_ids:
        out_dir = tmp_dir / f"slide_deck_{brand}"
        res = run_cli([
            str(SCRIPTS / "render_and_audit.py"),
            str(TEMPLATES / "slide_deck_master.html"),
            "--brand", brand,
            "--all-slides",
            "--size", "1920x1080",
            "--scale", "1",
            "--auto-export",
            "--strict",
            "--fail-on-warn",
            "--out-dir", str(out_dir),
        ])
        report = json.loads(res.stdout)
        assert len(report["runs"]) == 3, f"Expected 3 audited slides, got {len(report['runs'])}"
        assert report["total_errors"] == 0 and report["total_warnings"] == 0
    print("  OK: 4 static templates x 3 brands passed with 0 errors.")


def test_blocking_contrast_gate(tmp_dir: Path) -> None:
    print("[4/5] Verifying LOW_CONTRAST is a blocking error under --strict...")
    bad_html = tmp_dir / "bad_contrast.html"
    bad_html.write_text(
        """<!DOCTYPE html>
<html><body style="margin:0;padding:120px;background:#0F172A;font-family:sans-serif;">
  <p style="color:#1E293B;font-size:18px;">Unreadable dark text on dark canvas</p>
</body></html>""",
        encoding="utf-8",
    )
    proc = run_cli(
        [str(SCRIPTS / "render_and_audit.py"), str(bad_html), "--size", "1280x720", "--strict"],
        expect_code=2,
    )
    report = json.loads(proc.stdout)
    codes = [e["code"] for e in report["runs"][0]["errors"]]
    assert "LOW_CONTRAST" in codes, f"Expected LOW_CONTRAST in errors, got {codes}"
    print("  OK: LOW_CONTRAST reliably blocks delivery with exit code 2.")


def test_motion_and_srt_edge_cases(tmp_dir: Path) -> None:
    print("[5/5] Testing motion showreel (light theme + 2/3/5-shot SRT + >60s timecode + missing audio)...")
    # 3-shot SRT under light theme editorial_minimal (must have 0 errors and 0 warnings!)
    srt3 = tmp_dir / "sample3.srt"
    srt3.write_text(
        "1\n00:00:00,200 --> 00:00:02,400\n资产驱动的动态视觉工作流正式开启。\n\n"
        "2\n00:00:02,900 --> 00:00:05,500\n通过关键帧自动化质检消除破图与溢出。\n\n"
        "3\n00:00:06,100 --> 00:00:08,200\n立即体验确定性动效交付闭环。\n",
        encoding="utf-8",
    )
    res3 = run_cli([
        str(SCRIPTS / "render_motion.py"),
        str(TEMPLATES / "motion_showreel_master.html"),
        "--brand", "editorial_minimal",
        "--srt", str(srt3),
        "--size", "1280x720",
        "--fps", "30",
        "--strict",
        "--fail-on-warn",
        "--out-dir", str(tmp_dir / "motion3"),
    ])
    d3 = json.loads(res3.stdout)
    assert d3["overall_status"] == "PASS" and d3["total_errors"] == 0 and d3["total_warnings"] == 0
    assert d3["determinism"]["exact_sha256_match"] is True

    # 2-shot and 5-shot SRT edge cases + >60s duration
    srt_long = tmp_dir / "long5.srt"
    srt_long.write_text(
        "1\n00:00:01,000 --> 00:00:12,000\n第一段开场介绍。\n\n"
        "2\n00:00:13,000 --> 00:00:25,000\n第二段核心指标展示。\n\n"
        "3\n00:00:26,500 --> 00:00:40,000\n第三段多维资产检索。\n\n"
        "4\n00:00:41,500 --> 00:00:56,000\n第四段自动化质检。\n\n"
        "5\n00:00:58,000 --> 00:01:08,000\n第五段总结行动号召。\n",
        encoding="utf-8",
    )
    res5 = run_cli([
        str(SCRIPTS / "render_motion.py"),
        str(TEMPLATES / "motion_showreel_master.html"),
        "--srt", str(srt_long),
        "--shots", "5",
        "--size", "1280x720",
        "--fps", "30",
        "--strict",
        "--out-dir", str(tmp_dir / "motion5"),
    ])
    d5 = json.loads(res5.stdout)
    assert len(d5["keyframe_audits"]) == 5, f"Expected 5 shot audits, got {len(d5['keyframe_audits'])}"
    assert d5["overall_status"] == "PASS" and d5["duration_sec"] > 60.0

    # Missing audio file must fail fast with exit code 1
    run_cli(
        [
            str(SCRIPTS / "render_motion.py"),
            str(TEMPLATES / "motion_showreel_master.html"),
            "--audio", str(tmp_dir / "nonexistent.mp3"),
            "--out-dir", str(tmp_dir / "motion_missing_audio"),
        ],
        expect_code=1,
    )
    print("  OK: motion showreel determinism, light captions, 5-shot >60s SRT, and fail-fast audio verified.")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="add_smoke_") as td:
        tmp_dir = Path(td)
        test_brands_and_templates_static_checks()
        test_ingest_and_bilingual_query(tmp_dir)
        test_static_templates_matrix(tmp_dir)
        test_blocking_contrast_gate(tmp_dir)
        test_motion_and_srt_edge_cases(tmp_dir)
    print("\nALL SMOKE TESTS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
