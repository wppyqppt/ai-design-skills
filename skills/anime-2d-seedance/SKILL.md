---
name: anime-2d-seedance
description: >-
  End-to-end Japanese 2D TV anime and cel-shaded short film production workflow for Seedance
  (AI日式2D动画 / 剧情短片 / 番剧分镜 / Seedance提示词). Covers flat cel-shaded TV character
  turnaround sheets, GPT Image fish-scale noise washing, outdoor scene design sheets vs.
  Blender MCP indoor 3D space blocking, 5-second tail video continuation, 3–5s voice timbre
  anchoring, 6-part Seedance storyboard prompts, localized cut re-rolls, and UVR5/SFX/MIDI+VST+Suno
  audio post-production. Use whenever the user wants to plan, storyboard, generate, or polish
  Japanese 2D anime clips or multi-cut animated shorts.
---

# Anime 2D Seedance Producer (日式 2D 动画制片技能)

A specialized production SOP for **Japanese 2D TV anime shorts & multi-cut dialogue scenes** powered by **Seedance** and cross-agent image/video/3D/audio tooling.

> **Working Directory Convention**: Let `<SKILL_DIR>` denote the directory containing this `SKILL.md` (e.g., `~/.agents/skills/anime-2d-seedance`, `~/.claude/skills/anime-2d-seedance`, `~/.cursor/skills/anime-2d-seedance`, or `.agents/skills/anime-2d-seedance`). All relative paths below resolve from `<SKILL_DIR>`.

---

## Reference Map

- **Full Technical SOP**: [anime_2d_seedance_guide.md](./references/anime_2d_seedance_guide.md) — Complete production pipeline: timing/exposure sheets (1-on-2 / 1-on-3), turnaround prompt template, wash SOP, scene consistency trio, 6-part Seedance prompt template, white-model camera blocking, and audio/music post-production.
- **Anime Style Anchors & Redlines**: [style_anchors_anime.md](./references/style_anchors_anime.md) — Concrete anime studio anchors (`anime-houbunsha`, `anime-mappa-cinema`, `anime-retro-ova`) and anti-AI-slop rules (avoiding painterly Live2D puppets & 3D plastic drift).

---

## Mandatory 5-Stage Production Protocol

### Stage 0: Style Anchor, Scope & Effortless Brief
1. **Pick One Concrete Anime Studio Anchor** from [style_anchors_anime.md](./references/style_anchors_anime.md) (`anime-houbunsha`, `anime-mappa-cinema`, or `anime-retro-ova`). Avoid generic high-saturation "Shinkai/Ghibli glow" clichés unless explicitly requested.
2. **Clarify Only Missing Essentials**: Infer camera pacing and timing from short natural prompts; ask at most 3–4 focused questions once if characters, setting (outdoor vs. complex indoor dialogue), target duration, or audio approach are genuinely unclear.
3. **Verify Unstable Facts**: When creating fan-works (二创) or adapting an existing IP, verify character outfits, relationships, and voice cues before writing prompts.

### Stage 1: Asset Preparation (Turnaround Sheets, Scene Consistency & Voice Anchors)
Follow Section 2 of [anime_2d_seedance_guide.md](./references/anime_2d_seedance_guide.md):
1. **TV Character Turnaround Sheets** (*Never* feed painterly Pixiv illustrations directly into video generation):
   - Layout: Pure white background, left 3/4 = front/side/back full-body turnaround, right 1/4 = large facial expression close-up.
   - Style: Clean fluid lineart, flat cel shading, clear shadow planes suitable for multi-animator consistency.
   - **Wash SOP**: If GPT Image output shows fish-scale color mottling when zoomed in, run a smooth upscale → proportional downscale wash before using it as a video reference.
2. **Scene Consistency Strategy**:
   - **Outdoor / Open Spaces**: Generate a TV art setting sheet (left 3/4 eye-level panorama + right 1/4 aerial view + bottom color keys) and explicitly **unlock camera/composition** in video prompts.
   - **Indoor Multi-Cut Dialogue (1–3 min)**: Use an available **Blender MCP** (e.g., local port `9876`) to block a white-model room + character positions, export a 45° master view and per-cut camera angles, then render matching TV art backgrounds to prevent spatial continuity errors.
   - **Long Multi-Segment Continuation**: Trim the **last 5 seconds** of the preceding clip as video reference input for the next segment, paired with a `【前情提要】` recap.
3. **Voice Reference Audio**: Prepare **3–5 seconds** of clean, expressive speech per speaking character to anchor vocal timbre across cuts.
4. *(Optional Asset Hub Compounding)*: If sister skill `asset-driven-designer` is installed, save sheets & clips under its `assets/library/{character_sheet,scene_design,video_ref}/` and run `ingest_assets.py` for searchable reuse.

### Stage 2: 6-Part Seedance Prompt & Camera Blocking
Assemble the standard **6-Part Seedance Prompt** (exact template in [anime_2d_seedance_guide.md](./references/anime_2d_seedance_guide.md)):
1. `【美术风格】` — Concrete TV anime style + explicit exposure timing (`1拍2` 12fps action / `1拍3` 8fps dialogue under 24fps).
2. `【场景参考】` — Bind scene sheet `[imageN]`, explicitly declaring it inherits location/style/lighting **only** (never original framing/camera angle; current storyboard framing takes priority).
3. `【前情提要】` — 2–3 sentences describing the ending pose, location, and emotion of the previous 5s clip (omit or set opening context for Clip 1).
4. `【人物指示】` — Map each character sheet `[image1..k]` and voice anchor `[audio1..k]`.
5. `【禁止事项】` — Ban subtitles, text, watermarks, BGM, 3D plastic/CG stiffness, and overly smooth optical-flow interpolation; preserve dialogue & ambient SFX.
6. `【分镜】` — Structured `C1..Cn` cuts with `[景别, 运镜, 前景指示] + 动作 + 情绪 + 台词：【……】 + 交互`.

For complex 360° orbits or fly-throughs, block a white-model camera path via Blender MCP first and pass the exported camera reference clip into Seedance.

### Stage 3: Generation, Frame Inspection & Localized Re-Rolls
1. Submit via any connected Seedance-capable video tool/MCP (e.g., Seedance 2.5 / 2.0 Fast), **or** deliver clean, copy-ready 6-part prompts + asset checklist when no video generation tool is connected.
2. Inspect generated clips via FFmpeg keyframe extraction (or any connected multimodal video analyzer) for:
   - Anatomy/hand glitches, lineart wobble, or accidental 3D/painterly drift;
   - Spatial orientation & eyeline continuity across cuts (`180-degree rule`);
   - Unintended subtitles, watermarks, or BGM bleed.
3. **Localized Cut Re-Roll**: If `C1/C3/C5` look strong and only `C2/C4` break, re-roll **only** `C2/C4` and splice — never discard working cuts.

### Stage 4: Audio Refinement, Music & Photographic Post-Production
1. **Dialogue & Breath Pacing**:
   - Prefer Seedance native emotional dialogue (anchored to 3–5s voice refs); use TTS / voice-clone tools only for narration or emergency pick-ups.
   - Leave natural reaction & breath gaps (`0.25–0.6s`) between spliced dialogue lines — never butt-cut words back-to-back.
   - Strip background noise from strong vocal takes via **UVR5 (MDX)** or an installed AI voice-isolation tool.
2. **SFX & BGM**:
   - Layer clean SFX (royalty-free libraries like Pixabay or sound-gen tools): risers, percussion hits, HP/LP filters, spatial reverb.
   - Music routes: original **OST** (fan-works), **Suno / AI music** prompts, or **precision beat-synced MIDI + local VST + Suno polish** for action beats.
3. **Photographic Finishing Pipeline**:
   ```text
   原片 (Raw Cuts) → 统一调色 (Color Grade) → 赛璐璐/胶片微纹理 (Subtle Grain) → 柔光摄影滤镜 (Soft Diffusion)
   ```
   Deliver final cut alongside a concise **《动画资产与分镜交付清单》** (style anchor, turnaround/scene/voice asset paths, 6-part prompts used, re-roll notes, and post-production checklist).
