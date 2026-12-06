---
name: static-visual-studio
description: >-
  Lightweight specialist skill for Track A static visual production: Swiss Grid posters, Hero
  composites, Bento product showcases, 16:9 slide decks, 3:4 social carousels, 1200x630 OG cards,
  and release changelog infographics with SQLite safe-zone asset retrieval and Playwright DOM +
  pixel-level contrast/bleed auditing. Use for static graphics, posters, cards, and decks.
---

# Static Visual Studio (静态视觉资产装配与像素质检)

Focused, low-context skill for Track A static design deliverables.

## 5-Step Production Protocol

1. **Rank Hierarchy & Pick Brand Token**:
   - Pick a concrete anchor from [style_anchors.md](../asset-driven-designer/references/style_anchors.md) and bind `brands/*.json` (or synthesize via `ads brand`). Cap Primary CTA at 1 per frame.
2. **Retrieve Curated Safe-Zone Assets**:
   ```bash
   ads query --query "<keywords>" --type bg --ratio 16:9 --prefer-zone left-column --target-hex "#0F172A" --brightness dark
   ads query --query "<icon>" --type icon --current-color --fetch-iconify
   ```
3. **Assemble From 7 Production Master Templates** (`../asset-driven-designer/templates/`):
   - `poster_swiss_grid.html` · `poster_hero_composite.html` · `ui_bento_showcase.html` · `slide_deck_master.html`
   - `social_carousel_master.html` (3:4 `?slide=1..4`) · `og_card_master.html` (`1200×630`) · `changelog_infographic.html` (`1080×1920`)
4. **Hard Gate — Playwright DOM + Pixel-Level Audit**:
   ```bash
   ads audit ./design.html --size 1920x1080 --scale 2 --export png,pdf --out-dir ./exports
   # Multi-size batch extension:
   ads audit ./design.html --multi-size 16:9,9:16,3:4 --scale 2 --export png --out-dir ./exports
   ```
   Fix all blocking errors (`BROKEN_IMAGE`, `SAFE_MARGIN_VIOLATION`, `TEXT_OVERLAP`, `LOW_CONTRAST`) and pixel-audit warnings (`PIXEL_LOW_CONTRAST`, `AP19_IMAGE_BLEED`) until `total_errors == 0`.
5. **Visual Director Sweep**: Inspect the exported `@2x` PNG in fixed causal order (`hierarchy → layout & spacing → typography → color → depth → images → finishing touches`) against [anti_patterns.md](../asset-driven-designer/references/anti_patterns.md).
