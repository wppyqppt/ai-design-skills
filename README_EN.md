# AI Design Skills v2.0

[中文文档](./README.md) · **English**

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38BDF8.svg)](./LICENSE)
[![Version: 2.0.0](https://img.shields.io/badge/Version-2.0.0-10B981.svg)](https://github.com/wppyqppt/ai-design-skills/releases)

Open-source **asset-driven visual design, deterministic code-motion, Auto-Fix visual auditing, and editable PPTX engine** built for AI Coding Agents (**Antigravity / Claude Code / Cursor / Codex**), featuring a **zero-build Visual Web Studio v2.0** and an **Antigravity SEP-1865 MCP App**.

- 🌐 **Live Online Playground (GitHub Pages)**: https://wppyqppt.github.io/ai-design-skills/ — zero-install access to 16 offline templates, **AI One-Sentence Design Copilot Bar** (zero-key Smart Local + Gemini / OpenAI-compatible / local Ollama), dynamic `[data-slot]` live editing, 6% safe-margin guides, Auto-Fix, Brand Synthesizer, and motion timeline preview.
- 🧩 **Antigravity MCP App (`Design Studio`)**: Opens an interactive side-pane / sidebar Design Studio right inside Antigravity (`ui://ai-design-skills/studio.html`, bundled with `@modelcontextprotocol/ext-apps`).
- ⚡ **Unified `ads` CLI + Persistent `BrowserPool`**: In-process Playwright Chromium pooling cuts warm DOM + pixel audits to **~730ms** and editable `.pptx` exports to **~875ms**.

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
| **asset-driven-designer** *(Flagship)* | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | Full pipeline: SQLite+FTS5 asset vault (K-Means palettes, CIE Lab ΔE, 3×3 safe zones, Iconify/LobeHub/Openverse auto-fetch), 96-var WCAG token generator, 16 zero-CDN HTML5 masters, DOM + pixel-level Auto-Fix auditor, editable `.pptx`, and deterministic MP4/GIF video with voice + SFX. |
| **design-token-architect** *(Specialist)* | [`skills/design-token-architect/`](./skills/design-token-architect/) | Synthesize WCAG AA-verified 96-variable brand ramps from any hex color (`--hex`) or reference image (`--from-image`). |
| **static-visual-studio** *(Specialist)* | [`skills/static-visual-studio/`](./skills/static-visual-studio/) | Static masters (posters, Bento, 16:9 decks, 3:4 carousels, OG cards, changelogs, SVG charts, architecture diagrams) with `--auto-fix` self-healing and PNG / vector PDF / editable PPTX export. |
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
ads templates --category static                    # List declarative templates from manifest.json
ads brand --hex "#0D9488" --mode dark --name teal  # Synthesize 96-var WCAG AA brand tokens
ads audit ./poster.html --auto-fix --export png,pdf # DOM + pixel audit, self-heal, export @2x PNG/PDF
ads pptx ./slide_deck_master.html --out ./deck.pptx # Export natively editable PowerPoint (.pptx)
ads voice --text "Launch day." --out-dir ./voice    # Generate voiceover MP3 + exact SRT
ads motion ./showreel.html --srt ./voice/voiceover.srt --audio ./voice/voiceover.mp3 --mix-sfx --export mp4
ads studio                                          # Launch local Visual Web Studio v2.0 (port 8765)
ads build-docs                                      # Sync templates, manifest, brands & audit.js -> docs/
```

---

## v2.0 Core Architecture

- **`packages/design_core/`**: Unified Python core (`color`, `tokens`, persistent `BrowserPool`, `registry`, `plugins`, `audit`, `exporters/pptx`, bundled `js/*.js`, and single-file MCP App `ui/studio_app.html`).
- **Extensible `PluginRegistry`**: Register custom `audit_rules`, `fix_strategies`, `exporters`, or `tts_providers` via decorators or `entry_points("ai_design_skills.plugins")`.
- **3-Layer Automated CI**: `<20ms` pure-Python unit tests + `9/9` full-pipeline `self_test.py` (`17/17` static template views) + `13/13` CLI, MCP Tools/Resources, MCP App & Plugin integration tests.

## License

[MIT](./LICENSE)
