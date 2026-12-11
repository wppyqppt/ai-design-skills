export interface MotionTemplateSpec {
  id: string;
  title: string;
  category: string;
  durationInFrames: number;
  fps: number;
  width: number;
  height: number;
  htmlPath: string;
}

export const MOTION_REGISTRY: MotionTemplateSpec[] = [
  { id: 'M01', title: "逐词弹性拆词快剪 (Kinetic Word Slam)", category: '01_kinetic_typography', durationInFrames: 294, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M01_kinetic_word_slam.html' },
  { id: 'M02', title: "遮罩切片平滑上升文字揭示 (Clip-Path Mask Rise)", category: '01_kinetic_typography', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M02_clip_path_mask_rise.html' },
  { id: 'M03', title: "字距弹性挤压与拉伸冲击 (Tracking Squeeze Reveal)", category: '01_kinetic_typography', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M03_tracking_squeeze_reveal.html' },
  { id: 'M04', title: "空心描边字与实心字交错横移 (Outline-Fill Kinetic Bands)", category: '01_kinetic_typography', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M04_outline_fill_kinetic_bands.html' },
  { id: 'M05', title: "SVG 环形路径文字公转 (Circular Path Typography)", category: '01_kinetic_typography', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M05_circular_path_typography.html' },
  { id: 'M06', title: "终端字符解码微故障揭示 (Scramble Cipher Title)", category: '01_kinetic_typography', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M06_scramble_cipher_title.html' },
  { id: 'M07', title: "双语大字节奏卡点对撞 (Bilingual Split Slam)", category: '01_kinetic_typography', durationInFrames: 192, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M07_bilingual_split_slam.html' },
  { id: 'M08', title: "手写毛笔路径描边显现 (Calligraphy Stroke Draw)", category: '01_kinetic_typography', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M08_calligraphy_stroke_draw.html' },
  { id: 'M09', title: "3D 翻板机场时刻表文字 (Split-Flap Board Reveal)", category: '01_kinetic_typography', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M09_split_flap_board_reveal.html' },
  { id: 'M10', title: "复古报纸头条快闪拼贴 (Editorial Newspaper Flash)", category: '01_kinetic_typography', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M10_editorial_newspaper_flash.html' },
  { id: 'M11', title: "新中式竖排题签与印章落印 (Eastern Monograph Title)", category: '01_kinetic_typography', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M11_eastern_monograph_title.html' },
  { id: 'M12', title: "卡拉 OK 逐词高亮金句字幕 (Word-by-Word Highlight Caption)", category: '01_kinetic_typography', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../01_kinetic_typography/M12_word_by_word_highlight_caption.html' },
  { id: 'M13', title: "连续虚拟摄像机运镜 (Continuous Virtual Camera)", category: '02_product_saas_ui', durationInFrames: 720, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M13_continuous_virtual_camera.html' },
  { id: 'M14', title: "UI 界面局部光学放大与模拟光标演示 (UI Zoom & Cursor Walkthrough)", category: '02_product_saas_ui', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M14_ui_zoom_cursor_walkthrough.html' },
  { id: 'M15', title: "Bento 特性矩阵波浪弹入 (Staggered Bento Showcase)", category: '02_product_saas_ui', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M15_staggered_bento_showcase.html' },
  { id: 'M16', title: "代码 Magic Move 平滑演变 + 实时终端流 (Code Magic Move)", category: '02_product_saas_ui', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M16_code_magic_move.html' },
  { id: 'M17', title: "移动端 App 多屏连续交互流 (Mobile Multi-Screen Flow)", category: '02_product_saas_ui', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M17_mobile_multi_screen_flow.html' },
  { id: 'M18', title: "Web 官网长页面丝滑自动滚动演示 (Smooth Website Scroll Reel)", category: '02_product_saas_ui', durationInFrames: 420, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M18_smooth_website_scroll_reel.html' },
  { id: 'M19', title: "三档定价对比动态聚焦片 (Dynamic Pricing Spotlight)", category: '02_product_saas_ui', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M19_dynamic_pricing_spotlight.html' },
  { id: 'M20', title: "产品 Before / After 实时对比滑块动效 (Split Compare Reveal)", category: '02_product_saas_ui', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M20_split_compare_reveal.html' },
  { id: 'M21', title: "硬件/架构 3D 爆炸分层拆解动效 (Exploded Layers Reveal)", category: '02_product_saas_ui', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M21_exploded_layers_reveal.html' },
  { id: 'M22', title: "品牌 Logo 物理弹性演绎片头 (Logo Stinger 3s)", category: '02_product_saas_ui', durationInFrames: 180, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M22_logo_stinger_3s.html' },
  { id: 'M23', title: "版本更新 Changelog 竖屏播报 (Vertical Release Notes Reel)", category: '02_product_saas_ui', durationInFrames: 360, fps: 60, width: 1080, height: 1920, htmlPath: '../02_product_saas_ui/M23_vertical_release_notes_reel.html' },
  { id: 'M24', title: "AI 对话与多模态生成实时演示片 (AI Prompt-to-Result Demo)", category: '02_product_saas_ui', durationInFrames: 390, fps: 60, width: 1920, height: 1080, htmlPath: '../02_product_saas_ui/M24_ai_prompt_to_result_demo.html' },
  { id: 'M25', title: "动态条形图排名竞速 (Bar Chart Race)", category: '03_data_stories_infographics', durationInFrames: 390, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M25_bar_chart_race.html' },
  { id: 'M26', title: "巨型 KPI 翻牌计数器与里程碑冲击 (Monumental KPI Counter)", category: '03_data_stories_infographics', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M26_monumental_kpi_counter.html' },
  { id: 'M27', title: "折线/面积图路径生长与拐点标注 (Line Chart Draw-On)", category: '03_data_stories_infographics', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M27_line_chart_draw_on.html' },
  { id: 'M28', title: "多维气泡图时间演进 (Animated Hans Rosling Bubble Chart)", category: '03_data_stories_infographics', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M28_animated_bubble_chart.html' },
  { id: 'M29', title: "地图航线飞线与区域点亮动效 (Geo Flight & Region Pulse)", category: '03_data_stories_infographics', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M29_geo_flight_region_pulse.html' },
  { id: 'M30', title: "桑基图流量与资金流动动效 (Animated Sankey Flow)", category: '03_data_stories_infographics', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M30_animated_sankey_flow.html' },
  { id: 'M31', title: "环形/南丁格尔玫瑰图扇区绽放 (Radial Chart Bloom)", category: '03_data_stories_infographics', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M31_radial_chart_bloom.html' },
  { id: 'M32', title: "Spotify Wrapped 风格年度数据总结多镜短片 (Year-in-Review Reel)", category: '03_data_stories_infographics', durationInFrames: 600, fps: 60, width: 1080, height: 1920, htmlPath: '../03_data_stories_infographics/M32_year_in_review_reel.html' },
  { id: 'M33', title: "金融 K 线回放与趋势突破信号 (Financial Candlestick Replay)", category: '03_data_stories_infographics', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M33_financial_candlestick_replay.html' },
  { id: 'M34', title: "科学双轴实验对比与误差线动画 (Science Dual-Axis Motion)", category: '03_data_stories_infographics', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M34_science_dual_axis_motion.html' },
  { id: 'M35', title: "横向时间轴里程碑镜头推进 (Timeline Panning Showcase)", category: '03_data_stories_infographics', durationInFrames: 420, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M35_timeline_panning_showcase.html' },
  { id: 'M36', title: "转化漏斗逐层收缩揭示 (Conversion Funnel Motion)", category: '03_data_stories_infographics', durationInFrames: 288, fps: 60, width: 1920, height: 1080, htmlPath: '../03_data_stories_infographics/M36_conversion_funnel_motion.html' },
  { id: 'M37', title: "Luma Matte 黑白遮罩转场引擎 (Luma Matte Transition Engine)", category: '04_transitions_audio_social', durationInFrames: 288, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M37_luma_matte_transition_engine.html' },
  { id: 'M38', title: "光学扫光/漏光无抠像转场层 (Optical Light Leak Transition)", category: '04_transitions_audio_social', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M38_optical_light_leak_transition.html' },
  { id: 'M39', title: "几何图形匹配剪辑转场 (Match Cut Morph)", category: '04_transitions_audio_social', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M39_match_cut_morph.html' },
  { id: 'M40', title: "音频频谱柱状与圆环实时可视化 (Audio Visualizer Pack)", category: '04_transitions_audio_social', durationInFrames: 480, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M40_audio_visualizer_pack.html' },
  { id: 'M41', title: "1:1 播客切片与访谈金句动效卡 (Podcast Clip Square)", category: '04_transitions_audio_social', durationInFrames: 330, fps: 60, width: 1080, height: 1080, htmlPath: '../04_transitions_audio_social/M41_podcast_clip_square.html' },
  { id: 'M42', title: "9:16 抖音/小红书 3 秒强 Hook 短视频母版 (Vertical 3s Hook)", category: '04_transitions_audio_social', durationInFrames: 540, fps: 60, width: 1080, height: 1920, htmlPath: '../04_transitions_audio_social/M42_vertical_3s_hook_template.html' },
  { id: 'M43', title: "9:16 竖屏新消费/电商带货快剪母版 (Vertical E-Commerce Fast Cut)", category: '04_transitions_audio_social', durationInFrames: 360, fps: 60, width: 1080, height: 1920, htmlPath: '../04_transitions_audio_social/M43_vertical_ecommerce_fast_cut.html' },
  { id: 'M44', title: "2.5D 画展与杂志摄影视差纪录片 (Editorial Ken Burns)", category: '04_transitions_audio_social', durationInFrames: 360, fps: 60, width: 1920, height: 804, htmlPath: '../04_transitions_audio_social/M44_editorial_ken_burns.html' },
  { id: 'M45', title: "通用高转化片尾 CTA 与关注定版 (End-Card Outro 4s)", category: '04_transitions_audio_social', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M45_end_card_outro_4s.html' },
  { id: 'M46', title: "节拍点自动同步视觉引擎 (Audio-Reactive Beat Sync)", category: '04_transitions_audio_social', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M46_audio_reactive_beat_sync.html' },
  { id: 'M47', title: "多画面分屏与画中画动态重组 (Dynamic Bento Split-Screen)", category: '04_transitions_audio_social', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M47_dynamic_bento_split_screen.html' },
  { id: 'M48', title: "双语字幕动态排版引擎 (Pro Subtitle Styler)", category: '04_transitions_audio_social', durationInFrames: 480, fps: 60, width: 1920, height: 1080, htmlPath: '../04_transitions_audio_social/M48_pro_subtitle_styler.html' },
  { id: 'M49', title: "复古 Mac OS 9 / Win95 桌面弹窗连环动效 (Retro OS Popups)", category: '05_retro_avantgarde_art', durationInFrames: 270, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M49_retro_macos9_win95_popups.html' },
  { id: 'M50', title: "赛博机能 HUD 仪表启动序列 (Cyber-Tech Boot Sequence)", category: '05_retro_avantgarde_art', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M50_cyber_tech_boot_sequence.html' },
  { id: 'M51', title: "Y2K 酸性液态星芒片头 (Acid Y2K Intro)", category: '05_retro_avantgarde_art', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M51_acid_y2k_intro.html' },
  { id: 'M52', title: "包豪斯几何碰撞循环短片 (Bauhaus Kinetic Loop)", category: '05_retro_avantgarde_art', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M52_bauhaus_kinetic_loop.html' },
  { id: 'M53', title: "Risograph 孔版 12fps 手工定格动画 (Stop-Motion Riso)", category: '05_retro_avantgarde_art', durationInFrames: 240, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M53_stop_motion_riso.html' },
  { id: 'M54', title: "手绘涂鸦标注动态圈画层 (Animated Doodle Callouts)", category: '05_retro_avantgarde_art', durationInFrames: 252, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M54_animated_doodle_callouts.html' },
  { id: 'M55', title: "35mm 电影胶片倒计时与暗房显影片头 (35mm Film Countdown)", category: '05_retro_avantgarde_art', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M55_film_35mm_countdown_develop.html' },
  { id: 'M56', title: "8-Bit 像素风游戏开场与对话框动效 (8-Bit RPG Dialog)", category: '05_retro_avantgarde_art', durationInFrames: 300, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M56_pixel_8bit_rpg_dialog.html' },
  { id: 'M57', title: "折纸与多层剪纸逐层展开动效 (Origami Unfold)", category: '05_retro_avantgarde_art', durationInFrames: 288, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M57_origami_unfold.html' },
  { id: 'M58', title: "新中式水墨晕染与卷轴缓展动效 (Eastern Ink Scroll Unroll)", category: '05_retro_avantgarde_art', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M58_eastern_ink_scroll_unroll.html' },
  { id: 'M59', title: "暗场奢品腕表/香氛光影缓推动效 (Dark Luxury Light Sweep)", category: '05_retro_avantgarde_art', durationInFrames: 360, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M59_dark_luxury_light_sweep.html' },
  { id: 'M60', title: "建筑工程蓝图 CAD 逐线绘制动效 (CAD Blueprint Line Draw)", category: '05_retro_avantgarde_art', durationInFrames: 330, fps: 60, width: 1920, height: 1080, htmlPath: '../05_retro_avantgarde_art/M60_cad_blueprint_line_draw.html' }
];
