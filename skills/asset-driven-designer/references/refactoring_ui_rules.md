# Refactoring UI Tactical Rulebook (融合设计约束手册)

Distilled from *Refactoring UI* (Adam Wathan & Steve Schoger) as the **constraint, hierarchy, and critique layer** for `asset-driven-designer`.

---

## 1. The Twelve Laws (十二条铁律)
1. **Hierarchy is the job**：让重要性肉眼可见比堆砌装饰重要十倍。
2. **Emphasize by de-emphasizing**：主体不够突出时，优先弱化周围竞争元素，而不是把主体越做越吵。
3. **Every value comes from a system**：字号、间距、色阶、阴影、圆角全部来自 `brands/*.json` 预设体系，杜绝拍脑袋的孤立数值；任意两级数值差距 ≥ 25%。
4. **Start with too much white space and remove it**：从“过多留白”起手再向内微调，永远不要从拥挤往外挤。
5. **Space around a group > space within it**：组间间距必须显著大于组内间距，杜绝“歧义间距”。
6. **Size is not the only lever**：用「2 种字重（400/500 + 600/700）× 3 级文字色（Primary / Secondary / Muted）」建立清晰层级；UI 正文禁止使用 `< 400` 极细字重。
7. **Never put grey text on a colored background**：彩底次级文字必须采用**背景同色相、调高/调低明度**的色值（使用 `--text-on-colored-secondary`），禁止放中性灰或低透明度白字。
8. **Semantics are secondary to hierarchy**：单画面最多 **1 个 Primary CTA**、少量 Secondary 按钮、其余降级为 Tertiary 文本/幽灵按钮（**AP-18 豁免**：Design System 活文档与组件沙盒展示页允许并列演示 Primary/Secondary/Ghost/Danger 多态按钮矩阵）。
9. **Choose elements semantically, style them hierarchically**：HTML 标签按语义选择，视觉大小按层级决定（小节标题常以小号大写眉标呈现）。
10. **Light comes from above**：凸起元素 = 顶部 1px 亮高光边（`--bevel-raised-top`）+ 底部双层柔影；凹陷元素 = 顶部内影（`--bevel-inset-top`）。
11. **Proportional typography**：行宽 45–75 字符（中文 ~28–36 字）；行高与字号成反比（大标题 `1.0–1.2`，正文 `1.5–1.75`）、与行宽成正比；大标题字距按语种/字形区分（拉丁/几何无衬线使用 `-0.025em`，中文宋体/东方美学奢华展示主标推荐微正字距 `+0.02em` 至 `+0.06em`），全大写眉标正字距（`+0.08–0.12em`）。
12. **Never rely on color alone**：状态与趋势必须同时具备图标、符号或文字标签。

---

## 2. Fixed Causal Review Sweep Order (固定因果评审顺序)
During Stage 5 (Visual Director Review), inspect the exported `@2x` PNG strictly in this causal order — fixing an earlier layer frequently dissolves later cosmetic issues:

```text
hierarchy → layout & spacing → typography → color → depth → images → finishing touches
```

---

## 3. Text-Over-Image Contrast Toolkit (图上落字四法 §7.2)
When placing text over a photo/hero background whose `safe_zones_json` edge variance > 18 or midtone brightness is 42–62, combine one or more:
1. **Directional Gradient Scrim** (`--scrim-left` / `--scrim-right` / `--scrim-top` / `--scrim-bottom`) — default first choice.
2. **Lower Image Contrast + Adjust Brightness** (`filter: contrast(0.85) brightness(0.75)`) — tames high-dynamic-range photography.
3. **Colorize / Duotone Wash** — tint image with brand hue (`--primary-900` overlay with `mix-blend-mode: multiply`).
4. **Subtle Tight Text Shadow** (`0 1px 3px rgba(0,0,0,0.45)`) — micro-lift without muddy outer glow.

---

## 4. Images & Icons Sizing Discipline (§7.3–7.4)
- **Icons have an intended size (16–24px)**：绝不将 24px 图标直接拉大到 64px+ 充当插画；需要更大视觉体量时，必须保持图标本身 `18–24px`，外套 `40–56px` 的 `--accent-soft` 圆角徽章容器（`.icon-badge`）。
- **Prevent background bleed**：用户上传图或与画布色相近的卡片配图，使用 `box-shadow: var(--img-bleed-ring)`（`inset 0 0 0 1px rgba(...)`）防边缘融合，而非生硬外边框。

---

## 5. Depth & Finishing Touches (§6 & §8)
- **Dual-Part Shadows (`--elevation-1` .. `--elevation-5`)**：由「远距柔和主光影 + 近距深色环境遮蔽影」两层叠加，模拟真实光源。
- **Use Fewer Borders**：需要分隔元素时，优先按以下顺序替代传统 1px 实线边框：
  1. 双层海拔阴影（`--elevation-2` / `--elevation-3`）；
  2. 相邻两级底色差（`--bg-canvas` vs `--bg-surface` vs `--bg-elevated`）；
  3. 明显拉大的组间留白（`--space-8` / `--space-12`）。
- **Accent Border Highlight**：重点卡片或提示舱可仅在顶部/左侧加一条 `3px–4px` 的 `--accent-primary` 强调边条，克制提神。
- **9-Shade Palette Synthesis Algorithm (§5.3–5.4)**：合成自定义品牌色时，先定 `500` 基准色 → 定 `900`（最暗）与 `100`（最亮）边界 → 补 `700/300` → 填 `800/600/400/200`；明度远离 50% 时适当提高饱和度，并向亮色相（60°/180°/300°）或暗色相（0°/120°/240°）旋转 ≤ 20–30° 避免发灰。

---

## 6. Style Anchor & Scenario Exemption Matrix (风格锚点与场景豁免表)
以下场景属于合法设计语言或展示诉求，显式豁免对应 Refactoring UI / Anti-Pattern 规则，评审与审校不得误判：

| 规则编号 | 默认基线要求 | 适用风格锚点 / 场景 | 显式豁免细则 |
| :--- | :--- | :--- | :--- |
| **AP-16** | 少用重边框，优先用底色差与柔影分区 | `neo-brutalism`（新粗野主义 / 包豪斯波普） | `2–3px` 纯黑实线边框与零模糊硬偏移实影（如 `6px 6px 0 #100F0C`）为核心视觉语言，显式豁免 AP-16 |
| **AP-17** | 拉丁/几何无衬线大标题使用 `-0.025em` 负字距 | 中文宋体 / `east-asian-monograph` / 东方美学奢华展示主标 | 区分语种与字形：拉丁/几何无衬线大标题用 `-0.025em`，中文宋体/东方美学展示主标推荐微正字距 `+0.02em` 至 `+0.06em` |
| **AP-18** | 单画面最多 1 个 Primary CTA | Design System 活文档 / 组件沙盒展示页（Component Sandbox） | 允许并列演示 `Primary` / `Secondary` / `Ghost` / `Danger` 等多态按钮矩阵，标注 `data-audit-role="component-sandbox"` 或 `data-audit-exempt="AP-18"` 时同步豁免自动化告警 |
