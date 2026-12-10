# AI Design Skills v2.4

**中文** · [English](./README_EN.md)

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-38BDF8.svg)](./LICENSE)
[![Version: 2.4.0](https://img.shields.io/badge/Version-2.4.0-10B981.svg)](https://github.com/wppyqppt/ai-design-skills/releases)

面向 AI Agent（Antigravity / Claude Code / Codex / Cursor 等）的开源视觉设计与动画技能集合，内置**一键项目发布会物料工厂（`ads launch-kit`）**、**微信公众号推文全套排版与封面引擎（`ads wechat`）**、**全网联邦素材检索底座（250 个本地离线资产 + 14 个开源仓库 + 6 大外部设计 API）**、**24 套离线母版（20 静态 + 4 动效）+ 6 套内置品牌预设 + 16 个原子拼装区块 + 5 大远程分包**、**零构建 Visual Web Studio** 与 **Antigravity SEP-1865 MCP App 侧边栏交互画布**。

- ✨ **v2.4 内核、模板与矢量库全面升级**：
  - **24 套离线母版（20 静态 + 4 动效）**：在 v2.3 基础上新增 **CAD 泳道架构图 (`cad_swimlane_architecture.html`)**、**科研双轴信息图 (`science_dual_axis_infographic.html`)**、**品牌规范活文档 (`brand_spec_living_doc.html`)**、**奢品画册海报 (`poster_luxury_monograph.html`)** 与 **Canvas 镜头运镜动效母版 (`motion_canvas_camera_master.html`)**。
  - **6 套内置品牌预设 & 生态色阶合成**：新增 `celadon_day`（青瓷日光）、`celadon_night`（青瓷暗夜）与 `riotgrid_brutal`（粗野网格）三套品牌预设；`design_core.color` / `tokens` 升级 HSL/WCAG 多背景对比度自愈与生态三色/中性色阶自动合成。
  - **250 个本地离线素材 & 分层检索引擎**：新增 **40 个先锋矢量图形库**（Bauhaus ×10 / HUD 遥测 ×10 / Ortho 正交工程线稿 ×10 / Y2K ×10）并将图标库扩充至 **162 个 SVG**；`query_assets.py` 支持分层文本匹配、图标族过滤与品牌 Logo 识别。
  - **像素级去噪审计 & 动效帧确定性校验**：像素审计引入边缘噪声裁剪与环形前景/背景采样过滤，动效渲染新增双渲帧确定性比对与 SFX 节拍表规范化。
- 📝 **微信公众号推文全套引擎（`ads wechat` + Web Studio「📝 公众号推文」）**：贴入 Markdown 实时渲染 4 套杂志/科技/极简/活力皮肤 + 自定义主色，全部样式烘焙为**纯行内 `style="..."` 一键复制到公众号后台不丢样式**，同步导出 **`750px` 手机一图流长图 PNG** 与 **`2.35:1` (`900×383 @2x`) 头条封面**（同步暴露 MCP 工具 `render_wechat_article`）。
- 🚀 **一键项目发布会物料工厂（`ads launch-kit`）**：指向任意本地仓库、`README.md` 或 GitHub URL，一条命令全自动提取项目简介、核心特性与安装命令，批量生成 **96 变量 WCAG 品牌 Token + 1200×630 OG 封面 + 1920×1080 9 节点架构图 + 5 页原生可编辑 `.pptx` / 矢量 `.pdf` + 4 张 3:4 小红书/IG 社媒套图 + 交互总览审片页**（支持 `--with-video` 追加终端打字机有声宣传 MP4），全程 Auto-Fix 零报错审校；同步暴露 MCP 工具 `generate_launch_kit` 与 Web Studio **🚀 Launch Kit** 双模面板。
- 🌐 **在线交互游乐场（GitHub Pages）**：https://wppyqppt.github.io/ai-design-skills/ （零安装体验 24 套母版换肤与分类检索、6 套内置品牌预设、250 个离线精选素材、**AI 一句话改图副驾驶**、动态 `[data-slot]` 画布直改、6% 安全线、浏览器端 Auto-Fix 自愈、品牌合成器与动效时间轴）
- 🤖 **AI 副驾驶指令栏（Web Studio）**：输入一句话需求（如“帮我做一张 AI 代码评审工具的 3 档定价页，深祖母绿暗黑风”）→ 自动语义选母版、合成 96 变量 WCAG 品牌色、填充全套槽位并跑完 Auto-Fix；内置免 Key `Smart Local` 引擎，也支持一键接入 Gemini / OpenAI 兼容（DeepSeek/OpenRouter）/ 本地 Ollama。
- 🧩 **Antigravity MCP App 插件（`Design Studio`）**：复制 `plugin/ai-design-skills/` 至 `~/.gemini/config/plugins/`，即可在 Antigravity 侧边栏 `+` 菜单与左侧栏直接打开交互式设计画布（`open_design_studio`）
- 🖥️ **本地全功能 Web Studio**：运行 `ads studio` 后访问 `http://127.0.0.1:8765`，常驻 `BrowserPool` 加持（热质检 ~730ms / 原生 PPTX 导出 ~875ms）
- 🔌 **统一 CLI (`ads`) + FastMCP Server**：安装 `pip install -e .` 即可使用全套 `ads` 命令（含 `ads launch-kit`、`ads wechat`、`ads template search/pull/packs`、`ads assemble`、`ads build-templates`），并向任意 MCP 客户端暴露 **12 个公开工具**、4 个 App 内部工具与 3 个 MCP Resources。

---

## 效果预览 / Showcase

> 以下所有成图与动效均由 `skills/asset-driven-designer` 自身工具链真实渲染，并通过 `render_and_audit.py` / `render_motion.py` **零报错质检**生成。

### 1. 一键 Brand Token 换肤三联对比（`default_tech` / `editorial_minimal` / `vibrant_campaign`）
![Brand Token Switch Comparison](./docs/showcase/brand_switch_comparison.png)

### 2. Bento Grid 产品发布看板 & 全屏主视觉安全区合成（`@2x` 超采样）
| Bento Grid 产品看板 (`ui_bento_showcase.html`) | 全屏主视觉 + 自适应渐变遮罩 (`poster_hero_composite.html`) |
|---|---|
| ![Bento Showcase](./docs/showcase/bento_showcase.png) | ![Hero Composite](./docs/showcase/hero_composite.png) |

### 3. v2.0 官方有声宣传片 & 代码级确定性动效预览（GIF + 9 格 Contact Sheet）
| v2.0 官方配音 + `-16dB` 混音宣传片 (`promo_v2_release.gif`) | 多关键帧审片 Contact Sheet (`motion_contact_sheet.png`) |
|---|---|
| ![v2.0 Promo Reel](./docs/showcase/promo_v2_release.gif) | ![Motion Contact Sheet](./docs/showcase/motion_contact_sheet.png) |

---

## 收录 Skills（模块化低上下文矩阵）

> 所有专业子技能均复用同一份共享核心引擎 [`packages/design_core/`](./packages/design_core/)；你既可以安装旗舰全能版 `asset-driven-designer`，也可以按任务只安装单个轻量子技能以大幅节省 Agent 上下文窗口。

| Skill | 路径 | 定位与核心能力 |
|---|---|---|
| **asset-driven-designer** *(旗舰全能)* | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | **全链路资产驱动视觉与代码动效中枢**：SQLite+FTS5 中英双语联邦资产库（250 个本地离线零版权资产：162 个 SVG 图标 / 40 个 Bauhaus·HUD·Ortho·Y2K 矢量图形 / 20 个 LobeHub AI Logo / 底图与插画 + 14 个开源 GitHub 仓库抗限流接入 + 6 大外部 API 自动落盘入库，支持分层文本匹配 / 图标族过滤 / K-Means 主色 / 3×3 九宫格安全区 / CIE Lab ΔE 色差）、96 变量生态色阶 Design Tokens 自动合成器与 6 套品牌预设、24 套零外网依赖 HTML5 母版（20 静态 + 4 动效）+ 16 个原子拼装区块 + 5 大远程 Template Packs、Playwright DOM + 边缘去噪像素级底图对比度 + AP-19 防穿帮阻断质检、TTS 配音 + SRT 节拍对齐 + `-16dB` 音效自动混音。 |
| **design-token-architect** *(轻量专精)* | [`skills/design-token-architect/`](./skills/design-token-architect/) | **品牌基因与 Design Token 架构师**：基于任意十六进制主色（`--hex`）或品牌参考图（`--from-image`）自动反推 Refactoring UI 96 变量中性色/生态三色/语义色阶，执行多背景 WCAG AA 自动微调并生成交互式色板预览与活文档。 |
| **static-visual-studio** *(轻量专精)* | [`skills/static-visual-studio/`](./skills/static-visual-studio/) | **静态视觉与信息图工作台**：覆盖 20 套静态生产母版（海报 / 全屏主视觉 / 奢品画册 / 品牌规范活文档 / Bento 看板 / PPT 演示 / 小红书 3:4 套图 / OG 分享卡 / 公众号封面 / 更新日志 / SVG 数据看板 / 科研双轴信息图 / CAD 泳道与三层系统架构图等），支持 `--auto-fix` 视觉质检自动自愈与 `@2x` PNG / 矢量 PDF / 原生可编辑 `.pptx` 导出。 |
| **code-motion-director** *(轻量专精)* | [`skills/code-motion-director/`](./skills/code-motion-director/) | **代码级确定性动效与有声视频导演**：基于 `window.renderAt(t)` 与单一真相源 `window.TIMELINE_SPEC`，串联文本配音生成（`edge-tts` / macOS `say` / 自定义引擎）、SRT 呼吸停顿自动切镜、位级确定性校验、9 格 Contact Sheet 审片与 `-16dB` 录音室级克制 SFX 自动混音 MP4/GIF 导出。 |
| **anime-2d-seedance** *(独立制片)* | [`skills/anime-2d-seedance/`](./skills/anime-2d-seedance/) | **日式 2D 动画制片技能（Seedance）**：TV 动画平涂三视图模板、GPT Image 去鱼鳞纹洗图 SOP、室外设定图解放构图 / 室内 Blender MCP 锁空间、尾部 5 秒视频续接、3–5 秒角色音色锚定、Seedance 6 段式分镜提示词、局部重抽与 UVR5 / SFX / MIDI+VST+Suno 后期流程。 |

---

## 模块架构

### 1. v2.4 共享核心架构（`packages/design_core/` + 常驻 BrowserPool + 插件注册表）
- **内核收口与零重复基础设施**：色彩数学与多背景 WCAG 自愈（`color.py`）、Brand Token 与生态色阶合成（`tokens.py`）、Playwright 常驻浏览器池（`browser.py`）、共享 JS 审计/自愈/PPTX 提取引擎（`js/*.js`）、边缘去噪像素级质检与 Auto-Fix（`audit/`）、原生 PPTX 导出器（`exporters/`）与声明式模板清单（`registry.py`）全部统一收口至 `packages/design_core/`，原 `skills/*/scripts/*.py` 作为轻量 CLI 兼容层零破坏保留；
- **统一真相源（SSOT）**：全部 24 套母版与 6 套品牌预设由 `templates/manifest.json` 与 `brands/*.json` 声明，通过 `ads build-docs` 一键同步模板、品牌、Manifest 与共享 `audit.js` 至 `docs/`，Web Studio 前端、Playwright CLI、CI 巡检与 MCP Resources（`design://templates`、`design://brands`、`design://blocks`）共享同一份契约；
- **插件化扩展点（`design_core.plugins`）**：支持通过装饰器或 Python `entry_points("ai_design_skills.plugins")` 零入侵注册自定义 `audit_rules` / `fix_strategies` / `exporters` / `tts_providers`。

1. **Track A · 静态视觉设计与规模化模板工厂**
   - **20 套离线核心静态母版 + 源码组件化构建 (`ads build-templates`)**：含瑞士网格、Hero 主视觉、Bento 看板、16:9 演示文稿、小红书 3:4 套图、OG 分享卡、2.35:1 公众号头条封面、更新日志、SVG 数据图表、系统架构图、SaaS 三档定价对比、峰会嘉宾海报、产品路线图时间轴、编辑风金句卡、硬件产品卖点卡、开发者 CLI 发布页，以及 v2.4 新增的 **CAD 泳道架构图 (`cad_swimlane_architecture.html`)**、**科研双轴信息图 (`science_dual_axis_infographic.html`)**、**品牌规范活文档 (`brand_spec_living_doc.html`)** 与 **奢品画册海报 (`poster_luxury_monograph.html`)**；
   - **16 个双画幅原子区块拼装引擎 (`ads assemble`)**：覆盖 `Cover ×3`、`Content ×4`、`Data ×4`、`Story ×5`，传入一份结构化 JSON 即可拼装 16:9 多页 PPT 或 3:4 小红书套图，并原生兼容 `--all-slides --strict` 与可编辑 `.pptx` 导出；
   - **全网联邦素材底座（250 本地资产 + 1,078+ 可扩展）**：内置 250 个零版权本地/缓存资产（含 162 个 SVG 图标、40 个 Bauhaus/HUD/Ortho/Y2K 先锋矢量图形、20 个 LobeHub AI 品牌 Logo、Fluent Emoji 插画与高清底图），挂载 14 个开源 GitHub 仓库（支持 `--repo` 定向同步与限流自动降级 jsDelivr 树索引）及 6 大外部 API（`--fetch-remote` 一键触发）；
   - **百套级远程 Template Packs (`ads template search/pull/packs`)**：定义 `pack-saas` / `pack-ecommerce` / `pack-academic` / `pack-social-cn` / `pack-motion` 五大分包协议（20 套远程索引），拉取时校验 SHA256 与 96 变量零 CDN 契约，并配套 `.github/workflows/template-pr-check.yml` 社区 PR 自动 3 品牌质检评论；
   - **边缘去噪像素级阻断质检 + `--auto-fix` 自动自愈闭环** 与 **HTML → 原生可编辑 `.pptx` 导出**。
2. **Track B · 代码级确定性动效与有声视频工厂（MP4 / GIF）**
   - 内置 **4 套确定性动效母版**：`16:9` 品牌宣传片（`motion_showreel_master.html`）、**`9:16` 竖屏短视频**（`motion_vertical_shorts.html`，抖音/视频号/小红书防遮挡安全区 + 大字字幕）、**`16:9` 终端打字机产品演示片**（`motion_cli_product_demo.html`，开源/SaaS 命令行打字机 + 实时日志）以及 v2.4 新增的 **`16:9` Canvas 镜头运镜母版**（`motion_canvas_camera_master.html`），统一基于纯函数 `window.renderAt(t)` 与 `window.TIMELINE_SPEC`；
   - 支持 **纯文案一键生成口播 MP3 + 精确 SRT + TIMELINE_SPEC**（`ads voice` & Web Studio 一键合成带声预览）、`--srt` 呼吸停顿自动切镜（含 60ms 视觉提前量）、位级确定性双渲校验、9 格 Contact Sheet 审片，以及 **无版权程序化氛围 BGM（`--bgm ambient|pulse` + `sidechaincompress` 人声自动闪避）** 与 `--mix-sfx` `-16dB` 录音室级克制音效自动混音导出 MP4 / GIF。

### 2. `anime-2d-seedance` 独立 2D 动画制片流
- 与静态/代码动效解耦，聚焦日式 TV 二维动画作画规范（1 拍 2 / 1 拍 3 律表、芳文社 / MAPPA / 复古 OVA 风格锚点、6 段式 Seedance 分镜提示词、白膜运镜流与声音/摄影后期）；如同时安装了 `asset-driven-designer`，可直接复用其本地资产库索引沉淀三视图与场景设定图。

---

## 快速安装与初始化

### 1. 安装标准 Python 包（解锁统一 `ads` CLI 与 FastMCP Server）

```bash
git clone https://github.com/wppyqppt/ai-design-skills.git
cd ai-design-skills

# 安装 Python 包、FastMCP 依赖并注册 `ads` / `ads-mcp` 全局命令
pip install -e .
# 如需启用云端神经语音合成，可加装可选依赖：
# pip install -e ".[tts]"

# 安装 Playwright Chromium 渲染引擎
python3 -m playwright install chromium

# 初始化本地 SQLite + FTS5 资产库索引
ads ingest
```
*(如需导出 MP4 / GIF、混入 SFX 音轨或入库 `.mp4` 视频素材，请确保本机已安装 `ffmpeg`。)*

### 2. 安装 Skills 到任意 Agent 目录

```bash
# 方式 A：标准 skills CLI 一键安装（自动适配 Claude Code / Cursor / Codex / Antigravity 等）
npx skills add wppyqppt/ai-design-skills

# 方式 B：按需复制全部或单个轻量 Skill 到对应 Agent 目录
SKILLS_ROOT="$HOME/.agents/skills"              # 通用标准
# SKILLS_ROOT="$HOME/.claude/skills"            # Claude Code
# SKILLS_ROOT="$HOME/.cursor/skills"            # Cursor
# SKILLS_ROOT="$HOME/.gemini/antigravity/skills" # Antigravity

mkdir -p "$SKILLS_ROOT"
cp -R skills/asset-driven-designer "$SKILLS_ROOT/"
cp -R skills/design-token-architect "$SKILLS_ROOT/"
cp -R skills/static-visual-studio "$SKILLS_ROOT/"
cp -R skills/code-motion-director "$SKILLS_ROOT/"
cp -R skills/anime-2d-seedance "$SKILLS_ROOT/"
```

---

## FastMCP Server 接入指南（Claude Code / Cursor / Antigravity）

安装 `pip install -e .` 后，仓库提供基于官方 Python `mcp` SDK（兼容 `mcp 2.x MCPServer` 与 `mcp 1.x FastMCP`）的标准 stdio MCP Server，向 Agent 直接暴露 **6 个带完整 JSON Schema 的结构化设计工具**：

| MCP Tool | 能力说明 |
|---|---|
| `query_design_assets` | 多维资产检索（FTS5 关键词 + CIE Lab ΔE 色差 + 3×3 九宫格安全区 + Iconify 自动缓存） |
| `generate_brand_tokens` | 基于 `--hex` 或 `--from-image` 自动合成 96 变量 WCAG AA 达标品牌 Token 与色板预览 |
| `render_and_audit_static` | Playwright DOM + 像素级底图对比度 + AP-19 防穿帮质检、可选 `auto_fix=True` 多轮自愈及 `@2x` PNG / 矢量 PDF 导出 |
| `export_editable_pptx` | 将 HTML/CSS 视觉稿或多页演示文稿按计算几何逐层导出为原生可编辑 PowerPoint (`.pptx`) |
| `render_motion_preview` | 确定性 `renderAt(t)` 动效校验、9 格 Contact Sheet 审片及带 `-16dB` SFX 混音的 MP4/GIF 导出 |
| `sync_srt_timeline` | 将纯文本 SRT 或 `.srt/.vtt/.json` 文件对齐为 `TIMELINE_SPEC` 分镜与克制 SFX 节拍表 |

### 即贴即用 MCP 配置（JSON）

将以下配置添加到你的 Agent MCP 配置文件中（例如 Claude Code `.mcp.json`、Cursor `~/.cursor/mcp.json` 或 Antigravity `mcp_config.json`）：

```json
{
  "mcpServers": {
    "ai-design-skills": {
      "command": "ads-mcp",
      "args": []
    }
  }
}
```

> 若未全局激活 Python 虚拟环境，可直接指定解释器与根目录入口脚本：
> ```json
> {
>   "mcpServers": {
>     "ai-design-skills": {
>       "command": "python3",
>       "args": ["/path/to/ai-design-skills/mcp_server.py"]
>     }
>   }
> }
> ```

### Antigravity MCP App 插件安装（侧边栏 / 左侧栏交互式 Design Studio）

```bash
mkdir -p ~/.gemini/config/plugins/ai-design-skills
cp -R plugin/ai-design-skills/* ~/.gemini/config/plugins/ai-design-skills/
```
在 Antigravity 中刷新 MCP Servers 后，即可在侧边栏 `+` 菜单或左侧栏直接打开 **Design Studio**（`ui://ai-design-skills/studio.html`），支持切换 24 套母版与 6 套品牌预设、实时改字、6% 安全线、WCAG 品牌合成、Playwright Auto-Fix 自愈及 PNG / PDF / 可编辑 PPTX 导出。

---

## 统一 `ads` CLI 速查

```bash
# 查看所有子命令
ads --help

# 0. 一键项目发布会物料工厂（OG 封面 + 架构图 + 5 页可编辑 PPTX/PDF + 4 张 3:4 社媒套图 + 审片看板）
ads launch-kit . --hex "#0D9488" --mode dark --out-dir ./exports/my_launch_kit
# 也可直接输入任意 GitHub 仓库链接，或加 --with-video 追加配音+SFX宣传短片：
# ads launch-kit https://github.com/owner/repo --brand editorial_minimal --with-video

# 0b. 微信公众号推文全套（免失效纯行内 HTML + 750px 手机一图流长图 + 2.35:1 头条封面）
ads wechat ./article.md --theme editorial_serif --account "我的专栏" --out-dir ./exports/wechat_post

# 1. 多维资产检索（FTS5 + CIE Lab 色差 + 安全区 + Iconify 自动缓存）
ads query --query "tech hero" --type bg --ratio 16:9 \
  --prefer-zone left-column --target-hex "#0F172A" --brightness dark

# 2. 基于主色或参考图一键合成 96 变量 WCAG AA 品牌 Token
ads brand --hex "#0D9488" --mode dark --name emerald_saas

# 3. 静态模板 DOM + 像素级质检 + --auto-fix 自动自愈 + @2x PNG / PDF / PPTX 导出
ads audit skills/asset-driven-designer/templates/poster_hero_composite.html \
  --size 1920x1080 --scale 2 --auto-fix --export png,pdf --strict --out-dir ./exports

# 3b. 一键将多页演示文稿或架构图导出为原生可编辑 .pptx
ads pptx skills/asset-driven-designer/templates/slide_deck_master.html \
  --brand editorial_minimal --out ./exports/deck.pptx

# 4. 运行时一键换肤 + 16:9 / 9:16 / 3:4 多尺寸延展套图（或 --all-slides 逐页质检 PPT）
ads audit skills/asset-driven-designer/templates/poster_swiss_grid.html \
  --brand editorial_minimal --multi-size 16:9,9:16,3:4 --scale 2 --export png --strict --out-dir ./exports

# 5. 纯文案生成配音 MP3 + 精确 SRT + TIMELINE_SPEC
ads voice --text "零妥协资产驱动设计。像素级质检全面护航。一分钟交付生产级视频。" --out-dir ./voice_pkg

# 6. 口播 SRT 节拍自动对齐 + -16dB 录音室 SFX 自动混音 + MP4 导出
ads motion skills/asset-driven-designer/templates/motion_showreel_master.html \
  --srt ./voice_pkg/voiceover.srt --audio ./voice_pkg/voiceover.mp3 --mix-sfx \
  --size 1920x1080 --fps 30 --export mp4 --strict --out-dir ./motion_exports

# 7. 双语检索模板 / 远程分包按需拉取 / 原子区块拼装 / 同步 SSOT / 启动 Web Studio
ads templates --query "SaaS 定价" --ratio 16:9 --top-k 3
ads template search "SaaS"
ads template packs
ads assemble skills/asset-driven-designer/templates_src/examples/tech_launch_deck_6slides.json --out ./launch_deck.html
ads build-templates
ads build-docs
ads studio

# 8. 运行分层自动化回归测试（8/8 纯 Python 单测 + 远程素材/分包测试 + 9/9 流水线自检 + 15/15 CLI/MCP/App/插件集成测试）
python3 tests/unit/test_core_unit.py
python3 tests/test_remote_assets.py
python3 tests/test_templates_and_packs.py
ads test
python3 tests/test_mcp_and_cli.py
```

---

## 目录结构

```text
ai-design-skills/
├── README.md
├── LICENSE
├── pyproject.toml                   # 标准 Python 打包配置（暴露 `ads` 与 `ads-mcp` 命令）
├── mcp_server.py                    # FastMCP stdio Server 根目录直接启动入口
├── .github/workflows/ci.yml         # GitHub Actions 自动化全链路回归 + MCP 单元测试
├── packages/
│   └── design_core/                 # v2.4 共享核心包（color / tokens / browser pool / registry / plugins / audit / exporters / wechat / launch_kit / js / cli / mcp）
├── web_studio/
│   └── server.py                    # 本地全功能 Visual Web Studio 后端（进程内直调 design_core + BrowserPool）
├── docs/                            # GitHub Pages 在线游乐场（`ads build-docs` 自动同步模板/品牌/manifest/共享 audit.js）
├── tests/
│   ├── unit/test_core_unit.py       # <1s 纯 Python 算法/Registry/插件单元测试
│   └── test_mcp_and_cli.py          # CLI / MCP Tools & Resources / Auto-Fix / PPTX / 插件集成测试
└── skills/
    ├── asset-driven-designer/       # 旗舰全能 Skill（250 本地资产 / 6 品牌 / 24 母版 / 核心脚本）
    ├── design-token-architect/      # 轻量专精 Skill：品牌色阶与 WCAG Token 架构师
    ├── static-visual-studio/        # 轻量专精 Skill：静态视觉母版与像素级质检
    ├── code-motion-director/        # 轻量专精 Skill：确定性代码动效 + TTS + SFX 混音
    └── anime-2d-seedance/           # 独立制片 Skill：Seedance 日式 2D 动画制片流
```

---

## License

[MIT](./LICENSE)
