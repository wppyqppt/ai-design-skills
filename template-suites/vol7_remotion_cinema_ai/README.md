# Remotion 卷七全案工程包（R121–R220）

完整覆盖《卷七｜Remotion 行业全案剧本、电影级镜头语言与 AI 自动化工作流（100 条）》全部 **100 项**工业级组件、整片模板、AI 自动化管线与交付脚本，开箱即用。

## 目录结构

- `src/shared/`：全局设计 Token、确定性运动数学工具、类型定义与基础 UI 原语
- `src/01-industry-films/`：**25 套**垂直行业 30–60s `<TransitionSeries>` 整片商业模板（`R121`–`R145`）及 `sample-props/*.props.json`
- `src/02-cinema-camera/`：**20 套**电影级镜头语言与运镜高阶组件 HOC（`R146`–`R165`）
- `src/03-ai-workflows/`：**20 套** Remotion × AI 多模态自动化生产工作流脚本与中间件（`R166`–`R185`）
- `src/04-narrative-components/`：**20 套**高复用叙事模拟与交互微动效组件（`R186`–`R205`）
- `src/05-grading-audio-delivery/`：**15 套**调色、闪避混音、字体守卫、导出预设与一键交付打包器（`R206`–`R220`）
- `manifest.json`：100 条目结构化索引清单（便于自动化脚本与 Agent Skill 检索）

## 快速开始

```bash
npm install
npm run studio          # 打开 Remotion Studio 预览全部 25 套行业整片
npm run typecheck       # TypeScript 严格类型检查
npm run render:example  # 渲染 R121 AI 大模型发版旗舰大片示例
```

使用自定义 `props.json` 渲染任意行业整片：

```bash
npx remotion render src/index.ts R125-EVLaunchFilm out/R125.mp4 \
  --props=src/01-industry-films/sample-props/R125-EVLaunchFilm.props.json
```

## 100 条完整清单映射（R121–R220）

| 编号 | 分类 | 标题 | 文件路径 |
| --- | --- | --- | --- |
| R121 | `01-industry-films` | AI 大模型发版 45s 旗舰大片（`<AIModelLaunchFilm>`） | `src/01-industry-films/R121-AIModelLaunchFilm.tsx` |
| R122 | `01-industry-films` | B2B SaaS 获客转化 30s 信息流广告（`<SaaSPerfAd>`） | `src/01-industry-films/R122-SaaSPerfAd.tsx` |
| R123 | `01-industry-films` | 开发者工具 / SDK 开源发布 30s 短片（`<DevToolRelease>`） | `src/01-industry-films/R123-DevToolRelease.tsx` |
| R124 | `01-industry-films` | 医疗健康 / 生物医药 45s 科研科普片（`<BiotechExplainer>`） | `src/01-industry-films/R124-BiotechExplainer.tsx` |
| R125 | `01-industry-films` | 新能源汽车 / 智能驾驶 45s 发布大片（`<EVLaunchFilm>`） | `src/01-industry-films/R125-EVLaunchFilm.tsx` |
| R126 | `01-industry-films` | 智能硬件 / 消费电子 30s 工业美学短片（`<HardwareShowcase>`） | `src/01-industry-films/R126-HardwareShowcase.tsx` |
| R127 | `01-industry-films` | 精品咖啡 / 茶饮 20s 生活方式情绪片（`<CafeMoodReel>`） | `src/01-industry-films/R127-CafeMoodReel.tsx` |
| R128 | `01-industry-films` | 美妆护肤「成分党」25s 竖屏种草片（`<SkincareIngredientReel>`） | `src/01-industry-films/R128-SkincareIngredientReel.tsx` |
| R129 | `01-industry-films` | 高奢腕表 / 珠宝 30s 暗场微电影（`<LuxuryHorologyFilm>`） | `src/01-industry-films/R129-LuxuryHorologyFilm.tsx` |
| R130 | `01-industry-films` | 金融投研 / 私人银行 45s 季度展望视频（`<FinanceOutlookVideo>`） | `src/01-industry-films/R130-FinanceOutlookVideo.tsx` |
| R131 | `01-industry-films` | 在线教育 / 训练营 30s 招生宣传片（`<CoursePromoReel>`） | `src/01-industry-films/R131-CoursePromoReel.tsx` |
| R132 | `01-industry-films` | 建筑设计 / 高端地产 45s 空间画册片（`<ArchMonographFilm>`） | `src/01-industry-films/R132-ArchMonographFilm.tsx` |
| R133 | `01-industry-films` | 文旅酒店 / 民宿 30s 治愈系宣传片（`<TravelResortReel>`） | `src/01-industry-films/R133-TravelResortReel.tsx` |
| R134 | `01-industry-films` | 潮流运动 / 跑鞋科技 20s 高能短片（`<SportKineticAd>`） | `src/01-industry-films/R134-SportKineticAd.tsx` |
| R135 | `01-industry-films` | 电竞赛事 / 游戏新赛季 30s 预告片（`<EsportsSeasonTeaser>`） | `src/01-industry-films/R135-EsportsSeasonTeaser.tsx` |
| R136 | `01-industry-films` | 音乐节 / Livehouse 25s 阵容官宣片（`<FestivalLineupReel>`） | `src/01-industry-films/R136-FestivalLineupReel.tsx` |
| R137 | `01-industry-films` | 独立播客季度预告与精华合集片（`<PodcastTrailer>`） | `src/01-industry-films/R137-PodcastTrailer.tsx` |
| R138 | `01-industry-films` | 连锁餐饮新品上市 15s 竖屏爆款广告（`<FoodLaunchShorts>`） | `src/01-industry-films/R138-FoodLaunchShorts.tsx` |
| R139 | `01-industry-films` | B2B 供应链 / 物流数字化 45s 解说动画（`<LogisticsExplainer>`） | `src/01-industry-films/R139-LogisticsExplainer.tsx` |
| R140 | `01-industry-films` | 企业环保 ESG 年度影响力报告 60s 短片（`<ESGImpactFilm>`） | `src/01-industry-films/R140-ESGImpactFilm.tsx` |
| R141 | `01-industry-films` | 律所 / 咨询机构专业形象 30s 宣传片（`<ConsultingBrandFilm>`） | `src/01-industry-films/R141-ConsultingBrandFilm.tsx` |
| R142 | `01-industry-films` | 宠物品牌萌系种草 20s 竖屏广告（`<PetBrandReel>`） | `src/01-industry-films/R142-PetBrandReel.tsx` |
| R143 | `01-industry-films` | 艺术展 / 文化沙龙 20s 电子邀请函视频（`<ExhibitionInviteVideo>`） | `src/01-industry-films/R143-ExhibitionInviteVideo.tsx` |
| R144 | `01-industry-films` | 雇主品牌校招 / 社招 35s 宣传片（`<HiringBrandFilm>`） | `src/01-industry-films/R144-HiringBrandFilm.tsx` |
| R145 | `01-industry-films` | 开源社区 / 黑客松 40s 活动回顾大片（`<HackathonRecap>`） | `src/01-industry-films/R145-HackathonRecap.tsx` |
| R146 | `02-cinema-camera` | 希区柯克滑动变焦（`<DollyZoom>`） | `src/02-cinema-camera/R146-DollyZoom.tsx` |
| R147 | `02-cinema-camera` | 一镜到底高速甩镜转场（`<WhipPanTransition>`） | `src/02-cinema-camera/R147-WhipPanTransition.tsx` |
| R148 | `02-cinema-camera` | Z 轴穿透大字转场（`<FlyThroughText>`） | `src/02-cinema-camera/R148-FlyThroughText.tsx` |
| R149 | `02-cinema-camera` | 有机模拟手持摄影微晃（`<OrganicHandheld>`） | `src/02-cinema-camera/R149-OrganicHandheld.tsx` |
| R150 | `02-cinema-camera` | 电影焦平面前后切换（`<RackFocus>`） | `src/02-cinema-camera/R150-RackFocus.tsx` |
| R151 | `02-cinema-camera` | 动态黄金分割与构图辅助网格（`<DynamicGridOverlay>`） | `src/02-cinema-camera/R151-DynamicGridOverlay.tsx` |
| R152 | `02-cinema-camera` | 双焦分屏构图（`<SplitDiopterFrame>`） | `src/02-cinema-camera/R152-SplitDiopterFrame.tsx` |
| R153 | `02-cinema-camera` | 电影级变速抽帧（`<SpeedRamp>`） | `src/02-cinema-camera/R153-SpeedRamp.tsx` |
| R154 | `02-cinema-camera` | 极速缩放冲击（`<CrashZoom>`） | `src/02-cinema-camera/R154-CrashZoom.tsx` |
| R155 | `02-cinema-camera` | 画中画空间折纸转换（`<SpatialOrigami>`） | `src/02-cinema-camera/R155-SpatialOrigami.tsx` |
| R156 | `02-cinema-camera` | 360° 虚拟轨道环绕镜头（`<OrbitalCameraRig>`） | `src/02-cinema-camera/R156-OrbitalCameraRig.tsx` |
| R157 | `02-cinema-camera` | 前景虚化遮挡视差（`<ForegroundParallax>`） | `src/02-cinema-camera/R157-ForegroundParallax.tsx` |
| R158 | `02-cinema-camera` | 电影宽银幕黑边动态开合（`<AnamorphicLetterbox>`） | `src/02-cinema-camera/R158-AnamorphicLetterbox.tsx` |
| R159 | `02-cinema-camera` | 静帧定格 + 工程标注弹出（`<FreezeFrameCallout>`） | `src/02-cinema-camera/R159-FreezeFrameCallout.tsx` |
| R160 | `02-cinema-camera` | 时间倒流磁带回溯效果（`<RewindEffect>`） | `src/02-cinema-camera/R160-RewindEffect.tsx` |
| R161 | `02-cinema-camera` | 双屏平行蒙太奇（`<ParallelMontage>`） | `src/02-cinema-camera/R161-ParallelMontage.tsx` |
| R162 | `02-cinema-camera` | 微距平移扫掠（`<MacroGlide>`） | `src/02-cinema-camera/R162-MacroGlide.tsx` |
| R163 | `02-cinema-camera` | 暗角呼吸聚焦（`<BreathingVignette>`） | `src/02-cinema-camera/R163-BreathingVignette.tsx` |
| R164 | `02-cinema-camera` | 变形宽银幕眩光呼吸（`<AnamorphicLensBreath>`） | `src/02-cinema-camera/R164-AnamorphicLensBreath.tsx` |
| R165 | `02-cinema-camera` | 电影级片尾滚动演职员表（`<CinemaCreditsRoll>`） | `src/02-cinema-camera/R165-CinemaCreditsRoll.tsx` |
| R166 | `03-ai-workflows` | TTS 配音 + Whisper 词级对齐自动分镜管线 | `src/03-ai-workflows/R166-tts-whisper-pipeline.ts` |
| R167 | `03-ai-workflows` | AI 静图序列 → 自动 Ken Burns 电影故事片管线 | `src/03-ai-workflows/R167-stills-kenburns-pipeline.ts` |
| R168 | `03-ai-workflows` | Markdown / 公众号长文一键转 60s 讲解短视频 | `src/03-ai-workflows/R168-markdown-to-shorts.ts` |
| R169 | `03-ai-workflows` | GitHub Release / PR 自动生成每周发版视频 | `src/03-ai-workflows/R169-github-release-video.ts` |
| R170 | `03-ai-workflows` | Notion / 飞书文档一键转高管汇报视频 Deck | `src/03-ai-workflows/R170-doc-to-exec-deck.ts` |
| R171 | `03-ai-workflows` | 播客长音频智能切片 + 金句字幕批量包装器 | `src/03-ai-workflows/R171-podcast-clipper-batch.ts` |
| R172 | `03-ai-workflows` | 财报 CSV / Excel 自动生成季度数据解说视频 | `src/03-ai-workflows/R172-financial-csv-explainer.ts` |
| R173 | `03-ai-workflows` | 电商 SKU 表格批量生产 100 条带货短视频 | `src/03-ai-workflows/R173-ecommerce-sku-batch.ts` |
| R174 | `03-ai-workflows` | 小红书静态轮播套图一键升级为动态视频 | `src/03-ai-workflows/R174-xhs-carousel-to-video.ts` |
| R175 | `03-ai-workflows` | Figma 设计稿节点 JSON 自动转产品演示片 | `src/03-ai-workflows/R175-figma-json-demo.ts` |
| R176 | `03-ai-workflows` | 每日自动资讯 / 天气 / 行情播报视频机器人 | `src/03-ai-workflows/R176-daily-briefing-bot.ts` |
| R177 | `03-ai-workflows` | 千人千面个性化用户欢迎 / 周年纪念视频 | `src/03-ai-workflows/R177-personalized-user-video.ts` |
| R178 | `03-ai-workflows` | 多语种自动翻译配音 + 字幕重排管线 | `src/03-ai-workflows/R178-multilingual-retime.ts` |
| R179 | `03-ai-workflows` | AI 角色立绘微动 + 对话剧场生成器（联动 `character_sheet/`） | `src/03-ai-workflows/R179-character-dialogue-theater.tsx` |
| R180 | `03-ai-workflows` | PPTX 解析 → 自动加动效与旁白视频转换器 | `src/03-ai-workflows/R180-pptx-to-video-pipeline.ts` |
| R181 | `03-ai-workflows` | 长视频高光自动二次包装器（横转竖 + 字幕 + 标题栏） | `src/03-ai-workflows/R181-long-to-vertical-repackager.tsx` |
| R182 | `03-ai-workflows` | 投放素材 A/B 测试多版本批量渲染器 | `src/03-ai-workflows/R182-ab-test-matrix-renderer.ts` |
| R183 | `03-ai-workflows` | 品牌合规角标、水印与免责声明自动注入中间件 | `src/03-ai-workflows/R183-BrandComplianceWrapper.tsx` |
| R184 | `03-ai-workflows` | Remotion Lambda / 多核并发分布式渲染调度模板 | `src/03-ai-workflows/R184-distributed-render.ts` |
| R185 | `03-ai-workflows` | 视频成片自动化质检门禁脚本（Video QA Gate） | `src/03-ai-workflows/R185-video-qa-gate.ts` |
| R186 | `04-narrative-components` | `<FlipBook3D>` 3D 翻页书本 / 画册组件 | `src/04-narrative-components/R186-FlipBook3D.tsx` |
| R187 | `04-narrative-components` | `<OSNotificationStack>` 仿 iOS / macOS 通知堆叠弹出组件 | `src/04-narrative-components/R187-OSNotificationStack.tsx` |
| R188 | `04-narrative-components` | `<ChatThreadFlow>` 仿微信 / Slack / Discord 群聊对话流组件 | `src/04-narrative-components/R188-ChatThreadFlow.tsx` |
| R189 | `04-narrative-components` | `<SocialPostViralCard>` 社媒帖子与点赞暴涨动画卡 | `src/04-narrative-components/R189-SocialPostViralCard.tsx` |
| R190 | `04-narrative-components` | `<BrowserAddressDemo>` 拟真浏览器地址栏输入与加载条 | `src/04-narrative-components/R190-BrowserAddressDemo.tsx` |
| R191 | `04-narrative-components` | `<TerminalProgressCLI>` 终端进度条与 ASCII Spinner 组件 | `src/04-narrative-components/R191-TerminalProgressCLI.tsx` |
| R192 | `04-narrative-components` | `<CalendarPageFlip>` 复古日历高速翻页组件 | `src/04-narrative-components/R192-CalendarPageFlip.tsx` |
| R193 | `04-narrative-components` | `<MapRouteTrace>` 地图路径轨迹动态描边组件 | `src/04-narrative-components/R193-MapRouteTrace.tsx` |
| R194 | `04-narrative-components` | `<EnergyChargeMeter>` 精密电量 / 算力 / 进度充能条 | `src/04-narrative-components/R194-EnergyChargeMeter.tsx` |
| R195 | `04-narrative-components` | `<BalanceScaleCompare>` 天平杠杆动态称重隐喻组件 | `src/04-narrative-components/R195-BalanceScaleCompare.tsx` |
| R196 | `04-narrative-components` | `<DominoChainReaction>` 多米诺骨牌连锁反应隐喻动画 | `src/04-narrative-components/R196-DominoChainReaction.tsx` |
| R197 | `04-narrative-components` | `<MagneticSnapGrid>` 磁吸卡片自动归位拼图动画 | `src/04-narrative-components/R197-MagneticSnapGrid.tsx` |
| R198 | `04-narrative-components` | `<StampImpactFX>` 实体印章 / 钢印盖章冲击特效 | `src/04-narrative-components/R198-StampImpactFX.tsx` |
| R199 | `04-narrative-components` | `<StickyNotePeel>` 便签纸贴上与撕下动画组件 | `src/04-narrative-components/R199-StickyNotePeel.tsx` |
| R200 | `04-narrative-components` | `<LoupeInspector>` 光学放大镜巡检文档 / 网页组件 | `src/04-narrative-components/R200-LoupeInspector.tsx` |
| R201 | `04-narrative-components` | `<TargetLockHUD>` 雷达扫描与目标锁定框组件 | `src/04-narrative-components/R201-TargetLockHUD.tsx` |
| R202 | `04-narrative-components` | `<MathFormulaReveal>` 科学公式与推导逐项显现组件 | `src/04-narrative-components/R202-MathFormulaReveal.tsx` |
| R203 | `04-narrative-components` | `<DiffLineToggle>` 代码 Diff 红绿逐行演变组件 | `src/04-narrative-components/R203-DiffLineToggle.tsx` |
| R204 | `04-narrative-components` | `<UrgencyCountdownRing>` 环形倒计时紧迫感组件 | `src/04-narrative-components/R204-UrgencyCountdownRing.tsx` |
| R205 | `04-narrative-components` | `<QRCodeScanCard>` 带激光扫描光束的二维码引导卡 | `src/04-narrative-components/R205-QRCodeScanCard.tsx` |
| R206 | `05-grading-audio-delivery` | 电影级调色预设组件（`<ColorGradeLayer>`） | `src/05-grading-audio-delivery/R206-ColorGradeLayer.tsx` |
| R207 | `05-grading-audio-delivery` | 人声优先智能闪避混音组件（`<AutoDuckingAudio>`） | `src/05-grading-audio-delivery/R207-AutoDuckingAudio.tsx` |
| R208 | `05-grading-audio-delivery` | 转场与微交互音效自动映射表（`sfx-mapper.ts`） | `src/05-grading-audio-delivery/R208-sfx-mapper.tsx` |
| R209 | `05-grading-audio-delivery` | 广播级音频响度标准化后处理（`-14 LUFS`） | `src/05-grading-audio-delivery/R209-loudness-normalize.ts` |
| R210 | `05-grading-audio-delivery` | 自适应亮度颗粒与暗角控制（`<AdaptiveFilmFinish>`） | `src/05-grading-audio-delivery/R210-AdaptiveFilmFinish.tsx` |
| R211 | `05-grading-audio-delivery` | 离线中英文字体预加载与防闪烁守卫（`font-loader.ts`） | `src/05-grading-audio-delivery/R211-font-loader.ts` |
| R212 | `05-grading-audio-delivery` | 多平台黄金编码导出预设集（`export-presets.ts`） | `src/05-grading-audio-delivery/R212-export-presets.ts` |
| R213 | `05-grading-audio-delivery` | 透明通道贴片素材渲染模式（Alpha Overlay Export） | `src/05-grading-audio-delivery/R213-alpha-overlay.ts` |
| R214 | `05-grading-audio-delivery` | Studio 调试时间线叠加层（`<DebugTimelineHUD>`） | `src/05-grading-audio-delivery/R214-DebugTimelineHUD.tsx` |
| R215 | `05-grading-audio-delivery` | 帧级视觉回归快照测试（Deterministic Frame Test） | `src/05-grading-audio-delivery/R215-frame-regression.ts` |
| R216 | `05-grading-audio-delivery` | 本地资产离线化与路径校验守卫（`preflight-check.ts`） | `src/05-grading-audio-delivery/R216-preflight-check.ts` |
| R217 | `05-grading-audio-delivery` | 横屏 16:9 自动智能裁切竖屏 9:16 管线 | `src/05-grading-audio-delivery/R217-smart-reframe.tsx` |
| R218 | `05-grading-audio-delivery` | 字幕文件（SRT / VTT）自动同步导出器 | `src/05-grading-audio-delivery/R218-subtitle-exporter.ts` |
| R219 | `05-grading-audio-delivery` | 长视频分段并行渲染与无损拼接脚本 | `src/05-grading-audio-delivery/R219-parallel-concat.ts` |
| R220 | `05-grading-audio-delivery` | 商业项目一键交付打包器（`deliver-pack.ts`） | `src/05-grading-audio-delivery/R220-deliver-pack.ts` |
