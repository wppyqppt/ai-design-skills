# 卷二｜Remotion 确定性动效与视频编排（60 套可运行模板）

本文件夹包含 **M01–M60 全部 60 套已实现的确定性动效模板**，支持 **纯离线 HTML `window.renderAt(t)` 浏览器直接播放/逐帧渲染** 与 **Remotion React + TypeScript 桥接** 双轨运行。

## 快速开始

1. **可视化总览预览**：直接双击打开根目录的 `index.html`，可按五大分类筛选、搜索并实时交互预览全部 60 条动效。
2. **单条独立播放**：打开任意子目录下的 `Mxx_*.html`，支持 `Space` 播放/暂停、`←/→` 逐帧步进、`R` 重播、`H` 隐藏底栏；支持 URL 参数 `?headless=1`（隐藏 HUD 供无头录屏）与 `?t=1.5`（直达指定时间帧）。
3. **Remotion 工程接入**：将 `_remotion/Root.tsx`、`HtmlMotionBridge.tsx` 与 `remotion_registry.ts` 引入你的 Remotion 项目，即可直接注册全部 60 个 `<Composition>`。
4. **离线逐帧导出 MP4**：运行 `python3 _remotion/render_frames.py 01_kinetic_typography/M01_kinetic_word_slam.html out.mp4`。

## 目录结构

- `index.html`：60 套动效交互式可视化总览画廊
- `manifest.json`：60 套模板的元数据与路径 JSON 清单
- `_shared/motion_core.js` & `base.css`：确定性引擎（`seededRandom`、`spring`、`interpolate`、`Easings`、播放器）
- `_remotion/`：Remotion `Root.tsx`、`HtmlMotionBridge.tsx`、`remotion_registry.ts` 与 `render_frames.py`
- `01_kinetic_typography/`：`M01`–`M12` 动能排版与文字特效视频（12 套）
- `02_product_saas_ui/`：`M13`–`M24` 产品发布与 SaaS / UI 演示短片（12 套）
- `03_data_stories_infographics/`：`M25`–`M36` 数据故事、榜单与信息图动效（12 套）
- `04_transitions_audio_social/`：`M37`–`M48` 转场系统、音画联动与社媒竖屏短片（12 套）
- `05_retro_avantgarde_art/`：`M49`–`M60` 复古 / 先锋 / 艺术风格专项动效（12 套）

## 确定性校验

- 全部 60 套模板与核心引擎均已通过 `node --check` 语法校验。
- 严禁 `Math.random()` 与 `Date.now()`，全部随机粒子/抖动均由 `seededRandom(seed)` 驱动。
- 每条模板均声明 `window.TIMELINE_SPEC` 并暴露 `window.renderAt(t)`。
