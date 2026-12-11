"""Unified `ads` CLI entrypoint for ai-design-skills."""

from __future__ import annotations

import subprocess
import sys
from typing import Dict, List

from . import __version__
from .paths import REPO_ROOT, SCRIPTS_DIR

SCRIPT_COMMANDS: Dict[str, str] = {
    "ingest": "ingest_assets.py",
    "query": "query_assets.py",
    "brand": "generate_brand.py",
    "audit": "render_and_audit.py",
    "pptx": "export_pptx.py",
    "motion": "render_motion.py",
    "voice": "build_voice_package.py",
    "srt": "sync_timeline_srt.py",
    "sync-templates": "sync_templates.py",
    "build-templates": "build_templates.py",
    "assemble": "assemble_blocks.py",
    "test": "self_test.py",
}

HELP_TEXT = f"""\
ads — Asset-Driven Designer Unified CLI (ai-design-skills v{__version__})

Usage:
  ads <command> [options...]

Commands:
  launch-kit  One-command Project-to-Launch-Kit Factory (OG + Arch + 5-slide PPTX/PDF + 4-card Carousel)
  wechat      Format Markdown into WeChat inline-style HTML + 750px long-image PNG + 2.35:1 headline cover
  ingest      Incrementally scan local/GitHub/video assets into SQLite + FTS5
  query       Multi-dimensional asset retrieval (FTS5 + CIE Lab ΔE + safe zones + Iconify)
  brand       Synthesize WCAG-verified 102-var Brand Tokens (--hex/--accent-hex/--bg-hex/--ink-hex/--font-style/--monochrome/--style)
  audit       Playwright DOM + pixel audit (--layout-mode poster|web, --full-page, --click-selectors, --all-slides, --auto-fix) & PNG/PDF/PPTX export
  pptx        Export HTML/CSS designs or multi-slide decks into natively editable .pptx
  motion      Deterministic code-motion renderer, Contact Sheet & -16dB SFX MP4/GIF export
  voice       Synthesize voiceover MP3 + exact SRT + TIMELINE_SPEC from plain text
  srt         Align existing .srt/.vtt/.json transcript into TIMELINE_SPEC + SFX cue sheet
  templates   List or semantically search master templates (--query / --category / --ratio)
  template    Federated local + remote template packs manager (`search` / `pull` / `packs`)
  build-templates  Compile templates_src/pages/*.src.html into standalone single-file templates
  assemble    Assemble multi-slide PPT / social carousels from 16 atomic block modules JSON
  build-docs  Sync templates, manifest, registry, brands & shared JS audit engine into docs/
  studio      Launch local dual-mode Visual Web Studio (http://127.0.0.1:8765)
  mcp         Start FastMCP stdio server for Claude Code / Cursor / Antigravity
  test        Run full-pipeline automated regression test suite (self_test.py)

Examples:
  ads launch-kit . --hex "#0D9488" --mode dark
  ads templates --category static
  ads build-docs
  ads query --query "tech hero" --type bg --ratio 16:9 --prefer-zone left-column
  ads brand --hex "#0D9488" --mode dark --name emerald_saas
  ads brand --hex "#1D3E6E" --mode light --neutral-temp paper --name riso_prussian_paper
  ads brand --hex "#4A5D3F" --accent-hex "#FF5500" --mode dark --neutral-temp graphite --name gorpcore_trail
  ads brand --hex "#C8A96A" --mode dark --monochrome --font-style serif --name luxury_champagne
  ads brand --hex "#1D4ED8" --accent-hex "#EAB308" --mode light --bg-hex "#F6F3EC" --ink-hex "#222726" --font-style sans --style neo-brutalism --name brutal_pop
  ads audit ./poster.html --size 1920x1080 --scale 2 --auto-fix --export png,pdf
  ads audit ./landing.html --size 1440x900 --full-page --layout-mode web --export png
  ads pptx ./slide_deck_master.html --brand editorial_minimal --out ./deck.pptx
  ads motion ./showreel.html --srt ./voice.srt --audio ./voice.mp3 --mix-sfx --export mp4
  ads mcp
"""


def main(argv: List[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help", "help"):
        print(HELP_TEXT)
        return 0

    subcmd = args[0].lower()
    rest = args[1:]

    if subcmd == "wechat":
        import argparse
        import json
        from . import api

        p = argparse.ArgumentParser(
            prog="ads wechat",
            description="Format Markdown into WeChat-safe inline-style HTML + optional 750px long PNG + 2.35:1 cover.",
        )
        p.add_argument("source", help="Path to a Markdown file (or raw Markdown text)")
        p.add_argument(
            "--theme",
            choices=[
                "editorial_serif",
                "tech_blueprint",
                "emerald_minimal",
                "vibrant_coral",
                "stone_monograph",
                "night_darkroom",
            ],
            default="editorial_serif",
            help="WeChat editorial reading theme (default: editorial_serif)",
        )
        p.add_argument("--hex", dest="hex_color", default=None, help="Optional custom brand accent hex color (WCAG auto-tuned)")
        p.add_argument("--account", default="AI Design Skills", help="Official Account name")
        p.add_argument("--author", default="编辑部", help="Author credit")
        p.add_argument("--issue", default=None, help="Optional issue badge text")
        p.add_argument("--cta-text", dest="cta_text", default=None, help="Optional footer CTA copy (defaults to neutral reading prompt)")
        p.add_argument(
            "--cover-variant",
            dest="cover_variant",
            choices=["auto", "editorial-photo", "card"],
            default="auto",
            help="Cover layout variant: auto|editorial-photo|card (default: auto)",
        )
        p.add_argument("--out-dir", "-o", default=None, help="Output directory")
        p.add_argument("--no-long-img", action="store_true", help="Skip 750px mobile long-image PNG export")
        p.add_argument("--no-cover", action="store_true", help="Skip 2.35:1 WeChat headline cover PNG export")
        p.add_argument("--scale", type=float, default=2.0, help="PNG HiDPI render scale (default: 2.0)")
        ns = p.parse_args(rest)
        try:
            res = api.render_wechat_article(
                markdown_source=ns.source,
                theme=ns.theme,
                hex_color=ns.hex_color,
                account_name=ns.account,
                author=ns.author,
                issue_label=ns.issue,
                cta_text=ns.cta_text,
                cover_variant=ns.cover_variant,
                out_dir=ns.out_dir,
                export_long_img=not ns.no_long_img,
                export_cover=not ns.no_cover,
                scale=ns.scale,
            )
            res_summary = {k: v for k, v in res.items() if k != "inline_html"}
            print(json.dumps(res_summary, ensure_ascii=False, indent=2))
            return 0
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
            return 1

    if subcmd == "launch-kit":
        import argparse
        import json
        from . import api

        p = argparse.ArgumentParser(
            prog="ads launch-kit",
            description="Generate a complete, bilingual Auto-Fix-verified Launch Kit from any repo, README, GitHub URL, or website URL.",
        )
        p.add_argument("source", nargs="?", default=".", help="Local repo, README, GitHub URL/slug, or website URL (default: .)")
        p.add_argument("--out-dir", "-o", default=None, help="Output directory for Launch Kit deliverables")
        p.add_argument("--brand", default="default_tech", help="Built-in brand preset name or token JSON path")
        p.add_argument("--hex", dest="hex_color", default=None, help="Optional anchor Hex color to synthesize WCAG brand tokens")
        p.add_argument("--mode", choices=["dark", "light"], default=None, help="Theme mode when --hex is specified")
        p.add_argument("--lang", choices=["auto", "en", "zh"], default="auto", help="Output language: auto|en|zh (default: auto)")
        p.add_argument("--with-video", action="store_true", help="Also generate TTS + SRT + Ambient BGM + -16dB SFX narrated promo MP4")
        p.add_argument("--no-ph", action="store_true", help="Skip Product Hunt 1270x760 3-slide gallery generation")
        p.add_argument("--no-changelog", action="store_true", help="Skip 9:16 Release Changelog infographic generation")
        p.add_argument("--zip", dest="make_zip", action="store_true", help="Package all generated launch assets into a release .zip archive")
        p.add_argument("--scale", type=float, default=2.0, help="PNG HiDPI render scale (default: 2.0)")
        p.add_argument("--provider", default="smart-local", help="Brief enrichment provider: smart-local|auto|gemini|openai|ollama")
        p.add_argument("--model", default=None, help="Optional LLM model override when --provider uses an LLM")
        p.add_argument("--base-url", default=None, help="Optional OpenAI-compatible or Ollama base URL")
        ns = p.parse_args(rest)
        try:
            res = api.generate_launch_kit(
                source=ns.source,
                out_dir=ns.out_dir,
                brand=ns.brand,
                hex_color=ns.hex_color,
                mode=ns.mode,
                lang=ns.lang,
                with_video=ns.with_video,
                with_ph=not ns.no_ph,
                with_changelog=not ns.no_changelog,
                make_zip=ns.make_zip,
                scale=ns.scale,
                provider=ns.provider,
                base_url=ns.base_url,
                model=ns.model,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        except Exception as exc:
            print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
            return 1

    if subcmd == "mcp":
        from .mcp_server import main as mcp_main

        return mcp_main()

    if subcmd == "template":
        import argparse
        import json
        from .packs import list_template_packs, pull_template_or_pack, search_templates

        if not rest or rest[0] in ("-h", "--help"):
            print(
                "Usage:\n"
                "  ads template search <keywords> [--category CAT] [--ratio RATIO] [--pack PACK] [--top-k K] [--local-only]\n"
                "  ads template pull <template_id_or_pack> [--dest-dir DIR] [--cache-dir DIR] [--no-verify-sha]\n"
                "  ads template packs\n"
            )
            return 0
        action = rest[0].lower()
        sub_args = rest[1:]
        if action == "packs":
            print(json.dumps(list_template_packs(), ensure_ascii=False, indent=2))
            return 0
        if action == "search":
            p = argparse.ArgumentParser(prog="ads template search")
            p.add_argument("query", nargs="*", help="Search keywords")
            p.add_argument("--category", "-c", default=None)
            p.add_argument("--ratio", "-r", default=None)
            p.add_argument("--pack", default=None)
            p.add_argument("--top-k", "-k", type=int, default=8)
            p.add_argument("--local-only", action="store_true")
            p.add_argument("--cache-dir", default=None)
            ns = p.parse_args(sub_args)
            q_str = " ".join(ns.query).strip() or None
            res = search_templates(
                query=q_str,
                category=ns.category,
                ratio=ns.ratio,
                pack_id=ns.pack,
                include_remote=not ns.local_only,
                top_k=ns.top_k,
                cache_dir=ns.cache_dir,
            )
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0
        if action == "pull":
            p = argparse.ArgumentParser(prog="ads template pull")
            p.add_argument("target", help="Template ID or Pack ID (e.g. saas_feature_matrix or pack-saas)")
            p.add_argument("--dest-dir", default=None)
            p.add_argument("--cache-dir", default=None)
            p.add_argument("--no-verify-sha", action="store_true")
            ns = p.parse_args(sub_args)
            try:
                res = pull_template_or_pack(
                    target=ns.target,
                    cache_dir=ns.cache_dir,
                    dest_dir=ns.dest_dir,
                    verify_sha256=not ns.no_verify_sha,
                )
            except KeyError as exc:
                print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
                return 1
            print(json.dumps(res, ensure_ascii=False, indent=2))
            return 0 if res.get("status") != "FAIL" else 1
        print(f"Unknown template action: {action!r}. Expected search, pull, or packs.", file=sys.stderr)
        return 2

    if subcmd == "templates":
        if any(flag in rest for flag in ("--query", "-q", "--ratio", "-r", "--has-media", "--is-motion", "--top-k", "-k", "--include-remote")):
            script_path = SCRIPTS_DIR / "query_templates.py"
            return subprocess.call([sys.executable, str(script_path), *rest])
        import json
        from .registry import list_templates

        cat = None
        if "--category" in rest:
            idx = rest.index("--category")
            if idx + 1 < len(rest):
                cat = rest[idx + 1]
        print(json.dumps({"templates": list_templates(category=cat)}, ensure_ascii=False, indent=2))
        return 0

    if subcmd == "build-docs":
        import json
        from .registry import sync_docs_bundle

        print(json.dumps(sync_docs_bundle(), ensure_ascii=False, indent=2))
        return 0

    if subcmd == "studio":
        server_py = REPO_ROOT / "web_studio" / "server.py"
        if not server_py.exists():
            print(f"Error: Web Studio server not found at {server_py}", file=sys.stderr)
            return 1
        return subprocess.call([sys.executable, str(server_py), *rest])

    if subcmd in SCRIPT_COMMANDS:
        script_path = SCRIPTS_DIR / SCRIPT_COMMANDS[subcmd]
        if not script_path.exists():
            print(f"Error: Script not found at {script_path}", file=sys.stderr)
            return 1
        return subprocess.call([sys.executable, str(script_path), *rest])

    print(f"Unknown command: '{subcmd}'. Run `ads --help` for available commands.", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
