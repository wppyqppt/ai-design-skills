"""
AI Design Copilot Engine for `design_core` v2.1.

Turns a single natural-language prompt (Chinese or English) into:
  1. Best-matching master template via semantic template search (or keeps current template)
  2. WCAG AA-verified 96-variable Brand Design Tokens from inferred/explicit hex & theme mode
  3. Populated `[data-slot]` copy dictionary via:
       - Gemini API (`provider="gemini"`),
       - OpenAI-compatible API (`provider="openai"` — OpenAI / DeepSeek / OpenRouter / SiliconFlow),
       - Local Ollama (`provider="ollama"`), or
       - Zero-key deterministic `smart-local` director fallback (`provider="smart-local"`).
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests

from . import api
from .paths import TEMPLATES_DIR
from .registry import load_template_manifest
from .tokens import load_brand_tokens

COLOR_MOOD_PRESETS: List[Tuple[Tuple[str, ...], str, str, str]] = [
    (("祖母绿", "深绿", "翡翠", "森林", "emerald", "teal", "forest"), "#0D9488", "dark", "emerald_copilot"),
    (("薄荷", "清新绿", "抹茶", "mint", "sage"), "#10B981", "light", "mint_copilot"),
    (("赛博紫", "深紫", "紫罗兰", "霓虹紫", "purple", "violet", "indigo"), "#7C3AED", "dark", "violet_copilot"),
    (("米白", "纸感", "极简白", "浅色", "杂志", "editorial", "warm paper", "light", "ivory"), "#A62E0F", "light", "editorial_copilot"),
    (("苹果", "银白", "极简灰", "洁白", "minimal light", "apple"), "#0284C7", "light", "silver_copilot"),
    (("珊瑚", "橙红", "活力橙", "暖橙", "coral", "orange", "sunset"), "#F97316", "dark", "coral_copilot"),
    (("玫瑰", "品红", "洋红", "粉紫", "rose", "magenta", "pink"), "#EC4899", "dark", "rose_copilot"),
    (("黑金", "琥珀", "鎏金", "奢华金", "amber", "gold", "luxury"), "#D97706", "dark", "amber_copilot"),
    (("深海", "科技蓝", "钴蓝", "冰蓝", "ocean", "blue", "cyan", "tech"), "#0EA5E9", "dark", "ocean_copilot"),
    (("朱红", "中国红", "赤红", "crimson", "red"), "#DC2626", "dark", "crimson_copilot"),
]

TEMPLATE_KEYWORD_HINTS: List[Tuple[Tuple[str, ...], str]] = [
    (("定价", "套餐", "价格", "会员", "档位", "pricing", "plan", "tier"), "pricing_comparison_grid.html"),
    (("架构", "拓扑", "系统图", "微服务", "流程图", "architecture", "topology", "diagram"), "architecture_diagram_master.html"),
    (("数据", "图表", "折线", "柱状", "趋势", "报表", "指标", "chart", "analytics", "kpi", "benchmark"), "data_chart_infographic.html"),
    (("小红书", "套图", "滑动", "轮播", "卡片组", "carousel", "instagram", "3:4"), "social_carousel_master.html"),
    (("更新日志", "版本", "发版", "changelog", "release notes"), "changelog_infographic.html"),
    (("路线图", "时间轴", "里程碑", "规划", "roadmap", "timeline", "milestone"), "timeline_roadmap_master.html"),
    (("演讲", "嘉宾", "大会", "沙龙", "直播海报", "speaker", "summit", "conference", "event"), "speaker_event_poster.html"),
    (("命令行", "cli", "终端", "sdk", "开发者", "developer", "terminal", "code"), "developer_cli_launch.html"),
    (("电商", "商品", "带货", "产品卡", "好物", "ecommerce", "product card", "shop"), "ecommerce_product_card.html"),
    (("金句", "语录", "引文", "名言", "quote", "testimonial"), "quote_editorial_card.html"),
    (("og", "分享卡", "封面卡", "github封面", "博客封面", "open graph"), "og_card_master.html"),
    (("ppt", "演示", "幻灯片", "汇报", "路演", "deck", "slide", "keynote"), "slide_deck_master.html"),
    (("bento", "看板", "网格卡片", "特性展示", "dashboard"), "ui_bento_showcase.html"),
    (("瑞士", "网格海报", "swiss"), "poster_swiss_grid.html"),
    (("动效", "视频", "宣传片", "motion", "video", "showreel"), "motion_showreel_master.html"),
]


def infer_brand_intent(prompt: str) -> Tuple[Optional[str], Optional[str], str]:
    """Infer `(hex_color, mode, brand_name)` from natural language prompt."""
    low = prompt.lower()
    hex_match = re.search(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", prompt)
    explicit_hex = hex_match.group(0).upper() if hex_match else None

    explicit_mode: Optional[str] = None
    if any(k in low for k in ("亮色", "浅色", "白底", "米白", "明亮", "light mode", "light theme")):
        explicit_mode = "light"
    elif any(k in low for k in ("暗黑", "深色", "黑底", "夜间", "dark mode", "dark theme")):
        explicit_mode = "dark"

    for keywords, preset_hex, preset_mode, preset_name in COLOR_MOOD_PRESETS:
        if any(kw in low for kw in keywords):
            return explicit_hex or preset_hex, explicit_mode or preset_mode, preset_name

    if explicit_hex:
        return explicit_hex, explicit_mode or "dark", f"copilot_{explicit_hex.lstrip('#').lower()}"
    if explicit_mode:
        return ("#0284C7" if explicit_mode == "light" else "#38BDF8"), explicit_mode, f"copilot_{explicit_mode}"
    return None, None, "default_tech"


def select_best_template(prompt: str, current_template: Optional[str] = None) -> Dict[str, Any]:
    """Choose the best matching template from manifest using hints + semantic template search."""
    manifest = load_template_manifest()
    templates = manifest.get("templates", [])
    by_file = {t.get("file"): t for t in templates}
    low = prompt.lower()

    # Keep current template if user explicitly refers to editing the current canvas
    if current_template and current_template in by_file:
        if any(k in low for k in ("当前页", "这张", "当前画布", "保持模板", "不要换模板", "keep template", "current page")):
            return by_file[current_template]

    for keywords, target_file in TEMPLATE_KEYWORD_HINTS:
        if target_file in by_file and any(kw in low for kw in keywords):
            return by_file[target_file]

    # Fallback to semantic template search engine (query_templates.py)
    try:
        res = api.query_design_templates(query=prompt, top_k=1)
        top = (res.get("results") or [None])[0]
        if top:
            fname = top.get("filename") or top.get("file")
            if fname in by_file and float(top.get("score", 0)) >= 0.35:
                return by_file[fname]
    except Exception:
        pass

    if current_template and current_template in by_file:
        return by_file[current_template]
    return templates[0] if templates else {"id": "poster_hero_composite", "file": "poster_hero_composite.html", "width": 1920, "height": 1080}


def extract_template_slots(template_file: str) -> Dict[str, str]:
    """Extract editable text `[data-slot]` keys & default sample copy directly from template HTML."""
    tpl_path = TEMPLATES_DIR / Path(template_file).name
    if not tpl_path.exists():
        return {}
    html = tpl_path.read_text(encoding="utf-8")
    # Match leaf-ish elements bearing data-slot="..."
    pattern = re.compile(
        r"""<([a-zA-Z0-9]+)[^>]*\bdata-slot=["']([^"']+)["'][^>]*>(.*?)</\1>""",
        flags=re.S,
    )
    skip = {"hero-canvas", "safe-zone-stage", "hero-image", "cover-hero-image"}
    slots: Dict[str, str] = {}
    for tag, slot_name, inner in pattern.findall(html):
        if tag.lower() in ("img", "svg", "video", "section", "main", "div", "article") and "data-slot=" in inner:
            continue
        if slot_name in skip or slot_name in slots:
            continue
        clean = re.sub(r"<[^>]+>", " ", inner)
        clean = re.sub(r"\s+", " ", clean).strip()
        if clean:
            slots[slot_name] = clean[:160]
    return slots


def _extract_topic_from_prompt(prompt: str) -> str:
    """Heuristically extract core product/topic noun phrase from a Chinese/English design brief."""
    cleaned = re.sub(r"#[0-9a-fA-F]{3,6}", "", prompt)
    # Iteratively strip stacked leading action verbs ("帮我" + "做一张" -> "")
    lead_pat = re.compile(
        r"^(请|帮我|给我|帮忙|我想|想要|做一张|做一个|做一套|生成一张|生成一个|设计一张|设计一个|把当前页改成|当前页改成|改成|做成|create|make|design|build)\s*",
        flags=re.I,
    )
    for _ in range(4):
        nxt = lead_pat.sub("", cleaned).strip()
        if nxt == cleaned:
            break
        cleaned = nxt
    cleaned = re.split(r"[，,。!！;；]", cleaned)[0].strip()
    cleaned = re.sub(
        r"(的)?(三档|3档|3\s*档|定价页|定价表|架构图|拓扑图|数据看板|趋势图|小红书|滑动套图|海报|封面|演示文稿|ppt|长图|卡片|更新日志|路线图|风格|主题|配色).*$",
        "",
        cleaned,
        flags=re.I,
    ).strip(" 的")
    return cleaned or prompt.strip()[:28]


def _is_style_only_edit(prompt: str) -> bool:
    """Detect prompts that only ask to re-skin / change colors on the current canvas."""
    low = prompt.lower()
    has_keep = any(k in low for k in ("当前页", "当前画布", "这张", "current page", "this page"))
    has_style = any(k in low for k in ("主题", "配色", "主色", "风格", "换色", "换肤", "黑金", "暗黑", "浅色", "米白", "theme", "color", "palette"))
    has_copy_intent = any(k in low for k in ("文案", "标题", "内容", "改成关于", "换成关于", "rewrite", "copy"))
    return has_keep and has_style and not has_copy_intent


def _smart_local_fill_slots(prompt: str, template_meta: Dict[str, Any], default_slots: Dict[str, str]) -> Dict[str, str]:
    """Zero-API-key deterministic slot copy synthesizer tailored to the user's brief."""
    if _is_style_only_edit(prompt):
        return {}
    topic = _extract_topic_from_prompt(prompt)
    tpl_file = template_meta.get("file", "")
    updates: Dict[str, str] = {}

    for key, orig in default_slots.items():
        k = key.lower()
        if "eyebrow" in k or k == "badge":
            updates[key] = f"{topic.upper()[:24]} // STUDIO EDITION"
        elif "headline" in k or k in ("title", "cover-headline", "s1-headline", "card1-title"):
            if "pricing" in tpl_file:
                updates[key] = f"{topic} · 灵活透明的团队定价方案"
            elif "architecture" in tpl_file:
                updates[key] = f"{topic} · 高可用分层系统架构拓扑"
            elif "data_chart" in tpl_file:
                updates[key] = f"{topic} · 核心增长与质量趋势看板"
            elif "social_carousel" in tpl_file:
                updates[key] = f"{topic}：效率翻倍的核心实战指南"
            elif "changelog" in tpl_file:
                updates[key] = f"{topic} 全新版本重磅发布"
            elif "developer_cli" in tpl_file:
                updates[key] = f"{topic}：一行命令驱动全流程自动化"
            else:
                updates[key] = f"{topic} · 下一代智能体验"
        elif "subtitle" in k or "subheadline" in k or "desc" in k and k in ("subtitle", "subheadline", "cover-subtitle"):
            updates[key] = f"围绕「{prompt.strip()[:64]}」自动装配的视觉方案，兼顾高对比度可读性与工业级信息层级。"
        elif k in ("cta", "primary-cta", "cta-text"):
            updates[key] = f"立即体验 {topic[:12]}"
        elif k in ("deck-brand", "brand-name", "footer-left", "deck-footer-left"):
            updates[key] = f"{topic.upper()[:28]} · DESIGN SYSTEM"
        elif k == "period":
            updates[key] = "2026 RELEASE · LIVE BRIEF"
        elif "architecture" in tpl_file:
            arch_map = {
                "lane-1-tag": f"01 · {topic.upper()[:14]} ACCESS",
                "lane-2-tag": f"02 · {topic.upper()[:14]} CORE",
                "lane-3-tag": f"03 · {topic.upper()[:14]} OUTPUT",
                "n1-title": f"{topic[:10]} 统一接入网关",
                "n2-title": f"{topic[:10]} SDK 与 CLI 接口",
                "n3-title": f"{topic[:10]} 可视化控制台",
                "c1-title": f"{topic[:10]} 分布式核心引擎",
                "c2-title": f"{topic[:10]} 智能调度与路由层",
                "c3-title": f"{topic[:10]} 自动治理与校验闭环",
                "o1-title": f"{topic[:10]} 实时数据与存储层",
                "o2-title": f"{topic[:10]} 多端同步与开放 API",
                "o3-title": f"{topic[:10]} 可观测与高可用监控",
                "tele-1": f"{topic[:14]} · 3-Layer Decoupled Topology",
                "tele-2": "Sub-50ms P99 · Zero Single Point",
                "tele-3": "Auto-Scaling · Strict Governance",
                "tele-4": "Production Ready · Full Telemetry",
            }
            if k in arch_map:
                updates[key] = arch_map[k]

    return updates


def _extract_json_object(raw_text: str) -> Dict[str, Any]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start : end + 1])
    return json.loads(text)


def call_llm_json(
    sys_prompt: str,
    user_payload: str,
    provider: str,
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.65,
) -> Dict[str, Any]:
    """Shared JSON-mode caller for Gemini, OpenAI-compatible (DeepSeek/OpenRouter), and local Ollama."""
    prov = provider.lower().strip()
    if prov == "gemini":
        key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise ValueError("Missing Gemini API key.")
        mdl = model or "gemini-2.5-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key}"
        resp = requests.post(
            url,
            json={
                "systemInstruction": {"parts": [{"text": sys_prompt}]},
                "contents": [{"role": "user", "parts": [{"text": user_payload}]}],
                "generationConfig": {"responseMimeType": "application/json", "temperature": temperature},
            },
            timeout=35,
        )
        resp.raise_for_status()
        body = resp.json()
        text = body["candidates"][0]["content"]["parts"][0]["text"]
        return _extract_json_object(text)

    if prov in ("openai", "ollama"):
        if prov == "ollama":
            endpoint = (base_url or "http://127.0.0.1:11434/v1").rstrip("/") + "/chat/completions"
            mdl = model or "qwen2.5:7b"
            headers = {"Content-Type": "application/json"}
        else:
            key = api_key or os.environ.get("OPENAI_API_KEY")
            if not key:
                raise ValueError("Missing OpenAI-compatible API key.")
            endpoint = (base_url or "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
            mdl = model or "gpt-4o-mini"
            headers = {"Content-Type": "application/json", "Authorization": f"Bearer {key}"}

        sess = requests.Session()
        if "127.0.0.1" in endpoint or "localhost" in endpoint:
            sess.trust_env = False
        resp = sess.post(
            endpoint,
            headers=headers,
            json={
                "model": mdl,
                "temperature": temperature,
                "response_format": {"type": "json_object"},
                "messages": [
                    {"role": "system", "content": sys_prompt},
                    {"role": "user", "content": user_payload},
                ],
            },
            timeout=45,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"]
        return _extract_json_object(text)

    raise ValueError(f"Unsupported LLM provider: {provider}")


def _call_llm_for_slots(
    prompt: str,
    template_meta: Dict[str, Any],
    default_slots: Dict[str, str],
    provider: str,
    api_key: Optional[str],
    base_url: Optional[str],
    model: Optional[str],
) -> Dict[str, Any]:
    """Call Gemini, OpenAI-compatible, or local Ollama API for creative structured slot JSON."""
    sys_prompt = (
        "You are an editorial visual director for AI Design Skills. "
        "Given the user's design brief and the target HTML template's `[data-slot]` keys + sample lengths, "
        "return ONLY a valid JSON object with keys: "
        '{"brand_hex": "#RRGGBB or null", "brand_mode": "dark" or "light" or null, '
        '"rationale": "1 short sentence in Chinese", "slots": { "<slot_key>": "<concise tailored copy>" }}. '
        "Keep every slot value concise and similar in character length to its sample to avoid overflow. "
        "Write copy in the same language as the user brief."
    )
    user_payload = json.dumps(
        {
            "brief": prompt,
            "template": {
                "file": template_meta.get("file"),
                "title": template_meta.get("title"),
                "ratio": template_meta.get("ratio"),
            },
            "slots_schema_with_samples": default_slots,
        },
        ensure_ascii=False,
    )
    return call_llm_json(
        sys_prompt=sys_prompt,
        user_payload=user_payload,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
    )


def run_design_copilot(
    prompt: str,
    current_template: Optional[str] = None,
    current_slots: Optional[Dict[str, str]] = None,
    provider: str = "auto",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """End-to-end AI Design Copilot orchestrator returning template, brand tokens, and slot edits."""
    brief = (prompt or "").strip()
    if not brief:
        raise ValueError("Prompt cannot be empty.")

    tpl_meta = select_best_template(brief, current_template=current_template)
    tpl_file = tpl_meta.get("file", "poster_hero_composite.html")
    default_slots = extract_template_slots(tpl_file)
    if current_slots and tpl_file == current_template:
        # Merge live canvas text as reference baseline
        merged = dict(default_slots)
        for k, v in current_slots.items():
            if v:
                merged[k] = v
        default_slots = merged

    inferred_hex, inferred_mode, brand_name = infer_brand_intent(brief)

    # Resolve provider: explicit -> env auto-detect -> smart-local
    eff_provider = (provider or "auto").lower().strip()
    if eff_provider == "auto":
        if api_key and base_url:
            eff_provider = "openai"
        elif api_key or os.environ.get("GEMINI_API_KEY"):
            eff_provider = "gemini"
        elif os.environ.get("OPENAI_API_KEY"):
            eff_provider = "openai"
        else:
            eff_provider = "smart-local"

    llm_note = "Smart Local 语义导演（免 API Key）"
    slot_updates: Dict[str, str] = {}
    rationale = f"已匹配母版 {tpl_meta.get('title', tpl_file)}，按需求自动填充核心槽位。"

    if eff_provider in ("gemini", "openai", "ollama"):
        try:
            llm_out = _call_llm_for_slots(
                prompt=brief,
                template_meta=tpl_meta,
                default_slots=default_slots,
                provider=eff_provider,
                api_key=api_key,
                base_url=base_url,
                model=model,
            )
            raw_slots = llm_out.get("slots") or {}
            if isinstance(raw_slots, dict):
                slot_updates = {str(k): str(v) for k, v in raw_slots.items() if v is not None and str(v).strip()}
            if llm_out.get("brand_hex") and re.fullmatch(r"#[0-9a-fA-F]{6}", str(llm_out["brand_hex"])):
                inferred_hex = str(llm_out["brand_hex"]).upper()
            if llm_out.get("brand_mode") in ("dark", "light"):
                inferred_mode = str(llm_out["brand_mode"])
            if llm_out.get("rationale"):
                rationale = str(llm_out["rationale"])
            llm_note = f"{eff_provider.upper()} ({model or 'default'})"
        except Exception as exc:
            # Graceful fallback to smart-local so UI never breaks
            slot_updates = _smart_local_fill_slots(brief, tpl_meta, default_slots)
            llm_note = f"Smart Local 回退（{eff_provider} 调用失败: {str(exc)[:60]}）"
    else:
        slot_updates = _smart_local_fill_slots(brief, tpl_meta, default_slots)

    # Synthesize WCAG AA 96-var brand tokens if a color or mode was inferred
    brand_tokens: Optional[Dict[str, Any]] = None
    brand_id = "default_tech"
    if inferred_hex:
        with tempfile.TemporaryDirectory(prefix="ads_copilot_brand_") as tmp:
            b_res = api.generate_brand_tokens(
                name=brand_name,
                hex_color=inferred_hex,
                mode=inferred_mode or "dark",
                out_dir=tmp,
                no_preview=True,
            )
            brand_tokens = json.loads(Path(b_res["json_path"]).read_text(encoding="utf-8"))
            brand_id = "__custom__"
    elif inferred_mode == "light":
        brand_id = "editorial_minimal"
        brand_tokens = load_brand_tokens("editorial_minimal")

    return {
        "status": "PASS",
        "engine": llm_note,
        "template": tpl_file,
        "template_meta": {
            "id": tpl_meta.get("id"),
            "file": tpl_file,
            "title": tpl_meta.get("title", tpl_file),
            "width": int(tpl_meta.get("width", 1920)),
            "height": int(tpl_meta.get("height", 1080)),
            "ratio": tpl_meta.get("ratio", "16:9"),
        },
        "brand_id": brand_id,
        "brand_hex": inferred_hex,
        "brand_mode": inferred_mode,
        "brand_tokens": brand_tokens,
        "slots": slot_updates,
        "slot_count": len(slot_updates),
        "rationale": rationale,
    }
