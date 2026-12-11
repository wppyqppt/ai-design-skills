---
name: design-token-architect
description: >-
  Lightweight specialist skill for synthesizing WCAG-verified 96-variable Brand Design Tokens
  (11-shade tinted neutrals, 9-shade HSL hue-rotated primary ramp, integer type scale, non-linear
  spacing, 5-level dual-part elevation, and motion curves) from a brand Hex color or reference image.
  Use when establishing or refining color palettes, design tokens, or visual contrast systems.
---

# Design Token Architect (品牌色板与设计令牌架构师)

Focused, low-context skill built on `packages/design_core` and *Refactoring UI* color science.

## Core Workflow

1. **Choose Input Anchor & Substrate**:
   - **From Hex**: Pick brand 500 anchor + color mode (`dark` or `light`).
   - **From Reference Image**: Extract top-3 K-Means dominant colors and auto-infer `dark`/`light` mode.
   - **Decouple Substrate Neutral Temperature (`--neutral-temp`)**: Choose `auto|warm|paper|cool|stone|graphite` so print ink hue and canvas substrate are independent (e.g., Prussian blue `#1D3E6E` on warm cotton `--neutral-temp paper`, or neon green `#39FF14` on pure carbon `--neutral-temp graphite`).
   - **Control Neutral Tint (`--neutral-tint`)**: Choose `none|low|medium`. In dark mode, high-saturation orange/yellow/green hues (`18°–168°`, `S >= 45%`) automatically lower to `low` so dark charcoal surfaces do not turn muddy forest green.
   - **Optional Dual-Accent Clash (`--accent-hex`)**: Pass a contrasting secondary accent (e.g., Gorpcore moss green `#4A5D3F` + signal orange `--accent-hex "#FF5500"`, or Pop Yellow `#EAB308`) for non-SaaS editorial/cultural contrast systems; automatically emits WCAG-safe `--accent-secondary` plus vivid block fill `--accent-secondary-fill` and `--text-on-accent-secondary-fill`.
   - **Lock Display Font Stack (`--font-style auto|sans|serif|mono`)**: Explicitly lock `--font-display` so `paper`/`stone` substrates can pair cleanly with geometric sans (Dieter Rams / Bauhaus / Neo-Brutalism) and dual-mode (Day/Night) brand packs never jump font families across modes.
   - **Pin Exact Brand Canvas & Ink (`--bg-hex`, `--ink-hex`)**: Pin exact brand specification canvas color (e.g., `--bg-hex "#F6F3EC"`) and primary ink (e.g., `--ink-hex "#222726"`) while harmonizing surface/elevated/secondary/muted stops and enforcing WCAG AA contrast.
   - **Monochrome Luxury Mode (`--monochrome`)**: Suppress auto-generated clashing complementary accents on dark luxury/horology/fragrance palettes (e.g., obsidian + champagne gold `#C8A96A`), replacing them with a restrained same-hue metallic scale.
   - **Surface Style Presets (`--style default|neo-brutalism`)**: In `neo-brutalism` mode, emit pure-black heavy border tokens (`--border-card: 2px solid #000000`, `--border-heavy: 3px solid #000000`) and zero-blur hard-offset shadows (`3px 3px 0 #000000` / `5px 5px 0 #000000` / `8px 8px 0 #000000`), explicitly AP-16 exempt.
   - **Business/Fintech Semantic Status Tokens (Default)**: Automatically appends WCAG-verified (`>= 4.5:1`) `--status-success`, `--status-warning`, `--status-danger`, and `--status-info` along with their `-surface`, `-border`, and `-text` tokens calibrated against the active `--bg-canvas` / `--bg-hex` in both light and dark modes.
   - **Multi-Category / Storybook Extra Palette (`--palette-extra "#HEX1,#HEX2"`)**: Synthesizes 1–4 additional WCAG-verified accent scales (`--accent-3-*`, `--accent-4-*`, ..., including `-surface`, `-border`, `-text`, `-fill`, and `--text-on-accent-N-fill`) for children's nature storybooks, multi-category guides, or taxonomic UIs.
   - **Low-Saturation Protection (`S < 20%`)**: Muted architectural stone / ink monochrome anchors (`S < 20%`) preserve restrained neutral scales instead of being boosted into saturated corporate blue.
2. **Generate 118+ Variable Brand Pack + HTML Preview**:
   ```bash
   # Via unified CLI (after `pip install -e .`)
   ads brand --hex "#0D9488" --mode dark --name emerald_saas
   ads brand --hex "#1D3E6E" --mode light --neutral-temp paper --name riso_prussian_paper
   ads brand --hex "#39FF14" --mode dark --neutral-temp graphite --neutral-tint none --name acid_graphite
   ads brand --hex "#4A5D3F" --accent-hex "#FF5500" --mode dark --neutral-temp stone --name gorpcore_trail
   ads brand --hex "#C8A96A" --mode dark --monochrome --font-style serif --name luxury_champagne
   ads brand --hex "#4A7C74" --mode light --bg-hex "#F6F3EC" --ink-hex "#222726" --font-style serif --name celadon_day
   ads brand --hex "#1D4ED8" --accent-hex "#EAB308" --mode light --font-style sans --style neo-brutalism --name brutal_studio
   ads brand --from-image ./brand_ref.png --name studio_light

   # Or directly via core script
   python3 ../asset-driven-designer/scripts/generate_brand.py --hex "#1D3E6E" --mode light --neutral-temp paper --name riso_prussian_paper
   ```
3. **Verify WCAG AA & System Invariants**:
   - Confirm every foreground/background pairing in the JSON output reports `"pass": true` (`>= 4.5:1` normal text, `>= 3.0:1` large display).
   - Inspect the generated `preview_<name>.html` swatch sheet (including primary & secondary accent specimens).
   - Obey [refactoring_ui_rules.md](../asset-driven-designer/references/refactoring_ui_rules.md): intentional neutral temperature (`paper`/`stone`/`graphite` or subtle hue-tinted neutrals), hue rotation `<= 22°`, colored-background secondary text tinted to background hue (`--text-on-colored-secondary`), and 5-level dual-part elevation.
