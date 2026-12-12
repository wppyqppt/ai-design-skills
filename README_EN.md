<div align="center">

# AI Design Skills `v2.5`

**Deterministic visual design engineering for AI Agents.**

[中文文档](./README.md) · **English** · [🌐 Official Site & Studio](https://wppyqppt.github.io/ai-design-skills/) · [🎨 Launch Studio Directly](https://wppyqppt.github.io/ai-design-skills/studio.html) · [📚 7-Volume Suites (520 Modules)](./template-suites/)

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![Version: 2.5.0](https://img.shields.io/badge/Version-2.5.0-E64815.svg)](https://github.com/wppyqppt/ai-design-skills/releases)
[![Templates: 28 Masters + 520 Suites](https://img.shields.io/badge/Templates-28_Masters_+_520_Suites-111111.svg)](./template-suites/)
[![License: MIT](https://img.shields.io/badge/License-MIT-15803D.svg)](./LICENSE)

</div>

> Open-source deterministic visual design & code-motion engine built for **Antigravity, Claude Code, Cursor, and Codex**: ships with **28 zero-CDN offline masters (24 static + 4 motion)**, **7-volume 520-module Template Suites (`template-suites/`)**, **330 bundled zero-copyright assets**, **7 brand presets**, **one-command Launch Kit factory (`ads launch-kit`)**, **WeChat inline-style publisher (`ads wechat`)**, **pixel-level Auto-Fix auditing**, and an **Antigravity SEP-1865 MCP App**.

![Brand Token Switch Comparison](./docs/showcase/brand_switch_comparison.png)

---

## Why AI Design Skills?

| What Breaks in Generic AI UI/Design Generation | How AI Design Skills Solves It Deterministically |
|---|---|
| Visual lottery on every prompt—drifting typography, broken contrast, unrepeatable layouts | **96-Var Ecological Tokens + WCAG AA Healing**: Synthesizes full neutral/semantic ramps from any `--hex` or reference image with multi-background WCAG AA enforcement + 7 built-in brand presets |
| Broken external icon links, placeholder boxes, overlapping text over noisy photos | **330 Local Assets + Federated Vault + Edge-Trimmed Pixel Audit**: Bundles 162+ SVG icons, 40 Bauhaus/HUD/Ortho/Y2K + 30 Dieter Rams precision technical SVGs, plus 14 GitHub repos & 6 APIs; ~730ms warm Playwright audit with `--auto-fix` |
| Static dead-end screenshots that cannot ship as editable decks, WeChat posts, or videos | **Production Exporters**: Export `@2x PNG`, vector `PDF`, native editable `.pptx`, WeChat-safe inline-style HTML, and deterministic `window.renderAt(t)` narrated MP4/GIF with SRT cuts & `-16dB` SFX |

---

## 30-Second Quick Start

### 1. Install Skills into Your AI Agent

```bash
npx skills add wppyqppt/ai-design-skills
```

### 2. Install Unified `ads` CLI & FastMCP Server

```bash
git clone https://github.com/wppyqppt/ai-design-skills.git
cd ai-design-skills
pip install -e .
python3 -m playwright install chromium && ads ingest

# Launch local Visual Web Studio (http://127.0.0.1:8765)
ads studio
```

### 3. Connect via MCP (12 Public Tools + 4 App-Only Tools)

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

> **Antigravity SEP-1865 Side-Pane MCP App**: Copy `plugin/ai-design-skills/*` to `~/.gemini/config/plugins/ai-design-skills/` and refresh MCP Servers to open **Design Studio** directly inside Antigravity.

---

## Core Production Engines & Verified Renders

| Bento Grid Dashboard (`@2x` HiDPI) | Safe-Zone Hero Composite | Narrated Motion Reel (SRT + `-16dB` SFX) |
|---|---|---|
| ![Bento Showcase](./docs/showcase/bento_showcase.png) | ![Hero Composite](./docs/showcase/hero_composite.png) | ![v2.0 Promo Reel](./docs/showcase/promo_v2_release.gif) |

- 🚀 **Automated Developer Launch Engine (`ads launch-kit` + Reusable GitHub Action `action.yml` + `Dockerfile`)**: Point at any local repo, GitHub URL, or **product website URL** (`--lang auto|en|zh`) to generate **Product Hunt `1270×760` 3-Slide Gallery + 1200×630 OG Card + 9-Node System Architecture + 9:16 Release Changelog + 5-Slide Editable `.pptx` / Vector `.pdf` + 4 Social Cards + Product Hunt/X/Show HN `LAUNCH_POST.md` + release `.zip`** (plus optional `--with-video` narrated CLI typewriter MP4). Drop `uses: wppyqppt/ai-design-skills@main` into any repo to auto-build and attach Launch Kits on every GitHub Release.
- 📝 **WeChat Official Account Publishing Studio (`ads wechat`)**: Converts Markdown into 100% inline-style HTML (`style="..."`) that survives copy-paste into `mp.weixin.qq.com`, plus `750px` mobile long-image PNG & `2.35:1` headline cover.
- 🎨 **28 Zero-CDN Offline Masters + 7 Brand Presets**: Includes new `poster_luxury_monograph`, `brand_spec_living_doc`, `cad_swimlane_architecture`, `science_dual_axis_infographic`, and `motion_canvas_camera_master`, paired with `default_tech`, `editorial_minimal`, `vibrant_campaign`, `celadon_day`, `celadon_night`, `riotgrid_brutal`, and `wonder_forest`.
- 🎬 **Deterministic Code Motion (`ads voice` / `ads motion`)**: Pure `window.renderAt(t)` rendering with double-render frame determinism verification, SRT breath-pause cutting, procedural BGM ducking, and `-16dB` studio SFX mixing.

---

## 7-Volume Template Suites ([`template-suites/`](./template-suites/) · 520 Modules)

| Vol | Focus | Format | Modules | Source |
|---|---|---|---:|---|
| **VOL.01** | 3D / WebGL Shaders & Creative Coding FX | `HTML / WebGL` | **60** | [`vol1_3d_webgl_fx/`](./template-suites/vol1_3d_webgl_fx/) |
| **VOL.02** | Deterministic Code Motion & Video Choreography | `HTML Motion` | **60** | [`vol2_motion_html/`](./template-suites/vol2_motion_html/) |
| **VOL.03** | Awwwards-Grade Interactive Web & Micro-Interactions | `Awwwards Web` | **60** | [`vol3_awwwards_web/`](./template-suites/vol3_awwwards_web/) |
| **VOL.04** | Advanced DataViz, Enterprise Tools & App Prototypes | `DataViz / App` | **60** | [`vol4_dataviz_app/`](./template-suites/vol4_dataviz_app/) |
| **VOL.05** | Posters, 12-Slide PPT Masters & Editorial Print | `Print / PPT` | **60** | [`vol5_posters_ppt_print/`](./template-suites/vol5_posters_ppt_print/) |
| **VOL.06** | Remotion Full-Scenario Engineering | `Remotion TS` | **120** | [`vol6_remotion_120/`](./template-suites/vol6_remotion_120/) |
| **VOL.07** | Remotion Cinema Scripts, Camera Grammar & AI Pipelines | `Remotion Cinema` | **100** | [`vol7_remotion_cinema_ai/`](./template-suites/vol7_remotion_cinema_ai/) |

---

## Modular 5-Skill Matrix

| Skill | Path | Core Capability |
|---|---|---|
| **asset-driven-designer** *(Flagship)* | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | Full pipeline: 330 local assets + 14 repos + 6 APIs, 96-var WCAG ecological tokens & 7 brands, 28 zero-CDN masters + 16 atomic blocks, DOM + pixel Auto-Fix audit, editable `.pptx`, and deterministic MP4/GIF. |
| **design-token-architect** *(Specialist)* | [`skills/design-token-architect/`](./skills/design-token-architect/) | Synthesize WCAG AA 96-var brand ramps, ecological tertiary hues & living spec docs from `--hex` or `--from-image`. |
| **static-visual-studio** *(Specialist)* | [`skills/static-visual-studio/`](./skills/static-visual-studio/) | 20 static production masters with `--auto-fix` self-healing and `@2x` PNG / vector PDF / editable `.pptx` export. |
| **code-motion-director** *(Specialist)* | [`skills/code-motion-director/`](./skills/code-motion-director/) | Deterministic `window.renderAt(t)` motion, TTS voiceover, SRT beat alignment, and `-16dB` SFX mixing. |
| **anime-2d-seedance** *(Specialist)* | [`skills/anime-2d-seedance/`](./skills/anime-2d-seedance/) | Japanese 2D TV anime production workflow & 6-part Seedance storyboard prompting. |

---

<details>
<summary><strong>📖 Expand: Full <code>ads</code> CLI Cheat Sheet & MCP Tools Reference</strong></summary>

```bash
ads launch-kit . --hex "#E64815" --mode dark --out-dir ./exports/kit
ads wechat ./article.md --theme editorial_serif --out-dir ./exports/wechat
ads query --query "deepseek" --type icon --fetch-remote
ads brand --hex "#1E7F6D" --mode light --name celadon_custom
ads audit ./poster.html --auto-fix --export png,pdf --strict
ads pptx ./slide_deck_master.html --brand celadon_day --out ./exports/deck.pptx
ads voice --text "Launch day." --out-dir ./voice
ads motion ./showreel.html --srt ./voice/voiceover.srt --audio ./voice/voiceover.mp3 --mix-sfx --export mp4
ads templates --query "SaaS pricing" --ratio 16:9
ads assemble ./deck_spec.json --out ./deck.html
ads build-docs && ads studio
```

Public MCP tools exposed by `ads-mcp`: `query_design_assets`, `query_design_templates`, `list_atomic_blocks`, `assemble_design_deck`, `generate_brand_tokens`, `render_and_audit_static`, `export_editable_pptx`, `render_motion_preview`, `sync_srt_timeline`, `generate_launch_kit`, `render_wechat_article`, `open_design_studio`.

</details>

---

## License

[MIT](./LICENSE)
