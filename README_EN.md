# AI Design Skills v2.4

[中文文档](./README.md) · **English**

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38BDF8.svg)](./LICENSE)
[![Version: 2.4.0](https://img.shields.io/badge/Version-2.4.0-10B981.svg)](https://github.com/wppyqppt/ai-design-skills/releases)

Open-source **one-command Launch Kit factory (`ads launch-kit`), WeChat Official Account publishing engine (`ads wechat`), asset-driven visual design, federated open-source asset vault (250 bundled local assets + 14 GitHub repos + 6 external APIs), 24 offline masters (20 static + 4 motion), 6 built-in brand presets, 16-block atomic deck assembler, deterministic code-motion, Auto-Fix visual auditing, and editable PPTX engine** built for AI Coding Agents (**Antigravity / Claude Code / Cursor / Codex**), featuring a **zero-build Visual Web Studio** and an **Antigravity SEP-1865 MCP App**.

- ✨ **What's New in v2.4**:
  - **24 Offline Masters (20 Static + 4 Motion)**: Adds **CAD Swimlane Architecture (`cad_swimlane_architecture.html`)**, **Science Dual-Axis Infographic (`science_dual_axis_infographic.html`)**, **Living Brand Spec Doc (`brand_spec_living_doc.html`)**, **Luxury Monograph Poster (`poster_luxury_monograph.html`)**, and **Canvas Camera Motion Master (`motion_canvas_camera_master.html`)**.
  - **6 Built-In Brand Presets & Ecological Token Synthesis**: Adds `celadon_day`, `celadon_night`, and `riotgrid_brutal` presets; upgrades `design_core.color` & `tokens` with multi-background WCAG contrast healing, ecological tertiary hue computation, and tinted neutral ramps.
  - **250 Bundled Local Assets & Stratified Search**: Adds **40 avant-garde vector graphics** (Bauhaus ×10, HUD telemetry ×10, Ortho engineering drawings ×10, Y2K ×10) and expands the icon library to **162 SVGs**, paired with stratified text matching and icon-family filtering in `query_assets.py`.
  - **Edge-Noise-Trimmed Pixel Audit & Frame Determinism**: Enhances pixel contrast sampling with edge-noise trimming & ring filtering, plus double-render frame determinism checks and SFX cue normalization for motion exports.
- 📝 **WeChat Official Account Publishing Studio (`ads wechat` + MCP `render_wechat_article`)**: Converts Markdown into 100% WeChat-safe inline-style HTML (zero external `<style>` / CSS vars, one-click rich copy directly into `mp.weixin.qq.com`), plus `750px` full-page mobile long-image PNG and paired `2.35:1` (`900×383 @2x`) headline cover.
- 🚀 **One-Command Launch Kit Factory (`ads launch-kit`)**: Point at any local repository, `README.md`, or GitHub URL to generate an Auto-Fix-verified launch package in seconds: **96-var WCAG Brand Tokens + 1200×630 OG Card + 1920×1080 9-Node System Architecture Diagram + 5-Slide Native Editable `.pptx` / Vector `.pdf` + 4-Card 3:4 Social Carousel + Interactive Review Board** (plus optional `--with-video` narrated CLI typewriter MP4 with procedural BGM ducking). Available across CLI (`ads launch-kit`), MCP (`generate_launch_kit`), and Web Studio (`POST /api/launch-kit`).
- 🌐 **Live Online Playground (GitHub Pages)**: https://wppyqppt.github.io/ai-design-skills/ — zero-install access to **24 offline templates** (20 static + 4 deterministic motion: 16:9 Showreel, 9:16 Vertical Shorts, 16:9 CLI Typewriter Demo, 16:9 Canvas Camera Master) with live search & category filters, **6 built-in brand presets**, **250 bundled zero-copyright assets**, **One-Command Launch Kit Panel**, **AI One-Sentence Design Copilot Bar**, dynamic `[data-slot]` live editing, 6% safe-margin guides, Auto-Fix, Brand Synthesizer, and narrated motion timeline with procedural BGM ducking.
- 🧩 **Antigravity MCP App (`Design Studio`)**: Opens an interactive side-pane / sidebar Design Studio right inside Antigravity (`ui://ai-design-skills/studio.html`, bundled with `@modelcontextprotocol/ext-apps`).
- ⚡ **Unified `ads` CLI + Persistent `BrowserPool`**: In-process Playwright Chromium pooling cuts warm DOM + pixel audits to **~730ms** and editable `.pptx` exports to **~875ms**, exposing **12 public MCP tools**, 4 App-only tools, and 3 MCP Resources.

---

## Visual Showcase

> Every image, deck, and motion preview below was rendered deterministically by `ai-design-skills` itself with **0 blocking audit errors**.

### 1. Official v2.0 Promo Reel (Voiceover + SRT Beat Sync + `-16dB` SFX Auto-Mix)
| Narrated Deterministic Promo (`promo_v2_release.gif`) | 9-Frame Contact Sheet (`motion_contact_sheet.png`) |
|---|---|
| ![v2.0 Promo Reel](./docs/showcase/promo_v2_release.gif) | ![Motion Contact Sheet](./docs/showcase/motion_contact_sheet.png) |

### 2. One-Click 96-Var Brand Token Skinning (`default_tech` / `editorial_minimal` / `vibrant_campaign`)
![Brand Token Switch Comparison](./docs/showcase/brand_switch_comparison.png)

### 3. Production Master Renders (`@2x` HiDPI)
| Bento Grid Dashboard | Full-Bleed Safe-Zone Hero | SVG Data Chart Infographic | System Architecture Topology |
|---|---|---|---|
| ![Bento](./docs/showcase/bento_showcase.png) | ![Hero](./docs/showcase/hero_composite.png) | ![Data Chart](./docs/showcase/thumbs/data_chart_infographic.png) | ![Architecture](./docs/showcase/thumbs/architecture_diagram_master.png) |

---

## Modular 5-Skill Matrix (Low-Context Installation)

| Skill | Path | Core Capability |
|---|---|---|
| **asset-driven-designer** *(Flagship)* | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | Full pipeline: SQLite+FTS5 asset vault (250 bundled local assets incl. 162 SVG icons & 40 Bauhaus/HUD/Ortho/Y2K vectors, stratified search, K-Means palettes, CIE Lab ΔE, 3×3 safe zones, Iconify/LobeHub/Openverse auto-fetch), 96-var WCAG ecological token generator & 6 brand presets, 24 zero-CDN HTML5 masters (20 static + 4 motion), DOM + edge-trimmed pixel Auto-Fix auditor, editable `.pptx`, and deterministic MP4/GIF video with voice + SFX. |
| **design-token-architect** *(Specialist)* | [`skills/design-token-architect/`](./skills/design-token-architect/) | Synthesize WCAG AA-verified 96-variable brand ramps, ecological tertiary hues & living spec docs from any hex color (`--hex`) or reference image (`--from-image`). |
| **static-visual-studio** *(Specialist)* | [`skills/static-visual-studio/`](./skills/static-visual-studio/) | 20 static masters (posters, luxury monograph, brand spec doc, Bento, 16:9 decks, 3:4 carousels, OG & WeChat covers, changelogs, SVG & dual-axis science charts, CAD swimlane & architecture diagrams) with `--auto-fix` self-healing and PNG / vector PDF / editable PPTX export. |
| **code-motion-director** *(Specialist)* | [`skills/code-motion-director/`](./skills/code-motion-director/) | Deterministic `window.renderAt(t)` code motion, TTS voiceover generation, SRT breath-pause beat alignment, and `-16dB` studio SFX auto-mixing. |
| **anime-2d-seedance** *(Specialist)* | [`skills/anime-2d-seedance/`](./skills/anime-2d-seedance/) | Japanese 2D TV anime production workflow & 6-part Seedance storyboard prompting. |

---

## Quick Start

### 1. Install the Python Package (`ads` CLI + `ads-mcp` Server)

```bash
git clone https://github.com/wppyqppt/ai-design-skills.git
cd ai-design-skills

pip install -e .
python3 -m playwright install chromium
ads ingest
```

### 2. Connect via MCP (Claude Code / Cursor / Antigravity)

```json
{
  "mcpServers": {
    "ai-design-skills": {
      "command": "ads-mcp",
      "args": []
    }
  }
}
```

#### Antigravity MCP App Plugin (Side Pane & Sidebar UI)

```bash
mkdir -p ~/.gemini/config/plugins/ai-design-skills
cp -R plugin/ai-design-skills/* ~/.gemini/config/plugins/ai-design-skills/
```
Restart or refresh MCP Servers in Antigravity to open **Design Studio** directly from the side pane `+` menu or left sidebar (`open_design_studio`).

---

## Unified `ads` CLI Cheat Sheet

```bash
ads launch-kit . --hex "#0D9488" --mode dark        # One-command full Launch Kit (OG + Arch + 5-slide PPTX/PDF + 4-card Carousel)
ads templates --query "SaaS pricing" --ratio 16:9   # Bilingual semantic search across 24 offline masters
ads template search "SaaS"                          # Federated search across local + 5 remote template packs
ads template pull pack-saas                         # Pull remote pack on demand with SHA256 + 96-var check
ads assemble ./deck_spec.json --out ./deck.html     # Assemble 16:9 PPT / 3:4 carousel from 16 atomic blocks
ads build-templates                                 # Compile templates_src/pages/*.src.html -> templates/
ads query --query "deepseek" --type icon --fetch-remote # Multi-dim SQLite + LobeHub / Openverse CC0 / Iconify
ads brand --hex "#0D9488" --mode dark --name teal  # Synthesize 96-var WCAG AA brand tokens
ads audit ./poster.html --auto-fix --export png,pdf # DOM + pixel audit, self-heal, export @2x PNG/PDF
ads pptx ./slide_deck_master.html --out ./deck.pptx # Export natively editable PowerPoint (.pptx)
ads voice --text "Launch day." --out-dir ./voice    # Generate voiceover MP3 + exact SRT
ads motion ./showreel.html --srt ./voice/voiceover.srt --audio ./voice/voiceover.mp3 --mix-sfx --export mp4
ads studio                                          # Launch local Visual Web Studio v2.4 (port 8765)
ads build-docs                                      # Sync templates, manifest, registry, brands & audit.js -> docs/
```

---

## v2.4 Core Architecture

- **`packages/design_core/`**: Unified Python core (`color` with multi-bg WCAG healing, `tokens` with ecological ramp synthesis, persistent `BrowserPool`, `registry`, `packs`, `copilot`, `launch_kit`, `wechat_article`, `plugins`, edge-trimmed `audit`, `exporters/pptx`, bundled `js/*.js`, and single-file MCP App `ui/studio_app.html`).
- **Federated Asset Vault (250 bundled + 1,078+ scalable)**: 14 verified open-source GitHub repositories (`--repo` selective sync + automatic jsDelivr flat-tree fallback on anonymous rate limits) + 6 external APIs (Iconify, LobeHub AI Icons, Openverse `cc0,pdm`, Pexels, Pixabay, Unsplash) with **250 bundled zero-copyright local/cached assets** (162 SVG icons, 40 Bauhaus/HUD/Ortho/Y2K vectors, AI brand logos, illustrations & backgrounds).
- **Component Compiler & 16-Block Atomic Deck Assembler**: `templates_src/` + `build_templates.py` compiles zero-CDN single-file masters; `assemble_blocks.py` composes 16 responsive Cover/Content/Data/Story blocks into multi-slide 16:9 PPTs and 3:4 carousels.
- **Remote Template Packs & PR Quality Gate**: `template_packs.yaml` + `remote_templates_registry.json` + `.github/workflows/template-pr-check.yml` for 3-brand strict PR checks with auto-posted preview reports.
- **3-Layer Automated CI**: `<200ms` pure-Python unit & pack tests + `9/9` full-pipeline `self_test.py` (`17/17` static template views) + `13/13` CLI, MCP Tools/Resources, MCP App & Plugin integration tests.

## License

[MIT](./LICENSE)
