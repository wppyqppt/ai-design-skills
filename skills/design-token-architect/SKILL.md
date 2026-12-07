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
   - **Optional Dual-Accent Clash (`--accent-hex`)**: Pass a contrasting secondary accent (e.g., Gorpcore moss green `#4A5D3F` + signal orange `--accent-hex "#FF5500"`) for non-SaaS editorial/cultural contrast systems.
   - **Low-Saturation Protection (`S < 20%`)**: Muted architectural stone / ink monochrome anchors (`S < 20%`) preserve restrained neutral scales instead of being boosted into saturated corporate blue.
2. **Generate 96-Variable Brand Pack + HTML Preview**:
   ```bash
   # Via unified CLI (after `pip install -e .`)
   ads brand --hex "#0D9488" --mode dark --name emerald_saas
   ads brand --hex "#1D3E6E" --mode light --neutral-temp paper --name riso_prussian_paper
   ads brand --hex "#39FF14" --mode dark --neutral-temp graphite --neutral-tint none --name acid_graphite
   ads brand --hex "#4A5D3F" --accent-hex "#FF5500" --mode dark --neutral-temp stone --name gorpcore_trail
   ads brand --from-image ./brand_ref.png --name studio_light

   # Or directly via core script
   python3 ../asset-driven-designer/scripts/generate_brand.py --hex "#1D3E6E" --mode light --neutral-temp paper --name riso_prussian_paper
   ```
3. **Verify WCAG AA & System Invariants**:
   - Confirm every foreground/background pairing in the JSON output reports `"pass": true` (`>= 4.5:1` normal text, `>= 3.0:1` large display).
   - Inspect the generated `preview_<name>.html` swatch sheet (including primary & secondary accent specimens).
   - Obey [refactoring_ui_rules.md](../asset-driven-designer/references/refactoring_ui_rules.md): intentional neutral temperature (`paper`/`stone`/`graphite` or subtle hue-tinted neutrals), hue rotation `<= 22°`, colored-background secondary text tinted to background hue (`--text-on-colored-secondary`), and 5-level dual-part elevation.
