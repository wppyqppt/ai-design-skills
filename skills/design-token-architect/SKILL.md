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

1. **Choose Input Anchor**:
   - **From Hex**: Pick brand 500 anchor + color mode (`dark` or `light`).
   - **From Reference Image**: Extract top-3 K-Means dominant colors and auto-infer `dark`/`light` mode.
2. **Generate 96-Variable Brand Pack + HTML Preview**:
   ```bash
   # Via unified CLI (after `pip install -e .`)
   ads brand --hex "#0D9488" --mode dark --name emerald_saas
   ads brand --from-image ./brand_ref.png --name studio_light

   # Or directly via core script
   python3 ../asset-driven-designer/scripts/generate_brand.py --hex "#0D9488" --mode dark --name emerald_saas
   ```
3. **Verify WCAG AA & System Invariants**:
   - Confirm every foreground/background pairing in the JSON output reports `"pass": true` (`>= 4.5:1` normal text, `>= 3.0:1` large display).
   - Inspect the generated `preview_<name>.html` swatch sheet.
   - Obey [refactoring_ui_rules.md](../asset-driven-designer/references/refactoring_ui_rules.md): tinted neutrals (never dead neutral grey), hue rotation `<= 22°`, colored-background secondary text tinted to background hue (`--text-on-colored-secondary`), and 5-level dual-part elevation.
