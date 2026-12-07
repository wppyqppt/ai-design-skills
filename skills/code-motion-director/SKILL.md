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

## `window.TIMELINE_SPEC` Canonical JSON Schema

Every Track B motion HTML file MUST declare `window.TIMELINE_SPEC` using the following canonical schema (note: `sfx_cues` uses canonical `"t"` in seconds; `"time"` is accepted as a compatibility alias, and cues missing both raise a validation error):

```json
{
  "duration": 8.0,
  "fps": 30,
  "shots": [
    {
      "id": 1,
      "name": "hook_intro",
      "start": 0.0,
      "end": 2.6,
      "peak_t": 1.3
    },
    {
      "id": 2,
      "name": "data_morph",
      "start": 2.6,
      "end": 5.4,
      "peak_t": 4.0
    },
    {
      "id": 3,
      "name": "closing_resolve",
      "start": 5.4,
      "end": 8.0,
      "peak_t": 6.8
    }
  ],
  "holds": [
    { "start": 1.2, "end": 2.4, "reason": "headline readability beat" }
  ],
  "subtitles": [
    { "start": 0.1, "end": 2.3, "text": "第一句开场白。" },
    { "start": 2.7, "end": 5.1, "text": "第二句数据变化展示。" }
  ],
  "sfx_cues": [
    { "t": 0.0, "type": "soft_riser_in", "label": "opening" },
    { "t": 2.54, "type": "air_whoosh_clean", "label": "shot2_anticipation" },
    { "t": 5.34, "type": "warm_sub_resolve", "label": "closing_resolve" }
  ]
}
```

### Interactive Preview & Overflow Mask Conventions
- **Player Control Bars**: Wrap any interactive browser playback bar (`Play/Pause`, scrubber, timestamp) in `data-audit-role="player-controls"` (and hide when `?manual=1` is active) so `ads audit` / `ads motion` exempts it from the 6% video safe-margin check.
- **Marquee & Reveal Masks**: Wrap kinetic marquees or slide-in text reveals inside an `overflow: hidden` (or `overflow: clip`) mask container; `audit.js` computes the clipped visible intersection automatically and ignores completely off-mask elements.
- **Determinism Hashing**: `render_motion.py` computes SHA-256 over decoded raw RGB pixel bytes (`exact_sha256_match`) so identical frames never fail due to PNG metadata/compression variance.
