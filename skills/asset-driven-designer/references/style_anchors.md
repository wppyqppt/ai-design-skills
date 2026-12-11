# Style Anchors & Anti-AI-Slop Calibration

Distilled from best-in-class design engineering catalogs (`web-design-engineer` / `motion-showreel` in `ConardLi/garden-skills`) to anchor concrete aesthetic direction and eliminate generic "AI-generated" cliches.

---

## 1. Step 0 — Fact Verification Gate (事实先于设计)
Before writing copy, metrics, product specs, or timelines around a real brand, SDK, device, or event:
- Verify unstable facts (version numbers, release dates, official slogans, pricing) from authoritative sources or user-provided documents.
- Never fabricate placeholder specs disguised as real product facts. If missing, ask the user or explicitly label draft copy as `[待确认数据]`.

## 2. Smart Clarification Matrix (按信息密度决定是否追问)
| User Input Density | Action |
|---|---|
| Vague ("帮我做张海报 / 做个动画") | Ask 3–4 focused questions once: 目标受众、核心信息/口播、风格锚点（可从下方选 1 个）、输出形态（静态 / 代码动效）与尺寸。 |
| Clear brief with copy & goal | Skip redundant interviews — immediately select token + style anchor and enter Stage 1/2 execution. |
| Visual reference / screenshot supplied | Match its grid, temperature, type weight, and spacing rhythm directly instead of inventing a conflicting theme. |

---

## 3. Named Style Anchor Catalog (风格锚点速查库)

Pick **one** concrete anchor (or combine at most two compatible ones) rather than vague adjectives like "modern" or "clean":

| Anchor ID | Reference Lineage | Recommended Token | Visual & Motion Signature |
|---|---|---|---|
| **linear-precision** | Linear / Raycast / Vercel | `default_tech` | Deep cool-slate canvas (`#070B14`), hairline 1px top light bevels, tight negative-tracked headings, crisp Expo-out motion (`240–480ms`), zero gaudy neon glow. |
| **apple-keynote** | Apple HIG / Keynote | `default_tech` or light | Generous 40%+ negative space, monumental single-stat Bento hero tiles, restrained high-contrast imagery, physically smooth decelerating slides. |
| **swiss-editorial** | International Typographic Style / Monocle | `editorial_minimal` | Exposed subtle 12-col grid rails, corner metadata headers/footers, serif display + mono metadata, terracotta/vermilion focal dot, calm deliberate motion. |
| **dieter-rams-braun** | Braun / Teenage Engineering | `editorial_minimal` | Warm off-white / matte grey surfaces, strict functional geometry, tactile inset/raised light-from-above controls, one surgical orange/red indicator accent. |
| **muji-aesop-quiet** | MUJI (Kenya Hara) / Aesop | `editorial_minimal` | Warm parchment stone ramp, abundant unhurried whitespace, restrained photography with soft inner ring, zero decorative clutter. |
| **kinetic-campaign** | Nike / Spotify Wrapped / Risograph | `vibrant_campaign` | Bold compressed/grotesk display type, electric coral/amber contrast, punchy spring overshoot motion (`stagger 65ms`), strong directional scrim over energetic visuals. |
| **risograph-print** | Indie Zines / Riso Duotone Press | `--neutral-temp paper` + spot ink (e.g. Prussian `#1D3E6E` + vermilion `--accent-hex "#FF4D2E"`) | Uncoated warm cotton paper canvas, 2-color overprint layers (`data-riso-overprint`, `mix-blend-mode: multiply`), halftone grain, micro chop stamps (`data-audit-role="stamp"`), zero glossy glassmorphism. |
| **gorpcore-editorial** | Arc'teryx Veilance / Snow Peak / POPEYE | `--hex "#4A5D3F" --accent-hex "#FF5500" --neutral-temp stone` (or `graphite`) | Outdoor technical earth-tone base (moss/slate/stone) punctured by surgical signal-orange callouts, topographic contour hairlines, gear-spec tables, rugged utilitarian badges. |
| **neo-brutalism** | Gumroad / Brutalist Poster Archive | `--neutral-temp paper` or `graphite` + high-clash `--accent-hex` | Exposed 2–3px solid ink borders, zero-blur hard offset shadows (`4px 4px 0`), heavy grotesk display headlines, unapologetic primary color blocks and tabular stickers. |
| **aerospace-cad** | NASA Mission Control / Braun Telemetry / CAD Drawings | `--neutral-temp graphite --neutral-tint none` (or deep Prussian blueprint) | Precision coordinate ticks, crosshairs, monospaced technical callouts, hairline orthographic diagrams, pure carbon/blueprint substrate with zero murky green/purple tint drift. |
| **east-asian-monograph** | Sugiura / Japanese & Chinese Architecture Monographs | `--neutral-temp stone` + low-sat anchor (`S < 20%`, e.g. `#57534E`) | Restrained limestone/travertine tonal scale (protected from forced saturation boost), Songti/Mincho serif display, wide breathing margins, optional vertical rhythm & subtle vermilion seal (`data-audit-role="stamp"`). |
| **storybook-playful** | Children's Natural Science Picture Books / Botanical Field Guides | `--mode light --neutral-temp paper --bg-hex "#FFFBF0" --palette-extra "#F59E0B,#10B981,#EC4899,#3B82F6"` | Warm cream paper ground, generous soft rounded corners (`20–28px`), 4-color high-value low-glare nature palette (`--accent-3-*` / `--accent-4-*`), gentle clay-tactile layered depth (soft inner highlight + warm diffuse lift), friendly rounded typography with zero harsh neon. |
| **retro-pixel-os** | 1990s Desktop OS / Classic Macintosh & Windows 95 / Game Boy Telemetry | `--font-style mono --neutral-temp stone` (or `--neutral-temp graphite`) + `--style neo-brutalism` | Stepped pixel-art borders (`shape-rendering="crispEdges"`, zero border-radius), classic bevel titlebars and bottom taskbar dock, optional subtle CRT scanline overlay (`opacity <= 0.08`), monospaced HUD telemetry readouts and pixel icons. |

*(Japanese 2D anime studio anchors — `anime-houbunsha`, `anime-mappa-cinema`, `anime-retro-ova` — live in sister skill `anime-2d-seedance`.)*

### Multi-Slide Social Carousel Rhythm (暗封面 + 亮内页节奏)
Multi-card carousels (Xiaohongshu / Instagram 3:4) do **not** need to lock every slide to a single dark or light polarity:
- **Dark Cover + Light Interior (暗封面 + 亮内页)**: Use a high-contrast dark or full-bleed photographic cover on Slide 1 to stop scroll in dense feeds, then pivot Slides 2–4 to a warm paper or stone reading ground (`--bg-canvas: #F6F3EC` / `#FAF8F4`) via slide-scoped CSS variable overrides so dense takeaways, checklists, and diagrams remain effortless to read and save.
- Preserve cross-slide continuity through shared top/bottom index rails, consistent typography pairing, and a single recurring accent color across both dark and light slides.

---

## 4. Anti-AI-Slop Blacklist (拒绝“一眼 AI 味”)

### Static UI & Poster Slop (禁止出现)
1. **Default Purple-Blue Neon Gradient + Floating Glass Cards**: Do not default to generic `#6366F1 → #A855F7` glowing gradients with centered H1 and 3 identical icon-title-paragraph cards.
2. **Unmotivated Glows & Drop Shadows**: Never slap `box-shadow: 0 0 30px purple` on every card; reserve accent glow strictly for a single primary CTA or focal telemetry bar.
3. **Fake Dashboard Clutter**: Every KPI number, badge, and micro-tag must serve the brief; cut decorative "Live · 99.9%" pills that add zero meaning.
4. **Generic Icon-Bullet Fatigue**: Avoid identical 3-column checkmarks when an asymmetric Bento split or visual comparison tells the story faster.

### Motion & Video Slop (禁止出现)
1. **Simultaneous Fade-In Soup**: Never make every element fade in together (`opacity: 0 → 1`) with identical easing and zero spatial choreography.
2. **Slide-Card Disguised as Video**: A motion showreel must show **object state transitions & spatial continuity** (bars morphing, numbers rolling, scenes sliding/zooming with continuity), not static title cards swapping every 3 seconds.
3. **Unintentional Dead Air / Static Holds**: Any pause longer than `1.2s` must be an intentional readability beat declared in `TIMELINE_SPEC.holds`.
4. **Random Frame Noise / Flicker**: Deterministic `renderAt(t)` must NEVER use `Math.random()` or wall-clock `Date.now()` — identical `t` must yield bit-identical pixels.
