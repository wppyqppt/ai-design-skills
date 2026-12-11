# 卷一｜3D 交互、WebGL 着色器与创意编程特效库（60 条可运行实现）

解压后直接双击打开根目录的 `index.html`，即可在统一暗色画廊中按分类浏览、检索并实时预览全部 60 个交互特效；也可以直接单独打开任意子目录中的 `S01`–`S60` HTML 文件。

## 目录结构

```text
vol1_3d_webgl_creative_effects/
├── index.html                        # 60 合 1 交互式总览画廊（支持分类筛选、搜索、键盘切换）
├── manifest.json                     # 60 条特效元数据与文件路径清单
├── README.md                         # 使用说明
├── shared/
│   ├── tokens.css                    # 品牌 Token CSS 变量注入接口与 prefers-reduced-motion 降级
│   └── common.css                    # 公共基础样式与 HUD 控件样式
├── 01_glsl_shaders/                  # S01–S15｜原生 WebGL GLSL 着色器与流体/光影场（离线可用）
├── 02_threejs_3d_scenes/             # S16–S30｜Three.js 3D 交互场景（联网加载 three@0.147.0 CDN）
├── 03_canvas_creative_coding/        # S31–S45｜Canvas 2D / SVG 生成艺术与交互模拟（离线可用）
└── 04_css_svg_optical_filters/       # S46–S60｜CSS / SVG 光学、印刷与先锋滤镜（离线可用）
```

## 说明
- `S01`–`S15`、`S31`–`S60` 以及 `S27` 均为零外部依赖，双击即可完全离线运行。
- `S16`–`S26`、`S28`–`S30` 使用 Three.js UMD CDN（`three@0.147.0`），支持 `file://` 与本地静态服务直接打开。
- 修改 `shared/tokens.css` 中的 `--brand-*` 变量即可统一注入你的品牌色板。
