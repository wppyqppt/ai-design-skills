#!/usr/bin/env python3
"""
Asset-Driven Designer — Full-Pipeline Automated Regression Test Suite (`self_test.py`).

Runs end-to-end validation in an isolated temporary directory without mutating repository state:
  1. Metadata & Schema Integrity (SKILL.md YAML, source_registry.yaml, brands/*.json)
  2. Asset Ingestion & MD5 Incremental Deduplication (ingest_assets.py)
  3. Multi-Dimensional Asset Query (query_assets.py: FTS5 + CIE Lab + Safe Zones + SVG currentColor)
  4. All 4 Static Templates DOM + Refactoring UI Audit (render_and_audit.py)
  5. Brand Override + Multi-Size Batch Export (poster_swiss_grid.html --brand editorial_minimal --multi-size 16:9,9:16)
  6. Deterministic Motion Showreel Audit + Bit-Identical Check + Contact Sheet (render_motion.py)
  7. SRT Voiceover Beat Alignment & Restrained SFX Cue Sheet (sync_timeline_srt.py)

Exits 0 if every check passes; exits 1 if any check fails.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Tuple

import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPTS_DIR.parent
TEMPLATES_DIR = SKILL_ROOT / "templates"
BRANDS_DIR = SKILL_ROOT / "brands"
LIBRARY_DIR = SKILL_ROOT / "assets" / "library"


@dataclass
class CheckResult:
    name: str
    passed: bool
    duration_sec: float
    detail: str


def run_cli(cmd: List[str], timeout: int = 120) -> Tuple[int, str, str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return proc.returncode, proc.stdout, proc.stderr


def run_check(name: str, fn: Callable[[], str]) -> CheckResult:
    t0 = time.perf_counter()
    try:
        detail = fn()
        return CheckResult(name=name, passed=True, duration_sec=time.perf_counter() - t0, detail=detail)
    except Exception as exc:
        return CheckResult(name=name, passed=False, duration_sec=time.perf_counter() - t0, detail=str(exc))


def main() -> int:
    results: List[CheckResult] = []

    with tempfile.TemporaryDirectory(prefix="ads_selftest_") as tmp_str:
        tmp_dir = Path(tmp_str)
        tmp_db = tmp_dir / "test_assets.db"
        exports_dir = tmp_dir / "exports"
        motion_dir = tmp_dir / "motion_exports"

        # ------------------------------------------------------------------
        # 1. Metadata & Brand Token Schema Check
        # ------------------------------------------------------------------
        def check_metadata() -> str:
            skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---\n", skill_md, flags=re.S)
            assert m, "SKILL.md missing YAML frontmatter"
            fm = yaml.safe_load(m.group(1))
            assert fm.get("name") == "asset-driven-designer", f"Unexpected skill name: {fm.get('name')}"
            assert len(str(fm.get("description", ""))) > 30, "SKILL.md description too short"

            reg = yaml.safe_load((SKILL_ROOT / "references" / "source_registry.yaml").read_text(encoding="utf-8"))
            assert "local_roots" in reg and "external_apis" in reg, "source_registry.yaml missing keys"

            brand_files = sorted(BRANDS_DIR.glob("*.json"))
            assert len(brand_files) >= 3, f"Expected >= 3 brand tokens, found {len(brand_files)}"
            for bp in brand_files:
                data = json.loads(bp.read_text(encoding="utf-8"))
                css_vars = data.get("css_variables", {})
                assert len(css_vars) >= 80, f"{bp.name} has too few CSS vars ({len(css_vars)})"
                for req in ("--bg-canvas", "--text-primary", "--accent-primary", "--elevation-1", "--ease-enter"):
                    assert req in css_vars, f"{bp.name} missing required var {req}"
            return f"YAML valid, {len(brand_files)} brands validated"

        results.append(run_check("1. Metadata & Brand Schemas", check_metadata))

        # ------------------------------------------------------------------
        # 2. Asset Ingestion & MD5 Incremental Skip
        # ------------------------------------------------------------------
        def check_ingest() -> str:
            cmd = [
                sys.executable, str(SCRIPTS_DIR / "ingest_assets.py"),
                "--local-dir", str(LIBRARY_DIR),
                "--db", str(tmp_db),
            ]
            rc1, out1, err1 = run_cli(cmd)
            assert rc1 == 0, f"ingest_assets.py failed: {err1}"
            d1 = json.loads(out1)
            assert d1["local"]["errors"] == 0, f"Ingestion had errors: {d1}"
            assert d1["total_assets_in_db"] >= 5, f"Expected >= 5 assets, got {d1['total_assets_in_db']}"

            rc2, out2, err2 = run_cli(cmd)
            assert rc2 == 0, f"Second ingest run failed: {err2}"
            d2 = json.loads(out2)
            assert d2["local"]["inserted_or_updated"] == 0, f"Expected 0 re-writes on unchanged files: {d2}"
            assert d2["local"]["skipped_unchanged"] == d1["local"]["scanned"], f"MD5 skip mismatch: {d2}"
            return f"ingested={d1['total_assets_in_db']}, md5_skipped={d2['local']['skipped_unchanged']}"

        results.append(run_check("2. Asset Ingest & MD5 Skip", check_ingest))

        # ------------------------------------------------------------------
        # 3. Multi-Dimensional Query CLI
        # ------------------------------------------------------------------
        def check_query() -> str:
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "query_assets.py"),
                "--db", str(tmp_db),
                "--query", "tech hero",
                "--type", "bg",
                "--ratio", "16:9",
                "--prefer-zone", "left-column",
                "--target-hex", "#0F172A",
                "--brightness", "dark",
                "--top-k", "3",
            ])
            assert rc == 0, f"query_assets.py failed: {err}"
            d = json.loads(out)
            assert d["returned"] >= 1, "No bg candidates returned"
            top = d["results"][0]
            assert top["best_safe_zone"], "Missing best_safe_zone"
            assert len(top["dominant_hex_list"]) >= 1, "Missing dominant_hex_list"
            assert top["score"] > 0.5, f"Unexpectedly low top score: {top['score']}"

            rc_i, out_i, err_i = run_cli([
                sys.executable, str(SCRIPTS_DIR / "query_assets.py"),
                "--db", str(tmp_db),
                "--type", "icon",
                "--current-color",
                "--top-k", "3",
            ])
            assert rc_i == 0, f"Icon query failed: {err_i}"
            di = json.loads(out_i)
            assert di["returned"] >= 1 and di["results"][0]["supports_current_color"] is True, "SVG currentColor query failed"
            return f"bg_top_score={top['score']} (zone={top['best_safe_zone']}), icons_found={di['returned']}"

        results.append(run_check("3. Multi-Dim Asset Query", check_query))

        # ------------------------------------------------------------------
        # 4. Auto-Discovered Static Templates Audit from templates/manifest.json
        # ------------------------------------------------------------------
        manifest_data = json.loads((TEMPLATES_DIR / "manifest.json").read_text(encoding="utf-8"))
        static_cases = [
            (
                tpl["file"],
                v["size"],
                v.get("query"),
                v.get("layout_mode") or ("web" if str(tpl.get("ratio", "")).upper() == "WEB" else None),
                bool(v.get("full_page", False)),
                v.get("click_selectors"),
            )
            for tpl in manifest_data.get("templates", [])
            if tpl.get("category") == "static"
            for v in tpl.get("audit_views", [])
        ]
        assert len(static_cases) >= 11, f"Expected >= 11 static audit views in manifest.json, got {len(static_cases)}"

        def check_static_templates() -> str:
            checked = 0
            for tpl_name, sz, qs, layout_mode, full_page, click_selectors in static_cases:
                cmd = [
                    sys.executable, str(SCRIPTS_DIR / "render_and_audit.py"),
                    str(TEMPLATES_DIR / tpl_name),
                    "--size", sz,
                    "--scale", "1",
                ]
                if qs:
                    cmd += ["--query-string", qs]
                if layout_mode:
                    cmd += ["--layout-mode", str(layout_mode)]
                if full_page:
                    cmd += ["--full-page"]
                if click_selectors:
                    cmd += ["--click-selectors", str(click_selectors)]
                rc, out, err = run_cli(cmd, timeout=90)
                assert rc == 0, f"{tpl_name} ({qs}) crashed: {err}"
                rep = json.loads(out)
                assert rep["overall_status"] == "PASS" and rep["total_errors"] == 0, (
                    f"{tpl_name} ({qs}) failed audit: {rep['runs'][0]['errors']}"
                )
                checked += 1
            return f"{checked}/{len(static_cases)} static template views PASS (0 errors)"

        results.append(run_check(f"4. Static Templates Audit (x{len(static_cases)})", check_static_templates))

        # ------------------------------------------------------------------
        # 5. Brand Switch + Multi-Size Export (16:9 & 9:16)
        # ------------------------------------------------------------------
        def check_brand_multisize() -> str:
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "render_and_audit.py"),
                str(TEMPLATES_DIR / "poster_swiss_grid.html"),
                "--brand", "editorial_minimal",
                "--multi-size", "16:9,9:16",
                "--scale", "1",
                "--export", "png",
                "--out-dir", str(exports_dir),
            ], timeout=120)
            assert rc == 0, f"Multi-size render failed: {err}"
            rep = json.loads(out)
            assert rep["overall_status"] == "PASS" and rep["total_errors"] == 0, f"Multi-size errors: {rep}"
            assert len(rep["runs"]) == 2, f"Expected 2 viewport runs, got {len(rep['runs'])}"
            for run in rep["runs"]:
                assert run["exports"] and Path(run["exports"][0]["path"]).exists(), f"Missing PNG export in {run['ratio']}"
            return "editorial_minimal 16:9 & 9:16 PASS + PNGs verified"

        results.append(run_check("5. Brand Override & Multi-Size", check_brand_multisize))

        # ------------------------------------------------------------------
        # 6. Motion Showreel Determinism + Keyframe Audit + Contact Sheet
        # ------------------------------------------------------------------
        def check_motion_showreel() -> str:
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "render_motion.py"),
                str(TEMPLATES_DIR / "motion_showreel_master.html"),
                "--size", "1280x720",
                "--samples", "6",
                "--out-dir", str(motion_dir),
                "--prefix", "selftest_motion",
            ], timeout=120)
            assert rc == 0, f"render_motion.py failed: {err}"
            rep = json.loads(out)
            assert rep["determinism"]["passed"] is True, f"Determinism check failed: {rep['determinism']}"
            assert rep["overall_status"] == "PASS" and rep["total_errors"] == 0, f"Motion audit failed: {rep}"
            assert not rep["black_frame_flags"], f"Black frames detected: {rep['black_frame_flags']}"
            assert Path(rep["contact_sheet"]).exists(), "Contact sheet PNG not created"
            return (
                f"determinism=PASS (diff={rep['determinism'].get('mean_abs_pixel_diff')}), "
                f"shots={len(rep['keyframe_audits'])}, contact_sheet OK"
            )

        results.append(run_check("6. Motion Determinism & Sheet", check_motion_showreel))

        # ------------------------------------------------------------------
        # 7. SRT Beat Alignment & Restrained SFX Cue Sheet
        # ------------------------------------------------------------------
        def check_srt_sync() -> str:
            sample_srt = tmp_dir / "sample.srt"
            sample_srt.write_text(
                "1\n00:00:00,200 --> 00:00:02,000\n第一段开场介绍。\n\n"
                "2\n00:00:02,500 --> 00:00:04,800\n第二段核心数据展示。\n\n"
                "3\n00:00:05,300 --> 00:00:07,200\n第三段行动号召落版。\n",
                encoding="utf-8",
            )
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "sync_timeline_srt.py"),
                str(sample_srt),
                "--fps", "30",
            ])
            assert rc == 0, f"sync_timeline_srt.py failed: {err}"
            spec = json.loads(out)
            assert len(spec["shots"]) == 3, f"Expected 3 shots, got {len(spec['shots'])}"
            assert len(spec["subtitles"]) == 3, f"Expected 3 subtitles, got {len(spec['subtitles'])}"
            assert len(spec["sfx_cues"]) >= 2, f"Expected >= 2 SFX cues, got {spec['sfx_cues']}"
            assert spec["duration"] > 7.5, f"Unexpected duration: {spec['duration']}"
            return f"duration={spec['duration']}s, shots={len(spec['shots'])}, sfx_cues={len(spec['sfx_cues'])}"

        results.append(run_check("7. SRT Beat Sync & SFX Cues", check_srt_sync))

        # ------------------------------------------------------------------
        # 8. Brand Token Generator (M04) + Procedural SFX Synthesis (M07)
        # ------------------------------------------------------------------
        def check_brand_and_sfx() -> str:
            brand_out = tmp_dir / "brands_gen"
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "generate_brand.py"),
                "--hex", "#0D9488", "--mode", "dark", "--name", "ci_teal", "--out-dir", str(brand_out),
            ])
            assert rc == 0, f"generate_brand.py failed: {err}"
            d = json.loads(out)
            assert d["status"] == "PASS" and d["css_variable_count"] >= 90, f"Brand gen check failed: {d}"
            assert Path(d["json_path"]).exists() and Path(d["preview_path"]).exists(), "Brand outputs missing"

            # Verify procedural SFX synthesizer produces valid non-empty WAV
            sys.path.insert(0, str(SCRIPTS_DIR))
            from render_motion import synthesize_sfx_wav  # noqa: E402
            sfx_wav = tmp_dir / "test_whoosh.wav"
            synthesize_sfx_wav("air_whoosh_clean", sfx_wav)
            assert sfx_wav.exists() and sfx_wav.stat().st_size > 10000, "SFX WAV synthesis failed"
            return f"brand_vars={d['css_variable_count']} WCAG=PASS, sfx_wav={sfx_wav.stat().st_size // 1024}KB"

        results.append(run_check("8. Brand Gen & SFX Synth", check_brand_and_sfx))

        # ------------------------------------------------------------------
        # 9. Auto-Fix Self-Healing (M10) & Editable PPTX Export (M11)
        # ------------------------------------------------------------------
        def check_autofix_and_pptx() -> str:
            broken = tmp_dir / "broken_selftest.html"
            healed = tmp_dir / "healed_selftest.html"
            broken.write_text(
                """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8"><style>
                * { box-sizing: border-box; margin: 0; padding: 0; }
                body { width: 1280px; height: 720px; background: #070B14; font-family: sans-serif; position: relative; overflow: hidden; }
                .t1 { position: absolute; left: 6px; top: 6px; color: #1E293B; font-size: 40px; line-height: 1.9; font-weight: 700; }
                .t2 { position: absolute; left: 120px; top: 200px; width: 180px; white-space: nowrap; color: #F8FAFC; font-size: 26px; overflow: hidden; }
                </style></head><body>
                  <h1 class="t1">边缘低对比标题</h1>
                  <div class="t2">这是一段故意横向溢出的超长单行文本测试</div>
                </body></html>""",
                encoding="utf-8",
            )
            rc, out, err = run_cli([
                sys.executable, str(SCRIPTS_DIR / "render_and_audit.py"),
                str(broken), "--size", "1280x720", "--scale", "1",
                "--auto-fix", "--max-fix-rounds", "4", "--fixed-html-out", str(healed),
            ], timeout=90)
            assert rc == 0, f"Auto-Fix crashed: {err}"
            af_rep = json.loads(out)
            assert af_rep["overall_status"] == "PASS" and af_rep["total_errors"] == 0, f"Auto-Fix did not heal: {af_rep}"
            assert af_rep["runs"][0]["auto_fix"]["healed"] is True and healed.exists(), "Auto-Fix trace invalid"

            pptx_out = tmp_dir / "selftest_deck.pptx"
            rc2, out2, err2 = run_cli([
                sys.executable, str(SCRIPTS_DIR / "export_pptx.py"),
                str(TEMPLATES_DIR / "slide_deck_master.html"),
                "--out", str(pptx_out),
            ], timeout=90)
            assert rc2 == 0, f"export_pptx.py failed: {err2}"
            p_rep = json.loads(out2)
            assert p_rep["slides_exported"] == 3 and p_rep["total_editable_textboxes"] >= 30 and pptx_out.exists(), f"PPTX invalid: {p_rep}"
            return f"auto_fix={af_rep['runs'][0]['auto_fix']['initial_errors']}->0, pptx=3 slides/{p_rep['total_editable_textboxes']} textboxes"

        results.append(run_check("9. Auto-Fix & Editable PPTX", check_autofix_and_pptx))

    # ----------------------------------------------------------------------
    # Summary Table
    # ----------------------------------------------------------------------
    print("\n" + "=" * 86)
    print(f"{'CHECK':<34} | {'STATUS':<6} | {'TIME':>6} | DETAILS")
    print("-" * 86)
    failed = 0
    for r in results:
        status = "PASS" if r.passed else "FAIL"
        if not r.passed:
            failed += 1
        print(f"{r.name:<34} | {status:<6} | {r.duration_sec:>5.2f}s | {r.detail}")
    print("=" * 86)
    print(f"SUMMARY: {len(results) - failed}/{len(results)} PASSED" + ("" if failed == 0 else f" ({failed} FAILED)"))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
