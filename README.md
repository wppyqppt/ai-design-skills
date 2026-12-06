# AI Design Skills

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38BDF8.svg)](./LICENSE)

面向 AI Agent（Antigravity / Claude Code / Codex / Cursor 等）的开源视觉设计与动画技能集合，内置**双模式可视化 Web Studio**。

- 🌐 **在线交互游乐场（GitHub Pages）**：https://wppyqppt.github.io/ai-design-skills/ （零安装体验 5 套母版换肤、改字、9 秒动效时间轴、SRT 口播对齐、98 变量色阶浏览与实时 DOM 质检）
- 🖥️ **本地全功能 Web Studio**：运行 `python3 web_studio/server.py` 后访问 `http://127.0.0.1:8765`，自动解锁本地 SQLite 资产上传入库、3×3 安全区热力图检索、Playwright 完整质检与 `@2x PNG / 矢量 PDF / MP4 / GIF` 一键导出。

---

## 效果预览 / Showcase

> 以下所有成图与动效均由 `skills/asset-driven-designer` 自身工具链真实渲染，并通过 `render_and_audit.py` / `render_motion.py` **零报错质检**生成。

### 1. 一键 Brand Token 换肤三联对比（`default_tech` / `editorial_minimal` / `vibrant_campaign`）
![Brand Token Switch Comparison](./docs/showcase/brand_switch_comparison.png)

### 2. Bento Grid 产品发布看板 & 全屏主视觉安全区合成（`@2x` 超采样）
| Bento Grid 产品看板 (`ui_bento_showcase.html`) | 全屏主视觉 + 自适应渐变遮罩 (`poster_hero_composite.html`) |
|---|---|
| ![Bento Showcase](./docs/showcase/bento_showcase.png) | ![Hero Composite](./docs/showcase/hero_composite.png) |

### 3. 代码级确定性动效预览（GIF + 9 格 Contact Sheet）
| 9 秒确定性动效预览 (`motion_preview.gif`) | 多关键帧审片 Contact Sheet (`motion_contact_sheet.png`) |
|---|---|
| ![Motion Preview GIF](./docs/showcase/motion_preview.gif) | ![Motion Contact Sheet](./docs/showcase/motion_contact_sheet.png) |

---

## 收录 Skills

| Skill | 路径 | 定位与核心能力 |
|---|---|---|
| **asset-driven-designer** | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | **全链路资产驱动视觉与代码动效中枢**：SQLite+FTS5 中英双语多维视觉资产库（K-Means 主色 / 3×3 九宫格安全区 / CIE Lab ΔE 色差 / 视频抽帧）、Refactoring UI 96 变量 Design Tokens、5 套零外网依赖 HTML5/CSS Variables 静态与确定性动效母版、Playwright DOM 几何与 WCAG 阻断级质检、SRT 口播呼吸停顿对齐与克制音效节拍表。 |
| **anime-2d-seedance** | [`skills/anime-2d-seedance/`](./skills/anime-2d-seedance/) | **日式 2D 动画制片技能（Seedance）**：TV 动画平涂三视图模板、GPT Image 去鱼鳞纹洗图 SOP、室外设定图解放构图 / 室内 Blender MCP 锁空间、尾部 5 秒视频续接、3–5 秒角色音色锚定、Seedance 6 段式分镜提示词、局部重抽与 UVR5 / SFX / MIDI+VST+Suno 后期流程。 |

---

## 模块架构

### 1. `asset-driven-designer` 双轨生产架构
1. **Track A · 静态视觉设计**
   - 7 套静态生产母版：瑞士网格海报 (`poster_swiss_grid.html`)、全屏底图+自适应渐变遮罩毛玻璃舱 (`poster_hero_composite.html`)、12 列 Bento 看板 (`ui_bento_showcase.html`)、16:9 三版式演示文稿 (`slide_deck_master.html`)、小红书/IG 3:4 滑动套图 (`social_carousel_master.html`)、1200×630 Open Graph 分享卡 (`og_card_master.html`)、版本更新日志长图 (`changelog_infographic.html`)；
   - 一键切换 `default_tech` / `editorial_minimal` / `vibrant_campaign` 三套 Design Tokens，自动执行破图、拉伸、溢出、6% 安全边距、WCAG 阻断级对比度及 *Refactoring UI* 自动化 DOM 质检，导出 `@2x` PNG、矢量 PDF 与 16:9 / 9:16 / 3:4 多尺寸套图。
2. **Track B · 代码级确定性动效视频（MP4 / GIF）**
   - 基于 `motion_showreel_master.html` 暴露的确定性 `window.renderAt(t)` 与单一真相源 `window.TIMELINE_SPEC`；
   - 支持 `--srt` 口播字幕呼吸停顿自动切镜（含 60ms 视觉提前量与克制 SFX 节拍表导出）、任意分镜数与 `MM:SS.cc` 时间码、位级确定性双渲校验、多关键帧 DOM 质检、9 格 Contact Sheet 预览先行，以及 FFmpeg 无损管道合成 MP4 / GIF。

### 2. `anime-2d-seedance` 独立 2D 动画制片流
- 与静态/代码动效解耦，聚焦日式 TV 二维动画作画规范（1 拍 2 / 1 拍 3 律表、芳文社 / MAPPA / 复古 OVA 风格锚点、6 段式 Seedance 分镜提示词、白膜运镜流与声音/摄影后期）；如同时安装了 `asset-driven-designer`，可直接复用其本地资产库索引沉淀三视图与场景设定图。

---

## 快速安装与初始化

### 1. 安装到任意 Agent 的 Skill 目录

```bash
# 方式 A：标准 skills CLI 一键安装（自动适配 Claude Code / Cursor / Codex / Antigravity 等）
npx skills add wppyqppt/ai-design-skills

# 方式 B：手动克隆并安装到对应 Agent 目录
git clone https://github.com/wppyqppt/ai-design-skills.git

# 按你使用的 Agent 任选目标目录（也可放到项目 .agents/skills/）
SKILLS_ROOT="$HOME/.agents/skills"        # 通用标准
# SKILLS_ROOT="$HOME/.claude/skills"      # Claude Code
# SKILLS_ROOT="$HOME/.cursor/skills"      # Cursor
# SKILLS_ROOT="$HOME/.gemini/antigravity/skills" # Antigravity

mkdir -p "$SKILLS_ROOT"
cp -R ai-design-skills/skills/asset-driven-designer "$SKILLS_ROOT/"
cp -R ai-design-skills/skills/anime-2d-seedance "$SKILLS_ROOT/"
SKILL_DIR="$SKILLS_ROOT/asset-driven-designer"
```

### 2. 安装 Python 依赖与 Playwright Chromium 驱动

```bash
pip install -r "$SKILL_DIR/requirements.txt"
python3 -m playwright install chromium
```
*(如需导出 MP4 / GIF 或入库 `.mp4` 视频素材，请确保本机已安装 `ffmpeg`。)*

### 3. 初始化本地素材库索引

```bash
# 增量扫描内置样本库并建立 references/assets.db（SQLite + FTS5）
python3 "$SKILL_DIR/scripts/ingest_assets.py"
```

---

## 常用 CLI 速查

```bash
# 替换为你的实际安装目录（如 ~/.agents/skills/asset-driven-designer）
SKILL="${SKILL_DIR:-$HOME/.agents/skills/asset-driven-designer}"

# 1. 多维资产检索（FTS5 + CIE Lab 色差 + 安全区 + 明暗度）
python3 "$SKILL/scripts/query_assets.py" \
  --query "tech hero" --type bg --ratio 16:9 \
  --prefer-zone left-column --target-hex "#0F172A" --brightness dark

# 2. 静态模板 DOM 几何质检 + @2x PNG / 矢量 PDF 导出
python3 "$SKILL/scripts/render_and_audit.py" \
  "$SKILL/templates/poster_hero_composite.html" \
  --size 1920x1080 --scale 2 --export png,pdf --out-dir ./exports

# 3. 运行时一键换肤 + 16:9 / 9:16 / 3:4 多尺寸延展套图（或 --all-slides 逐页质检 PPT）
python3 "$SKILL/scripts/render_and_audit.py" \
  "$SKILL/templates/poster_swiss_grid.html" \
  --brand editorial_minimal --multi-size 16:9,9:16,3:4 --scale 2 --export png --strict --out-dir ./exports

python3 "$SKILL/scripts/render_and_audit.py" \
  "$SKILL/templates/slide_deck_master.html" \
  --all-slides --size 1920x1080 --scale 2 --export png,pdf --strict --out-dir ./exports

# 4. 代码动效预览（确定性校验 + 全镜头关键帧质检 + 9 格 Contact Sheet）
python3 "$SKILL/scripts/render_motion.py" \
  "$SKILL/templates/motion_showreel_master.html" \
  --size 1280x720 --fps 30 --strict --out-dir ./motion_exports

# 5. 口播 SRT 节拍自动对齐 + 音效节拍表 + MP4 导出
python3 "$SKILL/scripts/render_motion.py" \
  "$SKILL/templates/motion_showreel_master.html" \
  --srt ./voiceover.srt --audio ./voiceover.mp3 \
  --size 1920x1080 --fps 30 --export mp4 --strict --out-dir ./motion_exports

# 6. 运行全量自动化回归测试（入库 / 双语检索 / 全模板×全品牌×多尺寸 / 动效 SRT）
python3 "$SKILL/tests/smoke_test.py"
```

---

## 目录结构

```text
ai-design-skills/
├── README.md
├── LICENSE
├── .gitignore
└── skills/
    ├── asset-driven-designer/
    │   ├── SKILL.md
    │   ├── requirements.txt
    │   ├── assets/library/          # 内置示例底图、SVG 图标与插画
    │   ├── brands/                  # 3 套 96 变量 Design Tokens JSON
    │   ├── references/              # 源注册表、Refactoring UI 规则、风格锚点、红线
    │   ├── scripts/                 # 入库、检索、静态质检导出、SRT 节拍对齐、动态视频渲染 CLI
    │   ├── templates/               # 5 套零外网依赖 HTML5 + CSS Variables 母版骨架
    │   └── tests/                   # 自动化回归测试套件（smoke_test.py）
    └── anime-2d-seedance/
        ├── SKILL.md
        └── references/              # Seedance 日式 2D 动画制片指南与番剧风格锚点/红线
```

---

## License

[MIT](./LICENSE)
