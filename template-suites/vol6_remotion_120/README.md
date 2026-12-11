# Remotion Vol.6 全场景视频与动效工程库（R01–R120）

本工程完整实现《卷六｜Remotion 专项全场景视频与动效开发提示词大全》全部 **120 个模块（R01–R120）**，基于 **Remotion v4 + React 18 + TypeScript + Zod** 构建。

## 核心工程铁律

- **100% 确定性渲染**：全库零 `Math.random()`、零 `Date.now()`、零 CSS `transition` 与 `@keyframes`，所有状态均由 `useCurrentFrame()`、`spring()`、`interpolate()` 与 `random(seed)` 计算。
- **Zod 实时可视化调参**：所有场景 Composition 均导出 Zod Schema 并注册到 `src/Root.tsx`，在 Remotion Studio 右侧面板可直接修改文案、品牌皮肤与参数。
- **Brand Token 与本地素材联动**：内置 3 套 `brands/*.json`（暗色科技、浅色咨询、东方宣纸），支持通过软链接直接挂载本地 `~/DesignAssets/`。

## 目录结构

- `brands/` — 品牌视觉 Token（`apple-dark.json`、`consulting-light.json`、`eastern-ink.json`）
- `data/` — 批量渲染样例、自动配音 Deck 剧本、Whisper 词级字幕、双语 SRT 与多语种 Locale
- `scripts/` — CLI 自动化脚本：`R09 batch-render.ts`、`R15 still-and-qa.ts`、`R120 render-matrix.ts`
- `src/core/` — **R01–R14** 工程基础设施、物理弹簧、虚拟摄像机、音画节拍、安全区、转场库、粒子与 3D/Lottie 桥接
- `src/slides/` — **R16–R35** 20 套动态 PPT / Keynote 演讲汇报场景与自运行 Deck 编排器
- `src/promo/` — **R36–R55** 20 套商业产品发布、SaaS/App 宣传片、Bento 与电商快剪模板
- `src/data-story/` — **R56–R80** 25 套动能排版、年度总结与数据叙事图表动效
- `src/social/` — **R81–R100** 20 套社媒竖屏、播客切片、频道包装与先锋视觉风格模板
- `src/components/fx/` — **R101–R119** 19 个高阶着色器、3D、频谱、手绘、玻璃拟态与字幕可复用组件
- `manifest.json` — 全量 120 模块机器可读索引

## 快速启动

```bash
# 1. 安装依赖
npm install

# 2. (可选) 将本地 ~/DesignAssets 软链接到 public/DesignAssets
mkdir -p public && ln -s ~/DesignAssets public/DesignAssets

# 3. 启动 Remotion Studio 实时预览与调参
npm run studio

# 4. 运行批量渲染 / 封面与质检 / 多语种多画幅矩阵
npm run render:batch
npm run render:qa
npm run render:matrix
```
