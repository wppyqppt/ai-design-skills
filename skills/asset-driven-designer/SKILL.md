---
name: asset-driven-designer
description: >-
  Industrial-grade, asset-driven visual & motion design hub for creating static posters,
  hero composites, Bento UI showcases, 16:9 slide decks, deterministic code-driven MP4/GIF
  motion showreels, and Seedance AI 2D anime production pipelines. Use whenever the user
  provides a design or animation brief and wants curated local/GitHub/API asset retrieval,
  Refactoring UI Design Tokens, style-anchored HTML/SVG/motion assembly, automated Playwright
  DOM + keyframe audits, and production PNG/PDF/MP4/GIF delivery.
---

# Asset-Driven Designer (全链路资产驱动视觉与动画中枢)

An end-to-end visual production hub uniting **multi-dimensional asset retrieval** (SQLite + FTS5 + CIE Lab ΔE + 3×3 safe-zone edge variance + video frame sampling), **Refactoring UI Design Tokens**, **Style Anchors**, **deterministic HTML/SVG/Motion templates**, **Seedance AI 2D Anime SOP**, and **Playwright + FFmpeg automated auditing & export**.

> **Working Directory Convention**: Let `<SKILL_DIR>` denote the directory containing this `SKILL.md` (wherever the host agent installed it — e.g., `~/.agents/skills/asset-driven-designer`, `~/.claude/skills/asset-driven-designer`, `~/.cursor/skills/asset-driven-designer`, `~/.gemini/antigravity/skills/asset-driven-designer`, or project-local `.agents/skills/asset-driven-designer`). All relative paths below (`scripts/`, `references/`, `brands/`, `templates/`, `assets/`) resolve from `<SKILL_DIR>`.

---

## Asset & Module Map

- **Source Registry**: [source_registry.yaml](./references/source_registry.yaml) — Local roots, GitHub repos, Iconify & Unsplash endpoints.
- **Refactoring UI Rulebook**: [refactoring_ui_rules.md](./references/refactoring_ui_rules.md) — Twelve Laws, fixed causal sweep order, 4 text-over-image contrast techniques, dual-part elevation, 9-shade palette synthesis.
- **Style Anchors & Anti-AI-Slop**: [style_anchors.md](./references/style_anchors.md) — Step 0 fact verification, smart clarification matrix, curated real-world style anchors, and static/motion AI-slop blacklists.
- **Anti-Patterns (Hard Redlines)**: [anti_patterns.md](./references/anti_patterns.md) — Blocking rules AP-01 through AP-20.
- **AI 2D Anime / Seedance Production Guide**: [anime_2d_seedance_guide.md](./references/anime_2d_seedance_guide.md) — TV character turnaround sheets, GPT Image wash SOP, Blender MCP indoor blocking, 5s tail continuation, 6-part Seedance prompt template, UVR5/SFX/MIDI+VST+Suno audio pipeline.
- **Brand Design Tokens** (`brands/*.json` — 96 CSS variables each: tinted 9-shade neutrals, hue-rotated 9-shade primary ramp, non-linear spacing, integer px type scale, 5-level dual-part elevation, and motion tokens):
  - [default_tech.json](./brands/default_tech.json) · [editorial_minimal.json](./brands/editorial_minimal.json) · [vibrant_campaign.json](./brands/vibrant_campaign.json)
- **Master Templates (`templates/`)**:
  - [poster_swiss_grid.html](./templates/poster_swiss_grid.html) — 12×6 Swiss baseline grid poster.
  - [poster_hero_composite.html](./templates/poster_hero_composite.html) — Full-bleed hero + adaptive directional scrim + glass capsule.
  - [ui_bento_showcase.html](./templates/ui_bento_showcase.html) — Asymmetric 12-col Bento Grid dashboard/feature board.
  - [slide_deck_master.html](./templates/slide_deck_master.html) — 16:9 deck (Cover / Two-Column Comparison / Core Metrics).
  - [motion_showreel_master.html](./templates/motion_showreel_master.html) — Deterministic `window.renderAt(t)` + `window.TIMELINE_SPEC` code-animation showreel.
- **CLI Toolchain (`scripts/`)**:
  - [ingest_assets.py](./scripts/ingest_assets.py) — Incremental MD5 local + GitHub + FFmpeg video-frame ingestion & visual feature extraction.
  - [query_assets.py](./scripts/query_assets.py) — Bilingual FTS5 + CIE Lab ΔE + safe-zone retrieval CLI (`bg` / `icon` / `illustration` / `svg` / `video` / `character_sheet` / `scene_design`; auto-bootstraps default DB on first run and outputs `template_zone_class` & `recommended_tier`).
  - [render_and_audit.py](./scripts/render_and_audit.py) — Single-pass static HTML/SVG Playwright renderer, DOM + blocking WCAG + Refactoring UI auditor, `--all-slides` multi-slide deck verifier, `@2x` PNG / vector PDF / multi-size exporter.
  - [sync_timeline_srt.py](./scripts/sync_timeline_srt.py) — Parses `.srt/.vtt/.json` voiceover timestamps into breath-pause-aligned `TIMELINE_SPEC` + restrained SFX cue sheet (`min_sfx_gap >= 1.8s`).
  - [render_motion.py](./scripts/render_motion.py) — Deterministic virtual-clock motion renderer, `--srt` voiceover beat aligner (`--shots`/`--lead-ms`/`--min-sfx-gap`), bit-level determinism checker, multi-keyframe DOM auditor, Contact Sheet previewer & FFmpeg MP4/GIF exporter.

---

## Step 0: Fact Verification, Smart Clarification & Track Routing

Before entering the 6-step state machine (per [style_anchors.md](./references/style_anchors.md)):
1. **Verify Unstable Facts First**: Never invent product versions, specs, dates, or quotes from memory when designing for a real brand/product.
2. **Clarify Only What Is Missing (Effortless Brief Principle)**: Never force the user to author giant Markdown prompts. Infer style anchor, hierarchy, and beat structure from natural short briefs; ask 3–4 focused questions once only when core intent is genuinely ambiguous. Keep specialized asset creation (3D blocking / standalone image gen) cleanly separated from main layout/motion orchestration.
3. **Select Production Track**:
   - **Track A · Static Visual Design** — Posters, Hero Composites, Bento UI, 16:9 Slide Decks (`render_and_audit.py`).
   - **Track B · Code Motion Graphics & Showreel** — Kinetic typography, UI/data motion videos, logo intros, dynamic promos (`motion_showreel_master.html` + `render_motion.py` → MP4/GIF).
   - **Track C · AI 2D Anime / Seedance Video Production** — Cel-shaded TV anime shorts, multi-cut character dialogue, storyboards (`anime_2d_seedance_guide.md` + optional video/audio/Blender MCPs or Seedance web/API workflow + local asset library).

---

## Mandatory 6-Step State Machine Protocol

### State 1: Brief, Hierarchy Ranking, Style Anchor & Token Binding
1. **Grayscale-First Hierarchy** ([refactoring_ui_rules.md](./references/refactoring_ui_rules.md)):
   - Rank copy into **Primary** (headline / hero KPI), **Secondary** (subheadline / visual proof), and **Tertiary** (eyebrow / metadata; labels as last resort).
   - Cap actions at **1 Primary CTA** per frame (AP-18).
2. **Pick One Concrete Style Anchor** from [style_anchors.md](./references/style_anchors.md) (`linear-precision`, `apple-keynote`, `swiss-editorial`, `dieter-rams-braun`, `muji-aesop-quiet`, `kinetic-campaign`, `anime-houbunsha`, `anime-mappa-cinema`) and reject AI-slop defaults.
3. **Bind Brand Tokens** (`brands/*.json` or synthesize a 9-shade HSL hue-rotated ramp) and lock canvas dimensions / multi-size matrix (`16:9` / `9:16` / `3:4`) or `TIMELINE_SPEC` duration & FPS.

### State 2: Federated Asset Retrieval (多通道联邦检索)
Follow the 3-tier waterfall:
1. **Tier 1 — Local & Indexed GitHub SQLite+FTS5 (Mandatory First Call)**:
   ```bash
   python3 "<SKILL_DIR>/scripts/query_assets.py" \
     --query "<keywords>" --type "<bg|icon|video|character_sheet|scene_design>" \
     --ratio "<16:9|9:16|3:4|1:1>" --prefer-zone "<left-column|top-half|bottom-bar|center>" \
     --target-hex "<brand_hex>" --brightness "<dark|light|midtone>" --top-k 5
   ```
   For UI icons, also query `--type icon --current-color`.
2. **Tier 2 — Cloud MCP & External APIs** (when `max_score < 0.65` or missing specific icons/photos):
   - Use connected MCP servers (GitHub / Drive) or [source_registry.yaml](./references/source_registry.yaml) endpoints (Iconify public SVG API with `?color=currentColor`; Unsplash API).
   - Sync configured GitHub repos via `python3 scripts/ingest_assets.py --include-github`.
3. **Tier 3 — Hybrid Generation & Library Compounding**:
   - **Track A/B**: Generate clean, text-free backgrounds constrained to bound token hues & calm negative space, save into `assets/library/bg/`, and immediately run `ingest_assets.py --source-type generated`.
   - **Track C (AI 2D Anime)**: Follow [anime_2d_seedance_guide.md](./references/anime_2d_seedance_guide.md):
     - Generate TV-anime cel-shaded **Character Turnaround Sheets** (left 3/4 front/side/back + right 1/4 face close-up, pure white bg; wash GPT Image fish-scale noise via smooth upscale-downscale if needed) → save to `assets/library/character_sheet/`;
     - Generate **Outdoor Scene Design Sheets** (left 3/4 eye-level + right 1/4 aerial + color keys) OR use **Blender MCP** for **Indoor 3D Space Blocking** → save to `assets/library/scene_design/`;
     - Prepare **3–5s voice reference audio** per character and **5s tail continuation clips** (`assets/library/video_ref/`) → ingest all via `ingest_assets.py`.

### State 3: Skeleton Selection & Assembly
- **Track A (Static)**: Copy the matching template from `templates/` into the working directory; inject `brands/*.json`; align text zone class to `template_zone_class` (or `zone-<best_safe_zone>`) and scrim class (`scrim-left` etc.) to `brightness_score`; inline `currentColor` SVGs (`16–24px` inside `.icon-badge` if larger weight needed); obey AP-01–AP-20.
- **Track B (Code Motion)**: Start from `templates/motion_showreel_master.html`:
  - Define `window.TIMELINE_SPEC` (`duration`, `fps`, `shots`, `holds`, optional `subtitles` & `sfx_cues`) as the **Single Source of Truth**;
  - When a voiceover `.srt/.vtt` transcript exists, run `sync_timeline_srt.py` (or pass `--srt voice.srt` directly to `render_motion.py`) so cuts snap to natural speaker breath pauses (`>= 0.35s`), visual beats anticipate speech by `60ms`, and SFX cues stay restrained (avoiding repetitive "ding-ding-ding" fatigue);
  - Implement pure deterministic `window.renderAt(t)` (**never** `Math.random()` or `Date.now()`); choreograph real object state transitions & spatial handoffs rather than simultaneous fade-in cards.
- **Track C (AI 2D Anime / Seedance)**:
  - Assemble the **6-Part Seedance Prompt** (`【美术风格】` with 1-on-2 / 1-on-3 timing, `【场景参考】` explicitly unlocking camera/composition, `【前情提要】`, `【人物指示】` binding turnaround sheets & voice refs, `【禁止事项】`, `【分镜】C1..Cn`);
  - For complex camera fly-throughs, block a white-model camera path in Blender MCP first;
  - Submit via any connected Seedance-capable video generation tool/MCP (e.g., Seedance 2.5 / 2.0 Fast via an installed video MCP, or deliver copy-ready 6-part prompts when no video tool is connected) and use localized re-rolls for flawed cuts (`C2/C4` only) instead of discarding working cuts.

### State 4: Programmatic Hard Audit (Auto-Audit & Fix-Before-Report)
**Iron Rule**: Never present raw audit failures to the user. Fix every `FAIL` item and re-run until `total_errors == 0`.

- **Track A (Static)**:
  ```bash
  python3 "<SKILL_DIR>/scripts/render_and_audit.py" \
    "/path/to/design.html" --size 1920x1080 --scale 2 --auto-export --strict --out-dir "/path/to/exports"
  ```
  For multi-slide decks (`slide_deck_master.html`), add `--all-slides` so every slide is audited and exported.
- **Track B (Code Motion — Preview-First Contact Sheet + Determinism + Keyframe & Rhythm Audit)**:
  ```bash
  python3 "<SKILL_DIR>/scripts/render_motion.py" \
    "/path/to/motion.html" --size 1280x720 --fps 30 [--srt "/path/to/voice.srt"] --strict --out-dir "/path/to/motion_exports"
  ```
  Verifies bit-identical determinism, zero black frames, subtitle reading speed (`SUBTITLE_TOO_FAST`), SFX spacing (`SFX_OVER_DENSE`), and zero DOM/Refactoring UI errors across every shot's `peak_t`, generating `*_contact_sheet.png` and `*_sfx_cues.json` before full MP4 encoding.
- **Track C (AI 2D Anime)**: Inspect generated clips with FFmpeg frame extraction (or any connected multimodal video-analysis tool) for anatomy glitches, unintended 3D/cel-shading drift, audio noise (clean via UVR5 MDX or an installed voice-isolation tool), and natural dialogue pauses (`0.25–0.6s`).

### State 5: Multimodal Visual Director Review (Fixed Causal Sweep)
1. Inspect the exported `@2x` PNG (Track A), `*_contact_sheet.png` (Track B), or extracted storyboard/cut frames (Track C) using your multimodal file/image reader.
2. Audit strictly in the **Refactoring UI causal sweep order**:
   ```text
   hierarchy → layout & spacing → typography → color → depth → images → finishing touches
   ```
   - Track B extra checks: opening hook in first 1s, spatial continuity across shot boundaries, no accidental dead holds outside `TIMELINE_SPEC.holds`.
   - Track C extra checks: cel-shaded line consistency, spatial orientation across cuts, SFX layers (Pixabay / Rise / filters) and music pacing (OST / Suno / MIDI+VST+Suno).
3. Apply one focused polish pass if any defect appears and re-verify Stage 4.

### State 6: Engineering Delivery & Continuous Learning Loop
1. **Final Export** (for Track B, confirm Contact Sheet preview first unless user explicitly requested direct MP4 export):
   - Static `@2x` PNG + Vector PDF / Multi-Size: `render_and_audit.py ... --export png,pdf` or `--multi-size 16:9,9:16,3:4 --export png`
   - Motion MP4 / GIF (+ optional audio mux): `render_motion.py ... --size 1920x1080 --fps 30 --export mp4,gif [--audio bgm.mp3]`
   - AI 2D Anime final composite: apply color grading → subtle cel/film grain → soft diffusion filter (`原片 → 调色 → 纹理 → 滤镜`) and export final cut.
2. Deliver files alongside a concise **《资产溯源与配色规范卡》** (deliverable paths, style anchor & brand token hexes, retrieved/generated asset URIs + safe zones + ΔE, audit status).
3. If the user provides recurring aesthetic feedback in follow-up turns, ask whether to permanently append it to [anti_patterns.md](./references/anti_patterns.md) or save a new brand profile in `brands/<name>.json`.
