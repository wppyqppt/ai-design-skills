---
name: asset-driven-designer
description: >-
  Industrial-grade, asset-driven visual & code-motion design hub for creating static posters,
  hero composites, Bento UI showcases, 16:9 slide decks, and deterministic code-driven MP4/GIF
  motion showreels. Use whenever the user provides a visual or motion-graphics brief and wants
  curated local/GitHub/API asset retrieval, Refactoring UI Design Tokens, style-anchored
  HTML/SVG/motion assembly, automated Playwright DOM + keyframe audits, and production
  PNG/PDF/MP4/GIF delivery. (For Japanese 2D cel-shaded AI anime shorts via Seedance, use
  sister skill `anime-2d-seedance`.)
---

# Asset-Driven Designer (全链路资产驱动视觉与代码动效中枢)

An end-to-end visual production hub uniting **multi-dimensional asset retrieval** (SQLite + FTS5 + CIE Lab ΔE + 3×3 safe-zone edge variance + video frame sampling), **Refactoring UI Design Tokens**, **Style Anchors**, **deterministic offline HTML/SVG/Motion templates**, and **Playwright + FFmpeg automated auditing & export**.

> **Working Directory Convention**: Let `<SKILL_DIR>` denote the directory containing this `SKILL.md` (wherever the host agent installed it — e.g., `~/.agents/skills/asset-driven-designer`, `~/.claude/skills/asset-driven-designer`, `~/.cursor/skills/asset-driven-designer`, `~/.gemini/antigravity/skills/asset-driven-designer`, or project-local `.agents/skills/asset-driven-designer`). All relative paths below (`scripts/`, `references/`, `brands/`, `templates/`, `assets/`) resolve from `<SKILL_DIR>`.
>
> **Scope Note**: For Japanese 2D cel-shaded AI anime production (Seedance / Blender MCP), route to sister skill `anime-2d-seedance`.

---

## Asset & Module Map

- **Source Registry**: [source_registry.yaml](./references/source_registry.yaml) — Local roots, GitHub repos, Iconify & Unsplash endpoints.
- **Refactoring UI Rulebook**: [refactoring_ui_rules.md](./references/refactoring_ui_rules.md) — Twelve Laws, fixed causal sweep order, 4 text-over-image contrast techniques, dual-part elevation, 9-shade palette synthesis.
- **Style Anchors & Anti-AI-Slop**: [style_anchors.md](./references/style_anchors.md) — Step 0 fact verification, smart clarification matrix, curated real-world style anchors, and static/motion AI-slop blacklists.
- **Anti-Patterns (Hard Redlines)**: [anti_patterns.md](./references/anti_patterns.md) — Blocking rules AP-01 through AP-20.
- **Brand Design Tokens** (`brands/*.json` — 96 CSS variables each: tinted 9-shade neutrals, hue-rotated 9-shade primary ramp, non-linear spacing, integer px type scale, 5-level dual-part elevation, and motion tokens):
  - [default_tech.json](./brands/default_tech.json) · [editorial_minimal.json](./brands/editorial_minimal.json) · [vibrant_campaign.json](./brands/vibrant_campaign.json)
- **Master Templates (`templates/`)**:
  - [poster_swiss_grid.html](./templates/poster_swiss_grid.html) — 12×6 Swiss baseline grid poster.
  - [poster_hero_composite.html](./templates/poster_hero_composite.html) — Full-bleed hero + adaptive directional scrim + glass capsule.
  - [ui_bento_showcase.html](./templates/ui_bento_showcase.html) — Asymmetric 12-col Bento Grid dashboard/feature board.
  - [slide_deck_master.html](./templates/slide_deck_master.html) — 16:9 deck (Cover / Two-Column Comparison / Core Metrics).
  - [social_carousel_master.html](./templates/social_carousel_master.html) — 3:4 (`1200×1600`) Xiaohongshu / Instagram 4-card swipe carousel (`?slide=1..4`).
  - [og_card_master.html](./templates/og_card_master.html) — `1200×630` Open Graph social sharing card for GitHub repos, blogs & articles.
  - [changelog_infographic.html](./templates/changelog_infographic.html) — `1080×1920` product release changelog infographic (`NEW / IMPROVED / FIXED`).
  - [motion_showreel_master.html](./templates/motion_showreel_master.html) — Deterministic `window.renderAt(t)` + `window.TIMELINE_SPEC` code-animation showreel.
- **CLI Toolchain (`scripts/`)**:
  - [generate_brand.py](./scripts/generate_brand.py) — Synthesize full WCAG-verified Brand Design Token JSON + HTML preview from `--hex` or `--from-image`.
  - [ingest_assets.py](./scripts/ingest_assets.py) — Incremental MD5 local + GitHub + FFmpeg video-frame ingestion & visual feature extraction.
  - [query_assets.py](./scripts/query_assets.py) — Bilingual FTS5 + CIE Lab ΔE + safe-zone retrieval CLI (`bg` / `icon` / `illustration` / `svg` / `video` / `character_sheet` / `scene_design`; auto-bootstraps default DB on first run and outputs `template_zone_class` & `recommended_tier`).
  - [render_and_audit.py](./scripts/render_and_audit.py) — Single-pass static HTML/SVG Playwright renderer, DOM + pixel-level contrast & AP-19 image-bleed + Refactoring UI auditor, `--all-slides` multi-slide deck verifier, `@2x` PNG / vector PDF / multi-size exporter.
  - [build_voice_package.py](./scripts/build_voice_package.py) — Synthesizes voiceover MP3 + exact millisecond SRT + aligned `TIMELINE_SPEC` from plain text (`edge-tts` / macOS `say` / pluggable CLI).
  - [sync_timeline_srt.py](./scripts/sync_timeline_srt.py) — Parses `.srt/.vtt/.json` voiceover timestamps into breath-pause-aligned `TIMELINE_SPEC` + restrained SFX cue sheet (`min_sfx_gap >= 1.8s`).
  - [render_motion.py](./scripts/render_motion.py) — Deterministic virtual-clock motion renderer, `--srt` voiceover beat aligner, `--mix-sfx` restrained `-16dB` SFX auto-mixer, bit-level determinism checker, multi-keyframe DOM auditor, Contact Sheet previewer & FFmpeg MP4/GIF exporter.

---

## Step 0: Fact Verification, Smart Clarification & Track Routing

Before entering the 6-step state machine (per [style_anchors.md](./references/style_anchors.md)):
1. **Verify Unstable Facts First**: Never invent product versions, specs, dates, or quotes from memory when designing for a real brand/product.
2. **Clarify Only What Is Missing (Effortless Brief Principle)**: Never force the user to author giant Markdown prompts. Infer style anchor, hierarchy, and beat structure from natural short briefs; ask 3–4 focused questions once only when core intent is genuinely ambiguous. Keep specialized asset creation (3D blocking / standalone image gen) cleanly separated from main layout/motion orchestration.
3. **Select Production Track**:
   - **Track A · Static Visual Design** — Posters, Hero Composites, Bento UI, 16:9 Slide Decks (`render_and_audit.py`).
   - **Track B · Code Motion Graphics & Showreel** — Kinetic typography, UI/data motion videos, logo intros, dynamic promos (`motion_showreel_master.html` + `render_motion.py` → MP4/GIF).

---

## Mandatory 6-Step State Machine Protocol

### State 1: Brief, Hierarchy Ranking, Style Anchor & Token Binding
1. **Grayscale-First Hierarchy** ([refactoring_ui_rules.md](./references/refactoring_ui_rules.md)):
   - Rank copy into **Primary** (headline / hero KPI), **Secondary** (subheadline / visual proof), and **Tertiary** (eyebrow / metadata; labels as last resort).
   - Cap actions at **1 Primary CTA** per frame (AP-18).
2. **Pick One Concrete Style Anchor** from [style_anchors.md](./references/style_anchors.md) (`linear-precision`, `apple-keynote`, `swiss-editorial`, `dieter-rams-braun`, `muji-aesop-quiet`, `kinetic-campaign`) and reject AI-slop defaults.
3. **Bind Brand Tokens** (`brands/*.json` or run `python3 "<SKILL_DIR>/scripts/generate_brand.py" --hex "#0D9488" --mode dark --name <brand>` / `--from-image ref.png --name <brand>` to synthesize a WCAG-verified brand pack) and lock canvas dimensions / multi-size matrix (`16:9` / `9:16` / `3:4`) or `TIMELINE_SPEC` duration & FPS.

### State 2: Federated Asset Retrieval (多通道联邦检索)
Follow the 3-tier waterfall:
1. **Tier 1 — Local & Indexed GitHub SQLite+FTS5 (Mandatory First Call)**:
   ```bash
   python3 "<SKILL_DIR>/scripts/query_assets.py" \
     --query "<keywords>" --type "<bg|icon|illustration|svg|video>" \
     --ratio "<16:9|9:16|3:4|1:1>" --prefer-zone "<left-column|top-half|bottom-bar|center>" \
     --target-hex "<brand_hex>" --brightness "<dark|light|midtone>" --top-k 5
   ```
   - **UI Icons (`--fetch-iconify`, `--icon-set`)**: Query `--type icon --current-color --fetch-iconify --icon-set lucide` (`lucide|tabler|phosphor`) to lock Iconify fetches to a single 24px 2px linear icon family (AP-10 stroke & viewBox consistency). Generic `--type icon` queries automatically filter out third-party software/AI brand logos (`lobe_*`, `svgl-*`, `discord*`) unless `--include-brands` is explicitly passed; pass `--force-remote` to bypass the local `>= 0.65` shortcut.
   - **AI / LLM Brand Logos (`--fetch-lobe-icon`)**: Query `--query "deepseek" --type icon --fetch-lobe-icon` (or `--include-brands`) to pull MIT-licensed AI vendor SVGs from LobeHub Icons CDN (`assets/library/icon/lobe_<slug>.svg`) and upsert into SQLite.
   - **CC0 / Public Domain Photos & Illustrations (`--fetch-openverse`)**: Query `--type bg --ratio 16:9 --fetch-openverse` to pull attribution-free `license=cc0,pdm` assets from Openverse API, auto-resize long edge ≤ 1920px, compute K-Means dominant Hex + 3×3 safe zones, and compound into `assets/library/bg/`.
   - **Commercial Stock APIs (`--fetch-stock`)**: When `PEXELS_API_KEY`, `PIXABAY_API_KEY`, or `UNSPLASH_ACCESS_KEY` is configured, automatically searches, downloads locally (never hotlinking), computes safe zones, and records license metadata.
   - **All-in-One (`--fetch-remote`)**: Enables all applicable remote fetchers for the requested `--type` whenever local `max_score < 0.65`.
2. **Tier 2 — Open-Source GitHub Repositories & Cloud MCP** (when `recommended_tier == "tier2_or_tier3"` or `max_score < 0.65`):
   - Sync configured open-source repos selectively without hitting anonymous rate limits:
     `python3 "<SKILL_DIR>/scripts/ingest_assets.py" --include-github --repo svgl-logos --repo phosphor-icons`
     (Registry supports `lucide-icons`, `phosphor-icons`, `heroicons-outline`, `tabler-icons`, `remix-icons`, `simple-icons`, `svgl-logos`, `gilbarbara-logos`, `fluentui-emoji-3d`, `svg-patternfills`; set `GITHUB_TOKEN` for 5,000 req/hr quota).
   - Or use connected MCP servers (GitHub / Drive).
3. **Tier 3 — Hybrid Generation & Library Compounding**:
   - Generate clean, text-free backgrounds/visuals constrained to bound token hues & calm negative space, save into `assets/library/bg/`, and immediately run `ingest_assets.py --source-type generated`.
   - **Safe Generation Composition Checklist (生图安全构图清单)**:
     - **12%–15% Subject Breathing Margin**: Reserve **12%–15% clean background margin** on all four sides around the focal subject so container cropping or `object-fit: cover` never clips edges of the subject (hands, product corners, typography-adjacent silhouettes).
     - **Aspect-Ratio Fidelity (`< 10%` error)**: Request a generation aspect ratio whose deviation from the target HTML container ratio is strictly **`< 10%`** (e.g., `16:9` container → `16:9` generation; `3:4` card → `3:4` generation), avoiding heavy distortion or unintended subject loss.

### State 3: Skeleton Selection & Assembly
- **Track A (Static)**: Copy the matching template from `templates/` into the working directory; inject `brands/*.json`; align text zone class to `template_zone_class` (or `zone-<best_safe_zone>`) and scrim class (`scrim-left` etc.) to `brightness_score`; inline `currentColor` SVGs (`16–24px` inside `.icon-badge` if larger weight needed); obey AP-01–AP-20.
- **Portable HTML Asset Bundling (便携交付规范)**: Whenever assembling a standalone HTML deliverable, copy all referenced local images/SVGs into an adjacent `./assets/` directory next to the output HTML and bind them via relative `./assets/<filename>` paths. **Never** leave machine-specific absolute paths (`/Users/...`, `C:\...`, `file://...`) or fragile multi-level parent traversals (`../../../...`) inside delivered HTML.
- **Track B (Code Motion)**: Start from `templates/motion_showreel_master.html`:
  - Define `window.TIMELINE_SPEC` (`duration`, `fps`, `shots`, `holds`, optional `subtitles` & `sfx_cues`) as the **Single Source of Truth**;
  - When a voiceover `.srt/.vtt` transcript exists, run `sync_timeline_srt.py` (or pass `--srt voice.srt` directly to `render_motion.py`) so cuts snap to natural speaker breath pauses (`>= 0.35s`), visual beats anticipate speech by `60ms`, and SFX cues stay restrained (avoiding repetitive "ding-ding-ding" fatigue);
  - Implement pure deterministic `window.renderAt(t)` (**never** `Math.random()` or `Date.now()`); choreograph real object state transitions & spatial handoffs rather than simultaneous fade-in cards.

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
  Verifies bit-identical determinism, zero black frames, subtitle reading speed (`SUBTITLE_TOO_FAST`), SFX spacing (`SFX_OVER_DENSE`), and zero DOM/WCAG/Refactoring UI errors across every shot's `peak_t`, generating `*_contact_sheet.png` and `*_sfx_cues.json` before full MP4 encoding.

### State 5: Multimodal Visual Director Review (Fixed Causal Sweep)
1. Inspect the exported `@2x` PNG (Track A) or `*_contact_sheet.png` (Track B) using your multimodal file/image reader.
2. Audit strictly in the **Refactoring UI causal sweep order**:
   ```text
   hierarchy → layout & spacing → typography → color → depth → images → finishing touches
   ```
   - Track B extra checks: opening hook in first 1s, spatial continuity across shot boundaries, no accidental dead holds outside `TIMELINE_SPEC.holds`.
3. Apply one focused polish pass if any defect appears and re-verify Stage 4.

### State 6: Engineering Delivery & Continuous Learning Loop
1. **Final Export** (for Track B, confirm Contact Sheet preview first unless user explicitly requested direct MP4 export):
   - Static `@2x` PNG + Vector PDF / Multi-Size: `render_and_audit.py ... --export png,pdf` or `--multi-size 16:9,9:16,3:4 --export png`
   - Motion MP4 / GIF (+ optional voiceover + `-16dB` SFX auto-mix): `build_voice_package.py --text "..."` → `render_motion.py ... --timeline-json timeline.json --audio voiceover.mp3 --mix-sfx --size 1920x1080 --fps 30 --export mp4,gif`
2. **Portable Delivery Verification (独立 HTML 便携交付核验)**: For any standalone HTML deliverable, verify all referenced local assets have been copied into the sibling `./assets/` folder and referenced via `./assets/<filename>` relative paths — zero machine-local absolute paths and zero cross-directory `../../../` references.
3. Deliver files alongside a concise **《资产溯源与配色规范卡》** (deliverable paths, style anchor & brand token hexes, retrieved/generated asset URIs + safe zones + ΔE, audit status).
4. If the user provides recurring aesthetic feedback in follow-up turns, ask whether to permanently append it to [anti_patterns.md](./references/anti_patterns.md) or save a new brand profile in `brands/<name>.json`.
