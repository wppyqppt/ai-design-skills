<div align="center">

# AI Design Skills `v2.5`

**把 AI 视觉设计，做成可验证的精密工程。**

**中文** · [English](./README_EN.md) · [🌐 官网与在线 Studio](https://wppyqppt.github.io/ai-design-skills/) · [🎨 直接进入画布](https://wppyqppt.github.io/ai-design-skills/studio.html) · [📚 7 卷 520 模块展厅](./template-suites/)

[![Asset-Driven Designer CI](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/wppyqppt/ai-design-skills/actions/workflows/ci.yml)
[![Version: 2.5.0](https://img.shields.io/badge/Version-2.5.0-E64815.svg)](https://github.com/wppyqppt/ai-design-skills/releases)
[![Templates: 28 Masters + 520 Suites](https://img.shields.io/badge/Templates-28_Masters_+_520_Suites-111111.svg)](./template-suites/)
[![License: MIT](https://img.shields.io/badge/License-MIT-15803D.svg)](./LICENSE)

</div>

> 面向 **Antigravity / Claude Code / Cursor / Codex** 的开源确定性视觉设计与动效引擎：内置 **28 套零 CDN 离线母版（24 静态 + 4 动效）**、**7 卷 520 个高定源码模块（`template-suites/`）**、**330 个本地零版权资产**、**7 套品牌预设**、**一键发布会物料工厂（`ads launch-kit`）**、**微信公众号免失效排版引擎（`ads wechat`）**、**像素级 Auto-Fix 审计**与 **FastMCP / Antigravity 侧边栏交互画布**。

![Brand Token Switch Comparison](./docs/showcase/brand_switch_comparison.png)

---

## 为什么需要 AI Design Skills？

| 传统 AI 做设计时的典型失控 | AI Design Skills 的工程闭环 |
|---|---|
| 每次生成都在「抽卡」，字号、配色、留白漂移，换色就穿帮 | **96 变量生态色阶 + WCAG AA 自动自愈**：输入任意 `--hex` 或参考图，自动反推完整中性/语义色阶并强制通过多背景对比度校验（内置 7 套高定预设） |
| 盲写空占位图、盗链失效外网图标、中文字体和图片重叠裁切 | **330 本地零版权资产 + 联邦检索 + 像素级审计**：内置 162+ SVG 图标、40 Bauhaus/HUD/Ortho/Y2K 与 30 Dieter Rams 工程矢量，挂载 14 开源仓库与 6 大 API；Playwright 730ms 热质检 + `--auto-fix` 阻断自愈 |
| 只能输出一次性截图，无法交付可编辑 PPT、公众号富文本或有声视频 | **全链路生产导出**：一套母版直接输出 `@2x PNG`、矢量 `PDF`、原生可编辑 `.pptx`、纯行内样式公众号 HTML，以及确定性 `window.renderAt(t)` 配音 + SRT 切镜 + `-16dB` 混音 MP4/GIF |

---

## 30 秒极速接入

### 1. 一键安装 Skills（Claude Code / Cursor / Antigravity / Codex）

```bash
npx skills add wppyqppt/ai-design-skills
```

### 2. 安装统一 CLI (`ads`) 与 FastMCP Server

```bash
git clone https://github.com/wppyqppt/ai-design-skills.git
cd ai-design-skills
pip install -e .
python3 -m playwright install chromium && ads ingest

# 启动本地全功能 Visual Web Studio (http://127.0.0.1:8765)
ads studio
```

### 3. 即贴即用 MCP 配置（暴露 12 个公开工具 + 4 个 App 内部工具）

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

> **Antigravity SEP-1865 侧边栏交互画布插件**：执行 `mkdir -p ~/.gemini/config/plugins/ai-design-skills && cp -R plugin/ai-design-skills/* ~/.gemini/config/plugins/ai-design-skills/` 后刷新 MCP，即可直接打开 **Design Studio** 侧边栏交互画布。

---

## 核心生产引擎与真实渲染证据

| Bento Grid 产品看板 (`@2x` 超采样) | 全屏主视觉 + 自适应安全区遮罩 | 有声宣传片 · SRT 切镜 + `-16dB` 混音 |
|---|---|---|
| ![Bento Showcase](./docs/showcase/bento_showcase.png) | ![Hero Composite](./docs/showcase/hero_composite.png) | ![v2.0 Promo Reel](./docs/showcase/promo_v2_release.gif) |

- 🚀 **开发者自动化发布引擎（`ads launch-kit` + 可复用 GitHub Action `action.yml` + `Dockerfile`）**：指向任意本地仓库、GitHub URL、**任意产品官网 URL** 或粘贴 README，支持 `--lang auto|en|zh` 双语全自动生成 **Product Hunt `1270×760` 三连展示图 + 1200×630 OG 封面 + 1920×1080 9 节点架构图 + 9:16 Release Changelog 更新长图 + 5 页原生可编辑 `.pptx` / 矢量 `.pdf` + 4 张 3:4 社媒套图 + 多平台 `LAUNCH_POST.md` + 一键 `.zip` 发行包**（支持 `--with-video` 追加有声终端打字机 MP4）；在任意仓库工作流中加入 `uses: wppyqppt/ai-design-skills@main` 即可每次发 Release 自动出包并挂载至 Release 附件。
- 📝 **微信公众号免失效排版引擎（`ads wechat`）**：贴入 Markdown 实时切换 4 套杂志/科技/极简/活力皮肤，全部样式烘焙为**纯行内 `style="..."`** 直接复制到公众号后台零丢失，同步导出 `750px` 手机一图流长图与 `2.35:1` 头条封面。
- 🎨 **28 套离线零 CDN 母版 + 7 套内置品牌预设**：覆盖海报、奢品画册（`poster_luxury_monograph`）、品牌规范活文档（`brand_spec_living_doc`）、CAD 泳道架构图（`cad_swimlane_architecture`）、科研双轴信息图（`science_dual_axis_infographic`）、Bento、PPT、3:4 小红书套图、OG/公众号封面，以及 4 套确定性动效母版（含 `motion_canvas_camera_master`）；内置 `default_tech` / `editorial_minimal` / `vibrant_campaign` / `celadon_day` / `celadon_night` / `riotgrid_brutal` / `wonder_forest`。
- 🎬 **确定性代码动效与配音混音（`ads voice` / `ads motion`）**：纯函数 `window.renderAt(t)` + 双渲帧确定性校验 + SRT 呼吸停顿自动切镜 + 无版权氛围 BGM 闪避（`sidechaincompress`）与 `-16dB` SFX 混音。

---

## 7 卷 520 模块高定源码展厅（[`template-suites/`](./template-suites/)）

| 卷号 | 主题方向 | 类型 | 模块数 | 入口 |
|---|---|---|---:|---|
| **VOL.01** | 3D / WebGL 着色器与创意编程特效 | `HTML / WebGL` | **60** | [`vol1_3d_webgl_fx/`](./template-suites/vol1_3d_webgl_fx/) |
| **VOL.02** | 确定性代码动效与视频编排 | `HTML Motion` | **60** | [`vol2_motion_html/`](./template-suites/vol2_motion_html/) |
| **VOL.03** | Awwwards 级交互网页与微交互组件 | `Awwwards Web` | **60** | [`vol3_awwwards_web/`](./template-suites/vol3_awwwards_web/) |
| **VOL.04** | 高级数据可视化、B 端工具与 App 原型 | `DataViz / App` | **60** | [`vol4_dataviz_app/`](./template-suites/vol4_dataviz_app/) |
| **VOL.05** | 全风格海报、PPT 12 页母版与出版文档 | `Print / PPT` | **60** | [`vol5_posters_ppt_print/`](./template-suites/vol5_posters_ppt_print/) |
| **VOL.06** | Remotion 专项全场景工程 | `Remotion TS` | **120** | [`vol6_remotion_120/`](./template-suites/vol6_remotion_120/) |
| **VOL.07** | Remotion 行业剧本 / 镜头语言 / AI 管线 | `Remotion Cinema` | **100** | [`vol7_remotion_cinema_ai/`](./template-suites/vol7_remotion_cinema_ai/) |

---

## 模块化 5-Skill 低上下文矩阵

所有子技能共享 [`packages/design_core/`](./packages/design_core/) 核心引擎；既可整套安装旗舰版 `asset-driven-designer`，也可按任务仅安装单个专精 Skill 节省上下文：

| Skill | 路径 | 定位与核心能力 |
|---|---|---|
| **asset-driven-designer** *(旗舰全能)* | [`skills/asset-driven-designer/`](./skills/asset-driven-designer/) | 全链路视觉与动效中枢：330 本地零版权资产 + 14 仓库 + 6 API 联邦检索、96 变量 WCAG 合成与 7 品牌、28 套零 CDN 母版 + 16 原子区块 + 5 远程分包、DOM + 像素级 Auto-Fix 审计、可编辑 `.pptx` 与有声 MP4/GIF。 |
| **design-token-architect** *(轻量专精)* | [`skills/design-token-architect/`](./skills/design-token-architect/) | 基于 `--hex` 或 `--from-image` 自动合成 96 变量生态色阶、多背景 WCAG AA 校验与品牌规范活文档。 |
| **static-visual-studio** *(轻量专精)* | [`skills/static-visual-studio/`](./skills/static-visual-studio/) | 20 套静态生产母版（海报/奢品画册/Bento/PPT/小红书/OG/公众号封面/科研双轴/CAD 泳道架构图）与 `--auto-fix` 导出。 |
| **code-motion-director** *(轻量专精)* | [`skills/code-motion-director/`](./skills/code-motion-director/) | 基于 `window.renderAt(t)` 的确定性代码动效、TTS 配音生成、SRT 节拍切镜、帧确定性校验与 `-16dB` 混音。 |
| **anime-2d-seedance** *(独立制片)* | [`skills/anime-2d-seedance/`](./skills/anime-2d-seedance/) | 日式 2D TV 动画制片工作流与 Seedance 6 段式分镜提示词体系。 |

---

<details>
<summary><strong>📖 展开查看：完整 <code>ads</code> CLI 命令速查与测试验证</strong></summary>

```bash
# 1. 一键项目发布会物料工厂（支持本地目录或任意 GitHub URL）
ads launch-kit . --hex "#E64815" --mode dark --out-dir ./exports/my_launch_kit
# ads launch-kit https://github.com/owner/repo --brand celadon_night --with-video

# 2. 微信公众号推文全套（纯行内 HTML + 750px 长图 PNG + 2.35:1 封面）
ads wechat ./article.md --theme editorial_serif --account "我的专栏" --out-dir ./exports/wechat_post

# 3. 多维资产检索（FTS5 分层匹配 + CIE Lab ΔE + 3×3 安全区 + 图标族过滤）
ads query --query "tech hero" --type bg --ratio 16:9 --prefer-zone left-column --target-hex "#0F172A"

# 4. 基于主色或参考图合成 96 变量 WCAG AA 品牌 Token
ads brand --hex "#1E7F6D" --mode light --name celadon_custom

# 5. 静态模板 DOM + 像素级审计 + --auto-fix 自愈 + @2x PNG / PDF / 原生 PPTX 导出
ads audit skills/asset-driven-designer/templates/poster_hero_composite.html --size 1920x1080 --scale 2 --auto-fix --export png,pdf --strict --out-dir ./exports
ads pptx skills/asset-driven-designer/templates/slide_deck_master.html --brand celadon_day --out ./exports/deck.pptx

# 6. 纯文案生成配音 MP3 + 精确 SRT + 确定性有声 MP4 导出
ads voice --text "零妥协资产驱动设计。像素级质检全面护航。" --out-dir ./voice_pkg
ads motion skills/asset-driven-designer/templates/motion_showreel_master.html --srt ./voice_pkg/voiceover.srt --audio ./voice_pkg/voiceover.mp3 --mix-sfx --size 1920x1080 --fps 30 --export mp4 --strict --out-dir ./motion_exports

# 7. 模板检索 / 远程分包 / 16 区块拼装 / 同步 docs / 启动 Web Studio
ads templates --query "SaaS 定价" --ratio 16:9 --top-k 3
ads template packs
ads assemble skills/asset-driven-designer/templates_src/examples/tech_launch_deck_6slides.json --out ./launch_deck.html
ads build-docs
ads studio

# 8. 运行自动化回归测试
python3 tests/unit/test_core_unit.py
python3 tests/test_remote_assets.py
python3 tests/test_mcp_and_cli.py
```

</details>

<details>
<summary><strong>🔌 展开查看：12 个公开 MCP 工具清单与仓库目录结构</strong></summary>

| MCP Tool | 能力说明 |
|---|---|
| `query_design_assets` | 多维资产检索（分层 FTS5 + 图标族过滤 + CIE Lab ΔE + 3×3 安全区 + 外部 API 缓存） |
| `query_design_templates` | 中英双语语义检索 28 套本地母版与远程模板分包 |
| `list_atomic_blocks` / `assemble_design_deck` | 查询并拼装 16 个双画幅原子区块（16:9 PPT / 3:4 社媒套图） |
| `generate_brand_tokens` | 基于主色或参考图合成 96 变量 WCAG AA 品牌令牌与色板预览 |
| `render_and_audit_static` | Playwright DOM + 边缘去噪像素审计、`auto_fix` 自愈及 PNG/PDF 导出 |
| `export_editable_pptx` | HTML/CSS 视觉稿逐层转换为原生可编辑 `.pptx` |
| `render_motion_preview` / `sync_srt_timeline` | 确定性 `renderAt(t)` 校验、SRT 节拍对齐与带 SFX 混音 MP4/GIF 导出 |
| `generate_launch_kit` | 一键项目发布会全套物料生成 |
| `render_wechat_article` | 微信公众号纯行内 HTML、750px 长图与 2.35:1 封面生成 |
| `open_design_studio` | 在 Antigravity 侧边栏直接打开交互式 Design Studio 画布 |

```text
ai-design-skills/
├── docs/                            # GitHub Pages 官网首页 (index.html) + Visual Web Studio (studio.html)
├── template-suites/                 # 7 卷 520 模块高定源码展厅（WebGL / Motion / Awwwards / DataViz / Print / Remotion）
├── packages/design_core/            # 统一核心引擎（color / tokens / browser pool / audit / exporters / wechat / launch_kit / cli / mcp）
├── web_studio/                      # 本地常驻 BrowserPool Studio 后端
├── plugin/ai-design-skills/         # Antigravity SEP-1865 MCP App 插件包
├── skills/                          # 5 个模块化可独立安装的 Agent Skills（含 330 本地资产、7 品牌、28 母版）
└── tests/                           # 单元测试、远程素材/分包测试与 CLI/MCP 集成测试
```

</details>

---

## License

[MIT](./LICENSE)
