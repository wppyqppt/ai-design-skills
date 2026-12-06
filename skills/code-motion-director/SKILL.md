---
name: code-motion-director
description: >-
  Lightweight specialist skill for Track B deterministic code-driven motion graphics and product
  showreels: pure-function window.renderAt(t) choreography, automated TTS voiceover synthesis,
  SRT breath-pause beat alignment, bit-level determinism checks, 9-frame Contact Sheet previews,
  and FFmpeg -16dB SFX auto-mixed MP4/GIF rendering. Use for kinetic typography, UI demos, and promos.
---

# Code Motion Director (代码级确定性动效与口播成片导演)

Focused, low-context skill for Track B deterministic motion video production.

## 5-Step Motion Production Protocol

1. **Author Script & Generate Voice Package (Optional Narration)**:
   ```bash
   ads voice --text $'第一句开场。\n第二句核心亮点。\n第三句行动号召。' --fps 30 --out-dir ./motion_out --prefix promo
   ```
   Emits exact millisecond-timed `promo_voiceover.mp3`, `promo_voiceover.srt`, and breath-pause-aligned `promo_timeline.json` (`--lead-ms 60`, restrained `sfx_cues` with `min_sfx_gap >= 1.8s`).
   *(If you already have an `.srt`, run `ads srt ./voice.srt` directly.)*
2. **Choreograph Deterministic `window.renderAt(t)`**:
   - Copy `../asset-driven-designer/templates/motion_showreel_master.html` as your starting scaffold.
   - Keep `window.TIMELINE_SPEC` as the **Single Source of Truth**.
   - **Never** use `Math.random()` or `Date.now()`; animate real state transitions & spatial handoffs rather than simultaneous fade-in cards.
3. **Preview-First Audit (Determinism + Multi-Keyframe DOM + Contact Sheet)**:
   ```bash
   ads motion ./promo.html --timeline-json ./motion_out/promo_timeline.json --size 1280x720 --fps 30 --out-dir ./motion_out
   ```
   Verify `determinism.passed == true`, `black_frame_flags == []`, `total_errors == 0`, and inspect `*_contact_sheet.png` via `read_file`.
4. **Render Final MP4 / GIF with Restrained `-16dB` SFX Auto-Mix**:
   ```bash
   ads motion ./promo.html \
     --timeline-json ./motion_out/promo_timeline.json \
     --audio ./motion_out/promo_voiceover.mp3 \
     --mix-sfx --sfx-volume-db -16 \
     --size 1920x1080 --fps 30 --export mp4,gif --out-dir ./motion_out
   ```
5. **Deliver**: Return final MP4/GIF, `*_contact_sheet.png`, `*_sfx_cues.json`, and editable HTML source.
