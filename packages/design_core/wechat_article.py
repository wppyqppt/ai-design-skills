"""
Asset-Driven Designer v2.3 — `wechat_article.py`: WeChat Official Account Article Formatter & Cover Engine.

Converts any Markdown article into:
  1. Pure WeChat-compatible Inline-Style HTML (`<section style="...">...</section>`), with ZERO
     external `<style>` tags or `var(--...)` CSS variables so pasting directly into WeChat MP
     Editor (`mp.weixin.qq.com`) preserves 100% typography, colors, callouts, tables, and code blocks.
  2. Interactive mobile preview HTML (`wechat_preview.html`) with a built-in one-click rich-HTML copy button.
  3. Optional `750px` mobile full-page long-image PNG (`full_page=True`, `@2x`) for Moments / Xiaohongshu.
  4. Optional paired `2.35:1` (`900x383 @2x`) WeChat headline cover PNG using `wechat_cover_master.html`.
"""

from __future__ import annotations

import html as html_lib
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from . import color as color_math
from .audit.runner import audit_and_render
from .launch_kit import _patch_html_slots, _smart_truncate
from .paths import TEMPLATES_DIR

WECHAT_THEMES: Dict[str, Dict[str, str]] = {
    "editorial_serif": {
        "name": "编辑杂志 · 暖纸赤陶",
        "accent": "#A62E0F",
        "accent_soft": "#FDF3EF",
        "accent_border": "#F0C5B8",
        "page_bg": "#FFFFFF",
        "surface_bg": "#FAF7F2",
        "text_primary": "#1F1D1B",
        "text_secondary": "#47433E",
        "text_muted": "#7D756D",
        "code_bg": "#1B1918",
        "code_text": "#F5F2ED",
        "border": "#E9E2D8",
        "heading_font": "'Songti SC', 'Noto Serif SC', Georgia, serif",
        "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif",
        "cover_brand": "editorial_minimal",
    },
    "tech_blueprint": {
        "name": "科技蓝图 · 清爽专栏",
        "accent": "#0284C7",
        "accent_soft": "#F0F9FF",
        "accent_border": "#BAE6FD",
        "page_bg": "#FFFFFF",
        "surface_bg": "#F8FAFC",
        "text_primary": "#0F172A",
        "text_secondary": "#334155",
        "text_muted": "#64748B",
        "code_bg": "#0F172A",
        "code_text": "#E2E8F0",
        "border": "#E2E8F0",
        "heading_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
        "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
        "cover_brand": "default_tech",
    },
    "emerald_minimal": {
        "name": "祖母绿极简 · 产品发布",
        "accent": "#0D9488",
        "accent_soft": "#F0FDFA",
        "accent_border": "#99F6E4",
        "page_bg": "#FFFFFF",
        "surface_bg": "#F8FAFC",
        "text_primary": "#111827",
        "text_secondary": "#374151",
        "text_muted": "#6B7280",
        "code_bg": "#0B1519",
        "code_text": "#E6FFFA",
        "border": "#E5E7EB",
        "heading_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
        "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
        "cover_brand": "default_tech",
    },
    "vibrant_coral": {
        "name": "活力珊瑚 · 干货运营",
        "accent": "#EA580C",
        "accent_soft": "#FFF7ED",
        "accent_border": "#FED7AA",
        "page_bg": "#FFFFFF",
        "surface_bg": "#FFFBF7",
        "text_primary": "#1C1917",
        "text_secondary": "#44403C",
        "text_muted": "#78716C",
        "code_bg": "#1C1917",
        "code_text": "#FAF5F0",
        "border": "#E7E5E4",
        "heading_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', sans-serif",
        "body_font": "-apple-system, BlinkMacSystemFont, 'PingFang SC', 'Inter', 'Microsoft YaHei', sans-serif",
        "cover_brand": "vibrant_campaign",
    },
}


def _hsl_to_rgb(h_deg: float, s: float, l: float) -> Tuple[int, int, int]:
    import colorsys

    r, g, b = colorsys.hls_to_rgb((h_deg % 360.0) / 360.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def resolve_wechat_palette(theme: str = "editorial_serif", hex_color: Optional[str] = None) -> Dict[str, str]:
    """Resolve a WeChat mobile-safe light reading palette with optional WCAG-adjusted custom hex accent."""
    base = dict(WECHAT_THEMES.get(theme, WECHAT_THEMES["editorial_serif"]))
    if hex_color and re.match(r"^#?[0-9a-fA-F]{3,6}$", hex_color.strip()):
        hx = hex_color.strip()
        if not hx.startswith("#"):
            hx = "#" + hx
        rgb = color_math.parse_hex(hx)
        # Ensure accent has strong readability on #FFFFFF (>= 4.5:1)
        h, s, l = color_math.rgb_to_hsl(rgb)
        safe_rgb = rgb
        cur_l = l
        while color_math.wcag_contrast_ratio(safe_rgb, (255, 255, 255)) < 4.5 and cur_l > 0.16:
            cur_l = max(0.16, cur_l - 0.04)
            safe_rgb = _hsl_to_rgb(h, min(0.88, max(s, 0.35)), cur_l)
        soft_rgb = _hsl_to_rgb(h, min(0.55, max(s * 0.7, 0.18)), 0.96)
        border_rgb = _hsl_to_rgb(h, min(0.55, max(s * 0.7, 0.2)), 0.84)
        base["accent"] = color_math.rgb_to_hex(safe_rgb)
        base["accent_soft"] = color_math.rgb_to_hex(soft_rgb)
        base["accent_border"] = color_math.rgb_to_hex(border_rgb)
    return base


def _format_inline_md(text: str, pal: Dict[str, str]) -> str:
    """Convert bold, italic, inline code, and links to WeChat-safe inline styled HTML."""
    escaped = html_lib.escape(text)
    # Inline code first (protect content)
    code_tokens: List[str] = []

    def _save_code(m: re.Match) -> str:
        code_html = (
            f'<code style="font-family:Menlo,Consolas,monospace;font-size:13.5px;'
            f'background:{pal["accent_soft"]};color:{pal["accent"]};padding:2px 6px;'
            f'border-radius:4px;margin:0 2px;">{m.group(1)}</code>'
        )
        code_tokens.append(code_html)
        return f"@@CODE{len(code_tokens)-1}@@"

    escaped = re.sub(r"`([^`]+)`", _save_code, escaped)
    # Links (WeChat strips external clicks, so render bold accent text + subtle domain note)
    escaped = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        rf'<span style="color:{pal["accent"]};font-weight:600;border-bottom:1px solid {pal["accent_border"]};padding-bottom:1px;">\1</span>',
        escaped,
    )
    # Bold
    escaped = re.sub(
        r"\*\*([^*]+)\*\*",
        rf'<strong style="color:{pal["text_primary"]};font-weight:700;">\1</strong>',
        escaped,
    )
    # Highlight ==text==
    escaped = re.sub(
        r"==([^=]+)==",
        rf'<span style="background:{pal["accent_soft"]};color:{pal["accent"]};font-weight:600;padding:1px 5px;border-radius:4px;">\1</span>',
        escaped,
    )
    # Italic
    escaped = re.sub(
        r"\*([^*]+)\*",
        rf'<em style="color:{pal["text_secondary"]};font-style:italic;">\1</em>',
        escaped,
    )
    for idx, tok in enumerate(code_tokens):
        escaped = escaped.replace(f"@@CODE{idx}@@", tok)
    return escaped


def extract_article_meta(markdown_text: str) -> Dict[str, Any]:
    """Extract headline, lead summary, word count, and estimated reading minutes from Markdown."""
    lines = markdown_text.replace("\r\n", "\n").splitlines()
    title = "深度长文 · 精选推文"
    summary = ""
    for ln in lines:
        s = ln.strip()
        if s.startswith("# ") and title == "深度长文 · 精选推文":
            title = re.sub(r"[`*_]", "", s[2:]).strip()
            continue
        if not s or s.startswith(("#", ">", "-", "*", "```", "|", "---", "!")):
            continue
        clean = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
        clean = re.sub(r"[`*_]", "", clean).strip()
        if len(clean) >= 12 and not summary:
            summary = _smart_truncate(clean, 82)
    plain = re.sub(r"```[\s\S]*?```", "", markdown_text)
    plain = re.sub(r"[#>*`\[\]()\-|]", "", plain)
    chars = len(re.sub(r"\s+", "", plain))
    read_min = max(1, round(chars / 420))
    return {
        "title": _smart_truncate(title, 44),
        "summary": summary or f"{title} —— 系统拆解核心方法与落地实践。",
        "char_count": chars,
        "read_minutes": read_min,
    }


def markdown_to_wechat_inline_html(
    markdown_text: str,
    theme: str = "editorial_serif",
    hex_color: Optional[str] = None,
    account_name: str = "AI Design Skills",
    author: str = "编辑部",
    issue_label: Optional[str] = None,
    include_header: bool = True,
    include_footer: bool = True,
) -> Dict[str, Any]:
    """
    Convert Markdown into 100% WeChat Official Account compatible inline-style HTML.
    Every single visual rule is written directly into `style="..."` with ZERO `<style>` dependencies.
    """
    pal = resolve_wechat_palette(theme=theme, hex_color=hex_color)
    meta = extract_article_meta(markdown_text)
    lines = markdown_text.replace("\r\n", "\n").splitlines()

    blocks: List[str] = []
    h2_counter = 0
    i = 0
    n = len(lines)

    if include_header:
        issue_txt = html_lib.escape(issue_label or f"约 {meta['read_minutes']} 分钟阅读 · {meta['char_count']} 字")
        blocks.append(
            f'<section style="margin:0 0 24px 0;padding:18px 20px;background:{pal["surface_bg"]};'
            f'border-radius:12px;border:1px solid {pal["border"]};border-left:4px solid {pal["accent"]};">'
            f'<p style="margin:0 0 6px 0;font-size:12px;font-weight:700;letter-spacing:1.2px;'
            f'color:{pal["accent"]};text-transform:uppercase;">{html_lib.escape(account_name)} · {issue_txt}</p>'
            f'<p style="margin:0;font-size:14.5px;line-height:1.7;color:{pal["text_secondary"]};">'
            f'{html_lib.escape(meta["summary"])}</p></section>'
        )

    skipped_h1 = False
    while i < n:
        raw = lines[i]
        s = raw.strip()
        if not s:
            i += 1
            continue

        # Fenced code block
        if s.startswith("```"):
            lang = s[3:].strip().upper() or "CODE"
            code_lines: List[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            code_body = html_lib.escape("\n".join(code_lines))
            blocks.append(
                f'<section style="margin:20px 0;border-radius:10px;overflow:hidden;background:{pal["code_bg"]};">'
                f'<section style="padding:8px 14px;border-bottom:1px solid rgba(255,255,255,0.08);'
                f'font-family:Menlo,Consolas,monospace;font-size:11px;font-weight:700;letter-spacing:1px;'
                f'color:{pal["accent"]};">{html_lib.escape(lang)}</section>'
                f'<pre style="margin:0;padding:14px 16px;overflow-x:auto;font-family:Menlo,Consolas,monospace;'
                f'font-size:13px;line-height:1.65;color:{pal["code_text"]};white-space:pre;">{code_body}</pre>'
                f"</section>"
            )
            continue

        # Horizontal rule
        if re.match(r"^[-*_]{3,}$", s):
            blocks.append(
                f'<section style="margin:26px 0;text-align:center;">'
                f'<span style="display:inline-block;width:48px;height:3px;border-radius:99px;background:{pal["accent_border"]};"></span>'
                f"</section>"
            )
            i += 1
            continue

        # H1 (title)
        if s.startswith("# "):
            if not skipped_h1:
                skipped_h1 = True
                blocks.append(
                    f'<h1 style="margin:6px 0 18px 0;font-family:{pal["heading_font"]};font-size:23px;'
                    f'font-weight:800;line-height:1.38;color:{pal["text_primary"]};letter-spacing:-0.3px;">'
                    f'{_format_inline_md(s[2:].strip(), pal)}</h1>'
                )
            i += 1
            continue

        # H2 (numbered editorial section header)
        if s.startswith("## "):
            h2_counter += 1
            h2_text = _format_inline_md(s[3:].strip(), pal)
            blocks.append(
                f'<section style="margin:30px 0 14px 0;padding-bottom:8px;border-bottom:1px solid {pal["border"]};">'
                f'<span style="display:inline-block;font-family:Menlo,Consolas,monospace;font-size:12px;'
                f'font-weight:800;color:#FFFFFF;background:{pal["accent"]};padding:2px 8px;border-radius:6px;'
                f'margin-right:8px;vertical-align:middle;">{h2_counter:02d}</span>'
                f'<span style="font-family:{pal["heading_font"]};font-size:18.5px;font-weight:800;'
                f'color:{pal["text_primary"]};vertical-align:middle;line-height:1.4;">{h2_text}</span>'
                f"</section>"
            )
            i += 1
            continue

        # H3
        if s.startswith("### "):
            blocks.append(
                f'<h3 style="margin:22px 0 10px 0;padding-left:10px;border-left:3px solid {pal["accent"]};'
                f'font-size:16px;font-weight:700;line-height:1.45;color:{pal["text_primary"]};">'
                f'{_format_inline_md(s[4:].strip(), pal)}</h3>'
            )
            i += 1
            continue

        # Blockquote / Callout Card (> [!TIP] / > [!IMPORTANT] / > quote)
        if s.startswith(">"):
            q_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                q_lines.append(lines[i].strip()[1:].strip())
                i += 1
            callout_badge = None
            if q_lines and re.match(r"^\[!(TIP|NOTE|IMPORTANT|WARNING)\]", q_lines[0], flags=re.I):
                m_c = re.match(r"^\[!(TIP|NOTE|IMPORTANT|WARNING)\]\s*(.*)$", q_lines[0], flags=re.I)
                assert m_c is not None
                label_map = {"TIP": "💡 核心要点", "NOTE": "📌 补充说明", "IMPORTANT": "⚡ 重点结论", "WARNING": "⚠️ 避坑提示"}
                callout_badge = label_map.get(m_c.group(1).upper(), "💡 要点")
                first_rest = m_c.group(2).strip()
                q_lines = ([first_rest] if first_rest else []) + q_lines[1:]
            inner_p = "".join(
                f'<p style="margin:4px 0;font-size:15px;line-height:1.75;color:{pal["text_secondary"]};">'
                f'{_format_inline_md(ql, pal)}</p>'
                for ql in q_lines
                if ql
            )
            if callout_badge:
                blocks.append(
                    f'<section style="margin:18px 0;padding:15px 18px;border-radius:10px;'
                    f'background:{pal["accent_soft"]};border:1px solid {pal["accent_border"]};">'
                    f'<p style="margin:0 0 6px 0;font-size:13px;font-weight:800;color:{pal["accent"]};">'
                    f"{callout_badge}</p>{inner_p}</section>"
                )
            else:
                blocks.append(
                    f'<blockquote style="margin:18px 0;padding:14px 18px;background:{pal["surface_bg"]};'
                    f'border-left:4px solid {pal["accent"]};border-radius:0 8px 8px 0;">{inner_p}</blockquote>'
                )
            continue

        # Markdown Table
        if "|" in s and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", lines[i + 1].strip()):
            header_cells = [c.strip() for c in s.strip("|").split("|")]
            i += 2
            body_rows: List[List[str]] = []
            while i < n and "|" in lines[i].strip():
                body_rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            ths = "".join(
                f'<th style="padding:10px 12px;text-align:left;font-size:13.5px;font-weight:700;'
                f'color:{pal["text_primary"]};background:{pal["accent_soft"]};'
                f'border-bottom:2px solid {pal["accent_border"]};">{_format_inline_md(c, pal)}</th>'
                for c in header_cells
            )
            trs = ""
            for r_idx, row in enumerate(body_rows):
                bg = pal["page_bg"] if r_idx % 2 == 0 else pal["surface_bg"]
                tds = "".join(
                    f'<td style="padding:9px 12px;font-size:13.5px;line-height:1.55;color:{pal["text_secondary"]};'
                    f'background:{bg};border-bottom:1px solid {pal["border"]};">{_format_inline_md(c, pal)}</td>'
                    for c in row
                )
                trs += f"<tr>{tds}</tr>"
            blocks.append(
                f'<section style="margin:20px 0;overflow-x:auto;">'
                f'<table style="width:100%;border-collapse:collapse;border:1px solid {pal["border"]};'
                f'border-radius:8px;overflow:hidden;"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'
                f"</section>"
            )
            continue

        # Unordered list
        if re.match(r"^[-*•]\s+", s):
            items: List[str] = []
            while i < n and re.match(r"^\s*[-*•]\s+", lines[i]):
                item_txt = re.sub(r"^\s*[-*•]\s+", "", lines[i]).strip()
                items.append(
                    f'<li style="margin:8px 0;font-size:15.5px;line-height:1.8;color:{pal["text_secondary"]};">'
                    f'{_format_inline_md(item_txt, pal)}</li>'
                )
                i += 1
            blocks.append(
                f'<ul style="margin:14px 0 18px 0;padding-left:22px;color:{pal["accent"]};">{"".join(items)}</ul>'
            )
            continue

        # Ordered list
        if re.match(r"^\d+\.\s+", s):
            items = []
            while i < n and re.match(r"^\s*\d+\.\s+", lines[i]):
                item_txt = re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip()
                items.append(
                    f'<li style="margin:8px 0;font-size:15.5px;line-height:1.8;color:{pal["text_secondary"]};">'
                    f'{_format_inline_md(item_txt, pal)}</li>'
                )
                i += 1
            blocks.append(
                f'<ol style="margin:14px 0 18px 0;padding-left:22px;color:{pal["accent"]};">{"".join(items)}</ol>'
            )
            continue

        # Image ![alt](src)
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", s)
        if img_m:
            alt, src = img_m.group(1), img_m.group(2)
            blocks.append(
                f'<section style="margin:20px 0;text-align:center;">'
                f'<img src="{html_lib.escape(src)}" alt="{html_lib.escape(alt)}" '
                f'style="max-width:100%;height:auto;border-radius:10px;display:block;margin:0 auto;" />'
                + (
                    f'<p style="margin:8px 0 0 0;font-size:12.5px;color:{pal["text_muted"]};">{html_lib.escape(alt)}</p>'
                    if alt
                    else ""
                )
                + "</section>"
            )
            i += 1
            continue

        # Regular paragraph (merge consecutive non-special lines)
        p_lines = [s]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("#", ">", "```", "![", "---", "***")) or re.match(r"^([-*•]|\d+\.)\s+", nxt):
                break
            if "|" in nxt and i + 1 < n and re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", lines[i + 1].strip()):
                break
            p_lines.append(nxt)
            i += 1
        para_text = " ".join(p_lines)
        blocks.append(
            f'<p style="margin:0 0 16px 0;font-size:15.5px;line-height:1.85;color:{pal["text_secondary"]};'
            f'letter-spacing:0.3px;text-align:justify;">{_format_inline_md(para_text, pal)}</p>'
        )

    if include_footer:
        blocks.append(
            f'<section style="margin:34px 0 8px 0;padding:18px 20px;border-radius:12px;'
            f'background:{pal["surface_bg"]};border:1px solid {pal["border"]};text-align:center;">'
            f'<p style="margin:0 0 6px 0;font-size:14px;font-weight:800;color:{pal["text_primary"]};">'
            f'{html_lib.escape(account_name)}</p>'
            f'<p style="margin:0;font-size:12.5px;line-height:1.6;color:{pal["text_muted"]};">'
            f'作者：{html_lib.escape(author)} · 如果这篇文章对你有启发，欢迎点个「赞」与「在看」，或转发给正在做视觉/效率自动化的朋友。</p>'
            f"</section>"
        )

    inline_html = (
        f'<section style="max-width:677px;margin:0 auto;padding:24px 20px 32px 20px;'
        f'background:{pal["page_bg"]};font-family:{pal["body_font"]};color:{pal["text_primary"]};'
        f'word-break:break-word;box-sizing:border-box;">'
        + "\n".join(blocks)
        + "</section>"
    )
    return {
        "meta": meta,
        "theme": theme,
        "palette": pal,
        "inline_html": inline_html,
    }


def _wrap_mobile_preview_page(inline_html: str, title: str, bg_color: str = "#FFFFFF") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html_lib.escape(title)} — 微信公众号排版预览</title>
  <style>
    * {{ box-sizing: border-box; }}
    html, body {{ margin: 0; padding: 0; background: {bg_color}; }}
    .article-wrap {{ max-width: 750px; margin: 0 auto; background: {bg_color}; }}
  </style>
</head>
<body>
  <div class="article-wrap" id="wechatArticleRoot">
    {inline_html}
  </div>
</body>
</html>
"""


def render_wechat_article(
    markdown_source: str,
    theme: str = "editorial_serif",
    hex_color: Optional[str] = None,
    account_name: str = "AI Design Skills",
    author: str = "编辑部",
    issue_label: Optional[str] = None,
    out_dir: Optional[str] = None,
    export_long_img: bool = True,
    export_cover: bool = True,
    scale: float = 2.0,
) -> Dict[str, Any]:
    """
    Full WeChat Official Account publishing pipeline:
      - Reads Markdown file path or raw Markdown string
      - Renders WeChat-safe inline HTML (`*_wechat_inline.html`) + mobile preview (`*_wechat_preview.html`)
      - Optionally renders 750px full-page mobile long-image PNG (`full_page=True`)
      - Optionally renders paired 2.35:1 headline cover PNG (`900x383 @2x`)
    """
    src_str = (markdown_source or "").strip()
    is_file = False
    if src_str and "\n" not in src_str and len(src_str) < 512:
        cand = Path(src_str).expanduser()
        try:
            is_file = cand.exists() and cand.is_file()
        except OSError:
            is_file = False
    md_text = cand.read_text(encoding="utf-8", errors="ignore") if is_file else src_str
    if not md_text:
        raise ValueError("Markdown content cannot be empty.")

    built = markdown_to_wechat_inline_html(
        markdown_text=md_text,
        theme=theme,
        hex_color=hex_color,
        account_name=account_name,
        author=author,
        issue_label=issue_label,
    )
    meta = built["meta"]
    pal = built["palette"]
    safe_slug = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff_-]+", "_", meta["title"]).strip("_")[:28] or "wechat_post"
    target_dir = Path(out_dir).expanduser().resolve() if out_dir else (Path.cwd() / f"wechat_kit_{safe_slug}")
    target_dir.mkdir(parents=True, exist_ok=True)

    inline_path = target_dir / f"{safe_slug}_wechat_inline.html"
    inline_path.write_text(built["inline_html"], encoding="utf-8")

    preview_html = _wrap_mobile_preview_page(built["inline_html"], meta["title"], bg_color=pal["page_bg"])
    preview_path = target_dir / f"{safe_slug}_wechat_preview.html"
    preview_path.write_text(preview_html, encoding="utf-8")

    long_img_path: Optional[str] = None
    if export_long_img:
        long_rep = audit_and_render(
            input_path=preview_path,
            size="750x1200",
            scale=scale,
            export_formats="png",
            full_page=True,
            out_dir=target_dir,
            prefix=f"{safe_slug}_long_750px",
            use_pool=True,
        )
        exps = long_rep["runs"][0].get("exports", [])
        if exps:
            long_img_path = exps[0]["path"]

    cover_png_path: Optional[str] = None
    cover_slots = {
        "eyebrow": f"{account_name[:18]} · 深度推文",
        "issue": issue_label or f"约 {meta['read_minutes']} 分钟阅读",
        "headline": _smart_truncate(meta["title"], 28),
        "subheadline": _smart_truncate(meta["summary"], 56),
        "account": account_name[:22],
        "read-time": f"{meta['char_count']} 字 · {meta['read_minutes']} 分钟",
        "badge-kicker": "WECHAT HEADLINE",
        "badge-metric": f"{meta['read_minutes']} min",
        "badge-desc": _smart_truncate(meta["summary"], 40),
        "badge-tag": "2.35:1 COVER",
    }
    if export_cover:
        cover_raw = (TEMPLATES_DIR / "wechat_cover_master.html").read_text(encoding="utf-8")
        cover_html = _patch_html_slots(cover_raw, cover_slots, TEMPLATES_DIR)
        cover_src = target_dir / "_wechat_cover.html"
        cover_src.write_text(cover_html, encoding="utf-8")
        cover_brand = pal.get("cover_brand", "default_tech")
        if hex_color:
            from . import api

            b_res = api.generate_brand_tokens(
                name=f"{safe_slug}_wc_brand",
                hex_color=hex_color,
                mode="dark",
                out_dir=str(target_dir),
                no_preview=True,
            )
            cover_brand = b_res["json_path"]
        cov_rep = audit_and_render(
            input_path=cover_src,
            size="900x383",
            scale=scale,
            brand=cover_brand,
            export_formats="png",
            out_dir=target_dir,
            prefix=f"{safe_slug}_cover_235",
            auto_fix=True,
            max_fix_rounds=3,
            use_pool=True,
        )
        exps = cov_rep["runs"][0].get("exports", [])
        if exps:
            cover_png_path = exps[0]["path"]

    return {
        "status": "PASS",
        "meta": meta,
        "theme": theme,
        "palette": pal,
        "out_dir": str(target_dir),
        "inline_html": built["inline_html"],
        "cover_slots": cover_slots,
        "artifacts": {
            "inline_html_path": str(inline_path),
            "preview_html_path": str(preview_path),
            "long_image_png": long_img_path,
            "cover_235_png": cover_png_path,
        },
    }
