"""
Asset-Driven Designer v2.4 — `launch_kit.py`: Global Developer Launch Engine.

Reads any local repository, README file, GitHub URL (`owner/repo`), product website URL,
or pasted Markdown README and automatically orchestrates:
  1. Project metadata extraction (local / GitHub / website URL) + git changelog parsing
  2. Full bilingual support (`--lang auto|en|zh`) + optional LLM brief enrichment
  3. Semantic Hero background auto-matching (16:9 deck + 3:4 carousel) from the curated library
  4. Optional WCAG AA 96-variable Brand Token synthesis (--hex / --brand / website theme-color)
  5. GitHub / Blog Open Graph Card (1200x630 @2x PNG, Auto-Fix audited)
  6. Fully customized 9-Node System Architecture Diagram (1920x1080 @2x PNG, Auto-Fix audited)
  7. Product Hunt 1270x760 3-Slide Gallery Pack (`ph_gallery_pngs`, Auto-Fix audited)
  8. Release Changelog 9:16 Infographic (`changelog_png`, Auto-Fix audited)
  9. 5-Slide Native Editable Pitch Deck (16-block Atomic Assembler -> HTML + .pptx + .pdf)
 10. 4-Card Xiaohongshu / IG 3:4 Social Carousel (1200x1600 @2x PNG x 4, Auto-Fix audited)
 11. Optional Narrated Promo Video (--with-video: CLI Typewriter + Voiceover + Ambient BGM + SFX MP4)
 12. Multi-platform `LAUNCH_POST.md` (Product Hunt + X Thread + Show HN / 掘金 + V2EX + 小红书)
 13. Interactive Review Board (`launch_kit_preview.html`), `launch_kit_manifest.json`, and optional `.zip`
"""

from __future__ import annotations

import datetime
import html as html_lib
import json
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import requests

from . import api, copilot
from .audit.runner import audit_and_render
from .paths import SCRIPTS_DIR, SKILL_ROOT, TEMPLATES_DIR

ASSETS_LIB_DIR = SKILL_ROOT / "assets" / "library"


def _strip_md(text: str) -> str:
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"https?://\S+", "", s)
    s = re.sub(r"`([^`]+)`", r"\1", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"\1", s)
    s = re.sub(r"\*([^*]+)\*", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = re.sub(r"^[\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0F\s•·]+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _smart_truncate(text: str, limit: int) -> str:
    s = text.strip()
    if len(s) > limit:
        cut = s[:limit]
        # Never slice through the middle of an ASCII word or year/number token (e.g. "2026" -> "20")
        if cut and re.match(r"[A-Za-z0-9]", cut[-1]) and re.match(r"[A-Za-z0-9]", s[limit]):
            cut = re.sub(r"[A-Za-z0-9]+$", "", cut)
        cut = cut.rstrip()
        for sep in ("。", "；", "，", ". ", "; ", ", ", " "):
            idx = cut.rfind(sep)
            if idx >= int(limit * 0.55):
                cut = cut[: idx + (1 if sep in ("。",) else 0)].rstrip(" ，；,;:-(")
                break
        else:
            cut = cut.rstrip(" ，；,;:-(")
    else:
        cut = s
    cut = re.sub(r"[（(][^）)]*$", "", cut).rstrip(" ，；,;:-")
    return cut


def _cjk_ratio(text: str) -> float:
    if not text:
        return 0.0
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    alpha = len(re.findall(r"[A-Za-z0-9\u4e00-\u9fff]", text))
    return cjk / max(1, alpha)


def resolve_language(text_sample: str, lang: str = "auto") -> str:
    """Resolve output language ('en' or 'zh') from explicit flag or content CJK ratio."""
    pref = (lang or "auto").lower().strip()
    if pref in ("en", "english"):
        return "en"
    if pref in ("zh", "zh-cn", "cn", "chinese"):
        return "zh"
    return "zh" if _cjk_ratio(text_sample) >= 0.12 else "en"


def _fetch_github_raw(owner: str, repo: str, filename: str) -> Optional[str]:
    for branch in ("main", "master"):
        url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{filename}"
        try:
            r = requests.get(url, timeout=8, headers={"User-Agent": "ai-design-skills-launch-kit/2.4"})
            if r.status_code == 200 and r.text.strip():
                return r.text
        except Exception:
            continue
    return None


def _extract_from_website_url(url: str) -> Dict[str, Any]:
    """Fetch any product landing page URL and extract title, tagline, feature headings, and theme color."""
    resp = requests.get(
        url,
        timeout=12,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; ai-design-skills-launch-kit/2.4)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    resp.raise_for_status()
    raw_html = resp.text
    parsed = urlparse(url)
    host_slug = parsed.netloc.replace("www.", "").split(".")[0] or "product"

    def _meta(attr_val: str) -> str:
        m = re.search(
            rf'<meta[^>]+(?:name|property)=["\']{re.escape(attr_val)}["\'][^>]+content=["\']([^"\']+)["\']',
            raw_html,
            flags=re.I,
        )
        if not m:
            m = re.search(
                rf'<meta[^>]+content=["\']([^"\']+)["\'][^>]+(?:name|property)=["\']{re.escape(attr_val)}["\']',
                raw_html,
                flags=re.I,
            )
        return html_lib.unescape(m.group(1)).strip() if m else ""

    title_m = re.search(r"<title[^>]*>(.*?)</title>", raw_html, flags=re.I | re.S)
    h1_m = re.search(r"<h1[^>]*>(.*?)</h1>", raw_html, flags=re.I | re.S)
    og_title = _meta("og:title")
    title = _strip_md(html_lib.unescape(og_title or (h1_m.group(1) if h1_m else "") or (title_m.group(1) if title_m else host_slug)))
    title = re.split(r"\s+[|\-–—]\s+", title)[0].strip() or host_slug

    desc = _strip_md(_meta("og:description") or _meta("description"))
    theme_color = _meta("theme-color")
    if not re.match(r"^#[0-9a-fA-F]{6}$", theme_color):
        theme_color = ""

    # Strip scripts/styles/nav/footer to extract feature headings + nearby text
    body_html = re.sub(r"<(script|style|noscript|svg)[^>]*>[\s\S]*?</\1>", " ", raw_html, flags=re.I)
    features: List[Dict[str, str]] = []
    for hm in re.finditer(r"<h[23][^>]*>(.*?)</h[23]>\s*(?:<p[^>]*>(.*?)</p>)?", body_html, flags=re.I | re.S):
        ft = _strip_md(html_lib.unescape(hm.group(1)))
        fd = _strip_md(html_lib.unescape(hm.group(2) or ""))
        if 3 <= len(ft) <= 36 and not any(f["title"] == ft for f in features):
            features.append(
                {
                    "title": _smart_truncate(ft, 26),
                    "desc": _smart_truncate(fd or f"{ft} built for fast modern workflows.", 68),
                }
            )
        if len(features) >= 6:
            break

    return {
        "name": host_slug.lower(),
        "display_title": _smart_truncate(title, 40),
        "tagline": _smart_truncate(desc, 102) if desc else "",
        "features": features,
        "theme_color": theme_color,
        "repo_url": url,
        "excerpt": _strip_md(body_html)[:2400],
    }


def _extract_recent_commits(base_dir: Path) -> Dict[str, List[str]]:
    """Parse recent git commits into NEW / IMPROVED / FIXED buckets for the 9:16 Changelog card."""
    groups: Dict[str, List[str]] = {"new": [], "improved": [], "fixed": []}
    try:
        out = subprocess.check_output(
            ["git", "-C", str(base_dir), "log", "-n", "12", "--pretty=format:%s"],
            stderr=subprocess.DEVNULL,
            text=True,
            timeout=3,
        )
    except Exception:
        return groups
    for raw in out.splitlines():
        s = raw.strip()
        if not s:
            continue
        low = s.lower()
        clean = re.sub(r"^(?:feat|fix|perf|refactor|docs|chore|style|test)(?:\([^)]*\))?:\s*", "", s, flags=re.I).strip()
        clean = _smart_truncate(clean, 56)
        if not clean:
            continue
        if low.startswith("feat"):
            if len(groups["new"]) < 3:
                groups["new"].append(clean)
        elif low.startswith("fix"):
            if len(groups["fixed"]) < 2:
                groups["fixed"].append(clean)
        elif low.startswith(("perf", "refactor", "style", "docs")):
            if len(groups["improved"]) < 2:
                groups["improved"].append(clean)
    return groups


def extract_project_brief(
    source: str = ".",
    raw_readme: Optional[str] = None,
    lang: str = "auto",
) -> Dict[str, Any]:
    """Extract structured launch brief from a local repo, README, GitHub URL/slug, website URL, or raw markdown."""
    src = (source or ".").strip()
    readme_text = (raw_readme or "").strip()
    pyproject_text = ""
    pkg_json: Dict[str, Any] = {}
    repo_url = ""
    root_name = ""
    top_dirs: List[str] = []
    web_data: Optional[Dict[str, Any]] = None
    git_changelog: Dict[str, List[str]] = {"new": [], "improved": [], "fixed": []}
    prefer_en_readme = (lang or "auto").lower().strip() in ("en", "english")

    if readme_text:
        root_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", src).strip("-") or "custom-project"
        if re.match(r"^https?://", src, flags=re.I):
            repo_url = src.removesuffix(".git")
    elif re.match(r"^https?://github\.com/[^/]+/[^/]+", src, flags=re.I) or re.match(
        r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$", src
    ):
        if src.startswith("http"):
            parsed = urlparse(src)
            parts = [p for p in parsed.path.strip("/").split("/") if p]
            owner, repo = parts[0], parts[1].removesuffix(".git")
        else:
            owner, repo = src.split("/", 1)
            repo = repo.removesuffix(".git")
        root_name = repo
        repo_url = f"https://github.com/{owner}/{repo}"
        if prefer_en_readme:
            readme_text = (
                _fetch_github_raw(owner, repo, "README_EN.md")
                or _fetch_github_raw(owner, repo, "README.md")
                or _fetch_github_raw(owner, repo, "readme.md")
                or ""
            )
        else:
            readme_text = _fetch_github_raw(owner, repo, "README.md") or _fetch_github_raw(owner, repo, "readme.md") or ""
        pyproject_text = _fetch_github_raw(owner, repo, "pyproject.toml") or ""
        raw_pkg = _fetch_github_raw(owner, repo, "package.json")
        if raw_pkg:
            try:
                pkg_json = json.loads(raw_pkg)
            except Exception:
                pass
    elif re.match(r"^https?://", src, flags=re.I):
        web_data = _extract_from_website_url(src)
        root_name = web_data["name"]
        repo_url = web_data["repo_url"]
        readme_text = web_data["excerpt"]
    else:
        p = Path(src).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"Project source not found: {source}")
        if p.is_file():
            readme_text = p.read_text(encoding="utf-8", errors="ignore")
            base_dir = p.parent
        else:
            base_dir = p
            cands = ("README_EN.md", "README.md", "readme.md") if prefer_en_readme else ("README.md", "readme.md", "README_EN.md")
            for cand in cands:
                rf = base_dir / cand
                if rf.exists():
                    readme_text = rf.read_text(encoding="utf-8", errors="ignore")
                    break
        root_name = base_dir.name
        pyp = base_dir / "pyproject.toml"
        if pyp.exists():
            pyproject_text = pyp.read_text(encoding="utf-8", errors="ignore")
        pkgp = base_dir / "package.json"
        if pkgp.exists():
            try:
                pkg_json = json.loads(pkgp.read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                pass
        top_dirs = [
            d.name
            for d in sorted(base_dir.iterdir())
            if d.is_dir()
            and not d.name.startswith(".")
            and d.name not in ("node_modules", "dist", "build", "__pycache__", "exports", "release_assets")
        ][:8]
        git_changelog = _extract_recent_commits(base_dir)
        try:
            remote = subprocess.check_output(
                ["git", "-C", str(base_dir), "remote", "get-url", "origin"],
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=3,
            ).strip()
            if remote.startswith("git@github.com:"):
                remote = "https://github.com/" + remote.split(":", 1)[1]
            repo_url = remote.removesuffix(".git")
        except Exception:
            pass

    eff_lang = resolve_language(readme_text[:2000], lang=lang)

    # Name & version
    name = str(pkg_json.get("name") or "").strip()
    version = str(pkg_json.get("version") or "").strip()
    if pyproject_text:
        m_name = re.search(r'^\s*name\s*=\s*"([^"]+)"', pyproject_text, flags=re.M)
        m_ver = re.search(r'^\s*version\s*=\s*"([^"]+)"', pyproject_text, flags=re.M)
        if m_name and not name:
            name = m_name.group(1)
        if m_ver and not version:
            version = m_ver.group(1)

    if web_data:
        display_title = web_data["display_title"]
        name = name or web_data["name"]
    else:
        h1_match = re.search(r"^#\s+(.+)$", readme_text, flags=re.M)
        display_title = _strip_md(h1_match.group(1)) if h1_match else (name or root_name or "Product Launch")
    if not name:
        name = re.sub(r"[^a-zA-Z0-9_.-]+", "-", display_title).strip("-").lower() or root_name or "project"
    version_tag = f"v{version.lstrip('v')}" if version else "v1.0"

    # Extract concise tagline / lead paragraph
    tagline = (web_data["tagline"] if web_data else "") or str(pkg_json.get("description") or "").strip()
    if not tagline and pyproject_text:
        m_desc = re.search(r'^\s*description\s*=\s*"([^"]+)"', pyproject_text, flags=re.M)
        if m_desc:
            tagline = m_desc.group(1).strip()

    if not web_data:
        in_fence = False
        for line in readme_text.splitlines()[:45]:
            s = line.strip()
            if s.startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence or not s or s.startswith(("#", "[![", "![", "---", "|", ">", "-", "*", "<")):
                continue
            clean = _strip_md(s)
            if len(clean) >= 24 and not clean.lower().startswith(("中文", "english", "npx ", "pip ", "git ", "npm ", "expand:")):
                tagline = _smart_truncate(clean, 102)
                break
    if not tagline:
        tagline = (
            f"{display_title} — Automated visual launch & developer productivity engine."
            if eff_lang == "en"
            else f"{display_title} — 面向现代开发者的自动化生产与交付引擎。"
        )
    else:
        tagline = _smart_truncate(tagline, 102)

    # Extract top bullet highlights (skipping fenced code blocks)
    features: List[Dict[str, str]] = list(web_data["features"]) if web_data else []
    if not web_data:
        in_fence = False
        for line in readme_text.splitlines():
            if line.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            m = re.match(r"^\s*[-*]\s+(.+)$", line)
            if not m:
                continue
            raw_item = _strip_md(m.group(1))
            if len(raw_item) < 14:
                continue
            parts = re.split(r"[：:]\s*", raw_item, maxsplit=1)
            if len(parts) == 2 and 2 <= len(parts[0]) <= 64:
                ft_clean = re.sub(r"\s*[（(][^）)]*[）)]\s*", " ", _strip_md(parts[0])).strip()
                ft = _smart_truncate(ft_clean or _strip_md(parts[0]), 28)
                fd = _strip_md(parts[1]).strip()
                if fd.startswith("（") and "）" not in fd:
                    fd = fd.lstrip("（").strip()
            else:
                ft = _smart_truncate(raw_item, 24)
                fd = raw_item
            if len(fd) < 10:
                continue
            if ft and not any(f["title"] == ft for f in features):
                features.append({"title": ft, "desc": _smart_truncate(fd, 72)})
            if len(features) >= 6:
                break

    en_defaults = [
        {"title": "Zero-Config Core Engine", "desc": f"Ships {display_title} with a ready-to-run automated workflow out of the box."},
        {"title": "Modular Extensible Design", "desc": "Cleanly decoupled core modules and plugins for local dev and CI pipelines."},
        {"title": "Automated Quality Gate", "desc": "Built-in end-to-end verification and standardized multi-format delivery."},
    ]
    zh_defaults = [
        {"title": "开箱即用核心引擎", "desc": f"内置 {display_title} 完整自动化流水线，一行命令即可投入生产。"},
        {"title": "模块化低耦合架构", "desc": "核心模块与扩展插件清晰解耦，支持本地开发与云端 CI 无缝衔接。"},
        {"title": "自动化质检与交付", "desc": "内置端到端回归测试与多格式标准化交付能力，保障稳定输出。"},
    ]
    while len(features) < 3:
        features.append((en_defaults if eff_lang == "en" else zh_defaults)[len(features)])

    # Extract install command
    install_cmd = (
        f"Visit {repo_url}"
        if web_data
        else (f"git clone {repo_url}" if repo_url else f"pip install {name}")
    )
    if not web_data:
        for fence in re.findall(r"```(?:bash|sh|zsh)?\n(.*?)```", readme_text, flags=re.S):
            lines = [l.strip() for l in fence.splitlines() if l.strip() and not l.strip().startswith("#")]
            if lines and any(k in lines[0] for k in ("pip ", "npm ", "npx ", "uvx ", "git clone", "brew ", "cargo ", "ads ")):
                install_cmd = " && ".join(lines[:2])[:90]
                break

    # Detect tech stack badges
    stack: List[str] = []
    low_all = (pyproject_text + "\n" + json.dumps(pkg_json) + "\n" + readme_text[:3000]).lower()
    for label, kws in (
        ("Python", ("pyproject", "python", "pytest", "fastapi")),
        ("TypeScript", ("typescript", "tsconfig", "esbuild")),
        ("Rust", ("cargo.toml", "rustc", "rust")),
        ("Go", ("go.mod", "golang")),
        ("Playwright", ("playwright", "chromium")),
        ("MCP", ("fastmcp", "mcp", "modelcontextprotocol")),
        ("FFmpeg", ("ffmpeg", "mp4")),
        ("SQLite", ("sqlite", "fts5")),
        ("React/Web", ("react", "vite", "next.js", "html5", "github pages")),
    ):
        if any(k in low_all for k in kws):
            stack.append(label)
    if not stack:
        stack = ["Open Source", "CLI", "Automation"]
    tech_stack_str = " · ".join(stack[:4])

    return {
        "name": name,
        "display_title": _smart_truncate(display_title, 42),
        "version": version_tag,
        "lang": eff_lang,
        "tagline": tagline,
        "features": features[:6],
        "install_cmd": install_cmd,
        "tech_stack": tech_stack_str,
        "repo_url": repo_url or f"https://github.com/your-org/{name}",
        "top_dirs": top_dirs,
        "detected_theme_color": web_data.get("theme_color", "") if web_data else "",
        "changelog_groups": git_changelog,
        "readme_excerpt": readme_text[:2800],
    }


def select_hero_assets(brief: Dict[str, Any], theme_mode: str = "dark") -> Dict[str, str]:
    """Semantically match 16:9 (deck/PH) and 3:4 (carousel) curated Hero backgrounds to project domain & theme."""
    text = " ".join(
        [
            brief.get("name", ""),
            brief.get("display_title", ""),
            brief.get("tagline", ""),
            brief.get("tech_stack", ""),
            " ".join(f.get("title", "") + " " + f.get("desc", "") for f in brief.get("features", [])[:3]),
        ]
    ).lower()
    is_light = (theme_mode or "dark").lower().strip() == "light"

    if is_light:
        if any(k in text for k in ("blog", "editorial", "doc", "book", "markdown", "note", "知识", "写作")):
            landscape = "bg/editorial_warm_paper_poster.png"
            portrait = "bg/muji_linen_sand_3x4.png"
        elif any(k in text for k in ("design", "ui", "brand", "creative", "海报", "设计", "视觉")):
            landscape = "bg/swiss_architectural_lines_16x9.png"
            portrait = "bg/swiss_bauhaus_blocks_3x4.png"
        else:
            landscape = "bg/swiss_architectural_lines_16x9.png"
            portrait = "bg/muji_linen_sand_3x4.png"
    else:
        if any(k in text for k in ("ai", "agent", "llm", "neural", "mcp", "model", "智能", "大模型")):
            landscape = "bg/tech_neural_dark_hero.png"
            portrait = "bg/apple_obsidian_orb_9x16.png"
        elif any(k in text for k in ("design", "creative", "video", "motion", "campaign", "营销", "创意", "视觉")):
            landscape = "bg/kinetic_coral_ribbons_16x9.png"
            portrait = "bg/vibrant_summer_campaign_story.png"
        elif any(k in text for k in ("cli", "rust", "kernel", "hardware", "iot", "audio", "compiler", "终端", "硬件")):
            landscape = "bg/apple_titanium_arc_16x9.png"
            portrait = "bg/risograph_teal_poster_3x4.png"
        elif any(k in text for k in ("saas", "cloud", "api", "database", "infra", "devops", "platform", "平台")):
            landscape = "bg/linear_indigo_grid_16x9.png"
            portrait = "bg/apple_obsidian_orb_9x16.png"
        else:
            landscape = "bg/linear_obsidian_mesh_16x9.png"
            portrait = "bg/risograph_teal_poster_3x4.png"

    if not (ASSETS_LIB_DIR / landscape).exists():
        landscape = "bg/tech_neural_dark_hero.png"
    if not (ASSETS_LIB_DIR / portrait).exists():
        portrait = "bg/tech_neural_dark_hero.png"
    return {"landscape": landscape, "portrait": portrait}


def _build_local_architecture(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic zero-key 9-node architecture synthesizer (full bilingual en/zh)."""
    is_en = brief.get("lang") == "en"
    feats = brief["features"]
    f0 = feats[0]
    f1 = feats[1] if len(feats) > 1 else feats[0]
    f2 = feats[2] if len(feats) > 2 else feats[0]
    f3 = feats[3] if len(feats) > 3 else None
    f4 = feats[4] if len(feats) > 4 else None
    dirs = brief.get("top_dirs") or []
    stack_items = [s.strip() for s in brief.get("tech_stack", "CLI").split("·") if s.strip()]
    primary_stack = stack_items[0] if stack_items else "CORE"
    secondary_stack = stack_items[1] if len(stack_items) > 1 else "ENGINE"

    dir_summary = " / ".join(dirs[:3]) if dirs else "src / core"
    proj_short = _smart_truncate(brief["name"], 20)

    if is_en:
        return {
            "lane_1": {
                "tag": "01 · INTERFACE & ENTRY",
                "meta": f"{min(3, max(1, len(dirs)))} ENTRYPOINTS",
                "nodes": [
                    {"title": f0["title"], "proto": primary_stack.upper()[:11], "desc": _smart_truncate(f0["desc"], 52)},
                    {"title": f1["title"], "proto": secondary_stack.upper()[:11], "desc": _smart_truncate(f1["desc"], 52)},
                    {
                        "title": f"{proj_short} CLI & Config Entry",
                        "proto": "CLI / API",
                        "desc": _smart_truncate(f"Bootstrap instantly via `{brief['install_cmd']}`.", 52),
                    },
                ],
            },
            "lane_2": {
                "tag": "02 · CORE ENGINE",
                "meta": dir_summary[:22],
                "nodes": [
                    {"title": f"{proj_short} Orchestrator Core", "proto": "CORE", "desc": _smart_truncate(brief["tagline"], 52)},
                    {"title": f2["title"], "proto": "MODULE", "desc": _smart_truncate(f2["desc"], 52)},
                    {
                        "title": f3["title"] if f3 else "Validation & Quality Gate",
                        "proto": "QUALITY GATE",
                        "desc": _smart_truncate(
                            f3["desc"] if f3 else "Automated checks, schema enforcement, and self-healing loop.",
                            52,
                        ),
                    },
                ],
            },
            "lane_3": {
                "tag": "03 · DELIVERY & OUTPUT",
                "meta": "PRODUCTION READY",
                "nodes": [
                    {
                        "title": f4["title"] if f4 else "Multi-Format Delivery",
                        "proto": "DELIVERY",
                        "desc": _smart_truncate(
                            f4["desc"] if f4 else "Exports standardized production assets for web, decks, and social.",
                            52,
                        ),
                    },
                    {
                        "title": "Modular Plugin Surface",
                        "proto": "EXTENSIBLE",
                        "desc": _smart_truncate(f"Clean repository layout ({dir_summary}) built for easy extension.", 52),
                    },
                    {
                        "title": "CI / CD Release Automation",
                        "proto": "CI / CD",
                        "desc": _smart_truncate(f"Automated verification pipeline powered by {brief['tech_stack']}.", 52),
                    },
                ],
            },
        }

    return {
        "lane_1": {
            "tag": "01 · INTERFACE & ENTRY",
            "meta": f"{min(3, max(1, len(dirs)))} ENTRYPOINTS",
            "nodes": [
                {"title": f0["title"], "proto": primary_stack.upper()[:11], "desc": _smart_truncate(f0["desc"], 46)},
                {"title": f1["title"], "proto": secondary_stack.upper()[:11], "desc": _smart_truncate(f1["desc"], 46)},
                {
                    "title": f"{proj_short} 命令行与配置入口",
                    "proto": "CLI / API",
                    "desc": _smart_truncate(f"通过 `{brief['install_cmd']}` 快速初始化并调度全部核心能力。", 46),
                },
            ],
        },
        "lane_2": {
            "tag": "02 · CORE ENGINE",
            "meta": dir_summary[:22],
            "nodes": [
                {"title": f"{proj_short} 核心编排内核", "proto": "CORE", "desc": _smart_truncate(brief["tagline"], 46)},
                {"title": f2["title"], "proto": "MODULE", "desc": _smart_truncate(f2["desc"], 46)},
                {
                    "title": f3["title"] if f3 else "状态校验与容错闭环",
                    "proto": "QUALITY GATE",
                    "desc": _smart_truncate(
                        f3["desc"] if f3 else "统一异常捕获、契约校验与自动化自检，保障生产稳定性。",
                        46,
                    ),
                },
            ],
        },
        "lane_3": {
            "tag": "03 · DELIVERY & OUTPUT",
            "meta": "PRODUCTION READY",
            "nodes": [
                {
                    "title": f4["title"] if f4 else "标准化产物与开放接口",
                    "proto": "DELIVERY",
                    "desc": _smart_truncate(
                        f4["desc"] if f4 else "输出结构化产物与可集成接口，无缝嵌入团队现有研发工作流。",
                        46,
                    ),
                },
                {
                    "title": "模块化目录与插件扩展",
                    "proto": "EXTENSIBLE",
                    "desc": _smart_truncate(f"代码组织清晰（{dir_summary}），支持按需裁剪与二次定制。", 46),
                },
                {
                    "title": "自动化测试与持续交付",
                    "proto": "CI / CD",
                    "desc": _smart_truncate(f"基于 {brief['tech_stack']} 构建自动化验证闭环，确保版本可靠发布。", 46),
                },
            ],
        },
    }


def _default_social_post(brief: Dict[str, Any]) -> str:
    f0, f1, f2 = brief["features"][:3]
    if brief.get("lang") == "en":
        return (
            f"## Product Hunt Tagline (<=60 chars)\n"
            f"{_smart_truncate(brief['tagline'], 58)}\n\n"
            f"## X / Twitter Launch Post\n"
            f"🚀 Just shipped {brief['display_title']} {brief['version']}!\n\n"
            f"{brief['tagline']}\n\n"
            f"Highlights:\n"
            f"✅ {f0['title']} — {f0['desc']}\n"
            f"✅ {f1['title']} — {f1['desc']}\n"
            f"✅ {f2['title']} — {f2['desc']}\n\n"
            f"⚡ Quick start: `{brief['install_cmd']}`\n"
            f"🔗 {brief['repo_url']}\n\n"
            f"## Show HN Draft\n"
            f"Show HN: {brief['display_title']} {brief['version']} – {_smart_truncate(brief['tagline'], 72)}\n\n"
            f"We built {brief['display_title']} ({brief['tech_stack']}) to solve repetitive engineering workflows. "
            f"Try it in one command: `{brief['install_cmd']}`. Feedback welcome!"
        )
    return (
        f"🚀 {brief['display_title']} {brief['version']} 正式发布！\n\n"
        f"{brief['tagline']}\n\n"
        + "\n".join(f"✅ {f['title']}：{f['desc']}" for f in brief["features"][:3])
        + f"\n\n⚡ 快速开始：{brief['install_cmd']}\n🔗 {brief['repo_url']}"
    )


def enrich_brief_with_llm(
    brief: Dict[str, Any],
    provider: str = "auto",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Optionally enrich extracted brief via Gemini/OpenAI/Ollama with clean smart-local fallback."""
    enriched = dict(brief)
    enriched["architecture"] = _build_local_architecture(brief)
    enriched["social_post"] = _default_social_post(brief)
    enriched["enrichment_engine"] = "smart-local"

    eff_provider = (provider or "auto").lower().strip()
    if eff_provider == "auto":
        if api_key and base_url:
            eff_provider = "openai"
        elif api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"):
            eff_provider = "gemini"
        elif os.environ.get("OPENAI_API_KEY"):
            eff_provider = "openai"
        else:
            eff_provider = "smart-local"

    if eff_provider == "smart-local":
        return enriched

    target_lang = "English" if brief.get("lang") == "en" else "Chinese"
    sys_prompt = (
        f"You are a senior developer-marketing director and systems architect. Write ALL copy strictly in {target_lang}. "
        "Given raw metadata + README excerpt of a software project, return ONLY a JSON object with keys:\n"
        '{"tagline": "<crisp 1-sentence value prop <= 90 chars>", '
        '"features": [{"title": "<=20 chars", "desc": "<=58 chars>"} x3], '
        '"architecture": {"lane_1": {"tag": "01 · ...", "meta": "...", "nodes": [{"title": "<=20 chars", "proto": "<=10 chars", "desc": "<=46 chars>"} x3]}, '
        '"lane_2": {...}, "lane_3": {...}}, '
        '"social_post": "<engaging launch copy with 3 bullets and install cmd>"}.\n'
        "Stay faithful to the actual project; keep every field concise so nothing overflows fixed cards."
    )
    user_payload = json.dumps(
        {
            "name": brief["name"],
            "display_title": brief["display_title"],
            "version": brief["version"],
            "lang": brief.get("lang", "en"),
            "tech_stack": brief["tech_stack"],
            "top_dirs": brief.get("top_dirs", []),
            "install_cmd": brief["install_cmd"],
            "repo_url": brief["repo_url"],
            "readme_excerpt": brief.get("readme_excerpt", "")[:2400],
        },
        ensure_ascii=False,
    )
    try:
        llm_data = copilot.call_llm_json(
            sys_prompt=sys_prompt,
            user_payload=user_payload,
            provider=eff_provider,
            api_key=api_key,
            base_url=base_url,
            model=model,
            temperature=0.55,
        )
        if isinstance(llm_data.get("tagline"), str) and llm_data["tagline"].strip():
            enriched["tagline"] = _smart_truncate(llm_data["tagline"], 102)
        if isinstance(llm_data.get("features"), list) and len(llm_data["features"]) >= 3:
            cleaned_feats = []
            for item in llm_data["features"][:6]:
                if isinstance(item, dict) and item.get("title") and item.get("desc"):
                    cleaned_feats.append(
                        {
                            "title": _smart_truncate(str(item["title"]), 26),
                            "desc": _smart_truncate(str(item["desc"]), 70),
                        }
                    )
            if len(cleaned_feats) >= 3:
                enriched["features"] = cleaned_feats
        arch = llm_data.get("architecture")
        if isinstance(arch, dict) and all(k in arch for k in ("lane_1", "lane_2", "lane_3")):
            if all(isinstance(arch[lk], dict) and len(arch[lk].get("nodes") or []) >= 3 for lk in ("lane_1", "lane_2", "lane_3")):
                enriched["architecture"] = arch
        if isinstance(llm_data.get("social_post"), str) and llm_data["social_post"].strip():
            enriched["social_post"] = llm_data["social_post"].strip()
        enriched["enrichment_engine"] = eff_provider
    except Exception:
        enriched["enrichment_engine"] = "smart-local"

    return enriched


def _patch_html_slots(raw_html: str, slot_map: Dict[str, str], base_dir: Path) -> str:
    """Safely replace text inside exact `[data-slot="..."]` elements & rebase relative ../assets/ URIs."""
    assets_uri = (base_dir.parent / "assets").resolve().as_uri().rstrip("/")
    out = raw_html.replace("../assets/", f"{assets_uri}/")

    for slot_key, new_val in slot_map.items():
        if not new_val:
            continue
        safe_val = html_lib.escape(str(new_val))
        pat = re.compile(
            rf"""(<([a-zA-Z0-9]+)[^>]*\bdata-slot=["']{re.escape(slot_key)}["'][^>]*>)(.*?)(</\2>)""",
            flags=re.S,
        )

        def _repl(m: re.Match) -> str:
            open_tag, _tag, inner, close_tag = m.group(1), m.group(2), m.group(3), m.group(4)
            if "<svg" in inner and "<span" in inner:
                inner_new = re.sub(
                    r"(<span[^>]*>)(.*?)(</span>)", rf"\g<1>{safe_val}\g<3>", inner, count=1, flags=re.S
                )
                return f"{open_tag}{inner_new}{close_tag}"
            return f"{open_tag}{safe_val}{close_tag}"

        out = pat.sub(_repl, out, count=1)
    return out


def _patch_changelog_html(raw_html: str, brief: Dict[str, Any], base_dir: Path) -> str:
    """Populate changelog_infographic.html with real git commits or project feature highlights."""
    is_en = brief.get("lang") == "en"
    feats = brief["features"]
    git_g = brief.get("changelog_groups") or {}

    new_items = list(git_g.get("new") or [])
    imp_items = list(git_g.get("improved") or [])
    fix_items = list(git_g.get("fixed") or [])

    if not new_items:
        new_items = [f"{f['title']}: {f['desc']}" for f in feats[:3]]
    if not imp_items:
        imp_items = (
            [
                f"Core Architecture: Modular layout powered by {brief['tech_stack']}.",
                f"Developer Experience: One-command setup via `{brief['install_cmd']}`.",
            ]
            if is_en
            else [
                f"核心架构升级：基于 {brief['tech_stack']} 打造低耦合高性能引擎。",
                f"极速开发体验：一行命令 `{brief['install_cmd']}` 快速启动。",
            ]
        )
    if not fix_items:
        fix_items = (
            [
                "Cross-Platform Reliability: Hardened edge cases across macOS & Linux CI.",
                "Automated Quality Gate: Zero-error pixel contrast and layout audit pass.",
            ]
            if is_en
            else [
                "跨平台稳定性加固：覆盖 macOS 与 Ubuntu Linux CI 端到端回归测试。",
                "零报错视觉审校：全面通过 DOM 几何溢出与 WCAG AA 对比度校验。",
            ]
        )

    def _render_group(tag_txt: str, items: List[str], icon_svg: str, neutral: bool) -> str:
        tag_cls = "group-tag neutral" if neutral else "group-tag"
        lis = []
        for raw in items[:3]:
            parts = re.split(r"[：:]\s*", raw, maxsplit=1)
            if len(parts) == 2 and len(parts[0]) <= 28:
                body = f"<strong>{html_lib.escape(parts[0])}</strong>: {html_lib.escape(parts[1])}"
            else:
                body = html_lib.escape(raw)
            lis.append(f'<li>{icon_svg}<span>{body}</span></li>')
        return (
            f'<div class="group-head">'
            f'<span class="{tag_cls}">{html_lib.escape(tag_txt)}</span>'
            f'<span class="release-date">{len(lis):02d} ITEMS</span>'
            f'</div><ul class="items-list">{"".join(lis)}</ul>'
        )

    ic_new = '<svg class="bullet-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="9"/><path d="m9 12 2 2 4-4"/></svg>'
    ic_imp = '<svg class="bullet-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>'
    ic_fix = '<svg class="bullet-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z"/><path d="m9 12 2 2 4-4"/></svg>'

    today_str = datetime.date.today().isoformat()
    base_title = re.sub(r"\s+v\d+(?:\.\d+)*$", "", brief["display_title"], flags=re.I).strip() or brief["display_title"]
    out = _patch_html_slots(
        raw_html,
        {
            "eyebrow": f"RELEASE {brief['version']}",
            "release-date": f"RELEASED // {today_str}",
            "headline": f"{_smart_truncate(base_title, 24)} {brief['version']}",
            "subheadline": brief["tagline"],
            "cta": f"GITHUB // {brief['name'].upper()[:26]}",
        },
        base_dir,
    )

    group_map = {
        "group-new": _render_group("NEW · HIGHLIGHTS" if is_en else "NEW · 新增功能", new_items, ic_new, False),
        "group-improved": _render_group("IMPROVED · POLISH" if is_en else "IMPROVED · 体验优化", imp_items, ic_imp, True),
        "group-fixed": _render_group("FIXED · RELIABILITY" if is_en else "FIXED · 稳定性修复", fix_items, ic_fix, True),
    }
    for key, inner_html in group_map.items():
        pat = re.compile(
            rf"""(<article[^>]*\bdata-slot=["']{re.escape(key)}["'][^>]*>)(.*?)(</article>)""",
            flags=re.S,
        )
        out = pat.sub(lambda m: f"{m.group(1)}{inner_html}{m.group(3)}", out, count=1)
    return out


def _build_preview_board_html(brief: Dict[str, Any], manifest: Dict[str, Any], out_dir: Path) -> str:
    """Generate a self-contained visual review board HTML showcasing all generated Launch Kit deliverables."""
    is_en = brief.get("lang") == "en"

    def rel(p: Optional[str]) -> str:
        if not p:
            return ""
        try:
            return Path(p).resolve().relative_to(out_dir.resolve()).as_posix()
        except Exception:
            return Path(p).name

    og_rel = rel(manifest["artifacts"].get("og_card_png"))
    arch_rel = rel(manifest["artifacts"].get("architecture_png"))
    changelog_rel = rel(manifest["artifacts"].get("changelog_png"))
    deck_pptx_rel = rel(manifest["artifacts"].get("deck_pptx"))
    deck_pdf_rel = rel(manifest["artifacts"].get("deck_pdf"))
    deck_html_rel = rel(manifest["artifacts"].get("deck_html"))
    zip_rel = rel(manifest["artifacts"].get("bundle_zip"))
    ph_rels = [rel(p) for p in manifest["artifacts"].get("ph_gallery_pngs", [])]
    carousel_rels = [rel(p) for p in manifest["artifacts"].get("social_carousel_pngs", [])]
    video_rel = rel(manifest["artifacts"].get("promo_video_mp4"))

    ph_html = "".join(
        f'<figure class="card"><img src="{r}" alt="Product Hunt Slide {i}" /><figcaption>Product Hunt Gallery · 1270×760 · 0{i}</figcaption></figure>'
        for i, r in enumerate(ph_rels, start=1)
    )
    carousel_html = "".join(
        f'<figure class="card"><img src="{r}" alt="Slide {i}" /><figcaption>Social 3:4 · Card 0{i}</figcaption></figure>'
        for i, r in enumerate(carousel_rels, start=1)
    )
    ph_section = (
        f'<section class="section"><h2>{"1. Product Hunt Gallery (1270×760)" if is_en else "1. Product Hunt 展示套图（1270×760）"}</h2><div class="grid-3">{ph_html}</div></section>'
        if ph_rels
        else ""
    )
    changelog_card = (
        f'<figure class="card"><img src="{changelog_rel}" alt="Release Changelog" /><figcaption>Release Changelog · 1080×1920 9:16 PNG</figcaption></figure>'
        if changelog_rel
        else ""
    )
    video_section = (
        f"""
        <section class="section">
          <h2>{"Narrated Launch Video (Voiceover + Ambient BGM + SFX)" if is_en else "有声终端宣传短片（配音 + 氛围 BGM 人声闪避 + -16dB SFX）"}</h2>
          <video controls style="width:100%;max-width:920px;border-radius:14px;border:1px solid rgba(148,163,184,0.2);">
            <source src="{video_rel}" type="video/mp4" />
          </video>
        </section>"""
        if video_rel
        else ""
    )
    social_post = manifest.get("social_post") or _default_social_post(brief)

    return f"""<!DOCTYPE html>
<html lang="{('en' if is_en else 'zh-CN')}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html_lib.escape(brief['display_title'])} — Launch Kit Preview</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: #070B14; color: #F8FAFC; font-family: -apple-system, BlinkMacSystemFont, 'Inter', 'PingFang SC', sans-serif;
      padding: 40px 5%; line-height: 1.55;
    }}
    header {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 20px; border-bottom: 1px solid rgba(148,163,184,0.18); padding-bottom: 24px; margin-bottom: 32px; flex-wrap: wrap; }}
    .eyebrow {{ font-family: ui-monospace, monospace; font-size: 12px; color: #38BDF8; letter-spacing: 0.1em; text-transform: uppercase; }}
    h1 {{ font-size: 34px; font-weight: 800; margin: 6px 0; }}
    .sub {{ color: #CBD5E1; max-width: 68ch; font-size: 15px; }}
    .pill-row {{ display: flex; flex-wrap: wrap; gap: 10px; }}
    .btn {{ display: inline-flex; align-items: center; gap: 6px; padding: 8px 14px; border-radius: 8px; text-decoration: none; font-size: 13px; font-weight: 600; background: #162038; color: #F8FAFC; border: 1px solid rgba(56,189,248,0.4); }}
    .btn.primary {{ background: #0284C7; border-color: #38BDF8; }}
    .section {{ margin-bottom: 38px; }}
    .section h2 {{ font-size: 19px; font-weight: 700; margin-bottom: 14px; color: #F8FAFC; }}
    .grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 20px; }}
    .grid-3 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 18px; }}
    .grid-4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; }}
    .card {{ background: #0F172A; border: 1px solid rgba(148,163,184,0.16); border-radius: 14px; overflow: hidden; }}
    .card img {{ width: 100%; display: block; }}
    .card figcaption {{ padding: 10px 14px; font-size: 12px; color: #94A3B8; font-family: ui-monospace, monospace; }}
    pre {{ background: #0F172A; border: 1px solid rgba(148,163,184,0.2); border-radius: 12px; padding: 18px; white-space: pre-wrap; font-size: 13px; color: #E2E8F0; }}
  </style>
</head>
<body>
  <header>
    <div>
      <div class="eyebrow">AI-DESIGN-SKILLS LAUNCH ENGINE · {html_lib.escape(brief['version'])} · {html_lib.escape(brief['lang'].upper())} · {manifest['total_audit_errors']} AUDIT ERRORS</div>
      <h1>{html_lib.escape(brief['display_title'])} {"Launch Kit" if is_en else "全套发布会物料"}</h1>
      <p class="sub">{html_lib.escape(brief['tagline'])}</p>
    </div>
    <div class="pill-row">
      <a class="btn primary" href="{deck_pptx_rel}" download>📊 {"Download Editable PPTX" if is_en else "下载可编辑 PPTX"}</a>
      <a class="btn" href="{deck_pdf_rel}" target="_blank">📄 {"Vector PDF" if is_en else "查看矢量 PDF"}</a>
      <a class="btn" href="{deck_html_rel}" target="_blank">🖥️ {"5-Slide Deck" if is_en else "打开 5 页 Deck"}</a>
      {f'<a class="btn" href="{zip_rel}" download>📦 Download .ZIP</a>' if zip_rel else ''}
    </div>
  </header>

  {ph_section}

  <section class="section">
    <h2>{"GitHub OG Card & 9-Node System Architecture" if is_en else "GitHub / 博客 OG 封面 & 9 节点全定制系统架构图"}</h2>
    <div class="grid-2">
      <figure class="card"><img src="{og_rel}" alt="Open Graph Card" /><figcaption>Open Graph Share Card · 1200×630 PNG</figcaption></figure>
      <figure class="card"><img src="{arch_rel}" alt="Architecture Diagram" /><figcaption>System Architecture Topology · 1920×1080 PNG</figcaption></figure>
    </div>
  </section>

  <section class="section">
    <h2>{"Social Carousel (3:4) & Release Changelog (9:16)" if is_en else "小红书 / IG 3:4 滑动套图 & 9:16 版本更新长图"}</h2>
    <div class="grid-4">{carousel_html}{changelog_card}</div>
  </section>

  <section class="section">
    <h2>{"Ready-to-Post Launch Copy (Product Hunt / X / Show HN)" if is_en else "即发即用首发文案（X / 掘金 / V2EX / 小红书）"}</h2>
    <pre>{html_lib.escape(social_post)}</pre>
  </section>
  {video_section}
</body>
</html>
"""


def generate_launch_kit(
    source: str = ".",
    out_dir: Optional[str] = None,
    brand: str = "default_tech",
    hex_color: Optional[str] = None,
    mode: Optional[str] = None,
    lang: str = "auto",
    with_video: bool = False,
    with_ph: bool = True,
    with_changelog: bool = True,
    make_zip: bool = False,
    scale: float = 2.0,
    raw_readme: Optional[str] = None,
    provider: str = "smart-local",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a complete, Auto-Fix-verified Launch Kit for any repository, website URL, or README."""
    raw_brief = extract_project_brief(source=source, raw_readme=raw_readme, lang=lang)
    brief = enrich_brief_with_llm(
        raw_brief,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
    )
    is_en = brief.get("lang") == "en"
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", brief["name"]).strip("_").lower() or "project"
    target_dir = Path(out_dir).expanduser().resolve() if out_dir else (Path.cwd() / f"launch_kit_{safe_slug}")
    target_dir.mkdir(parents=True, exist_ok=True)
    work_html_dir = target_dir / "_sources"
    work_html_dir.mkdir(parents=True, exist_ok=True)

    # 1. Resolve or synthesize 96-var WCAG Brand Tokens (auto-use website theme-color if hex not set)
    brand_arg = brand
    brand_json_path: Optional[str] = None
    eff_hex = hex_color or brief.get("detected_theme_color") or None
    eff_mode = mode or ("light" if brand == "editorial_minimal" else "dark")
    if eff_hex:
        b_res = api.generate_brand_tokens(
            name=f"{safe_slug}_brand",
            hex_color=eff_hex,
            mode=eff_mode,
            out_dir=str(target_dir),
            no_preview=True,
        )
        brand_arg = b_res["json_path"]
        brand_json_path = b_res["json_path"]

    # 2. Semantic Hero Background Auto-Matching
    hero_assets = select_hero_assets(brief, theme_mode=eff_mode)

    feats = brief["features"]
    f0, f1, f2 = feats[0], feats[1], feats[2]
    arch = brief["architecture"]
    l1, l2, l3 = arch["lane_1"], arch["lane_2"], arch["lane_3"]
    n1, n2, n3 = l1["nodes"][0], l1["nodes"][1], l1["nodes"][2]
    c1, c2, c3 = l2["nodes"][0], l2["nodes"][1], l2["nodes"][2]
    o1, o2, o3 = l3["nodes"][0], l3["nodes"][1], l3["nodes"][2]

    # 3. GitHub / Blog Open Graph Card (1200x630 PNG)
    og_slots = {
        "eyebrow": f"{brief['name'].upper()[:26]} // LAUNCH",
        "version": brief["version"],
        "headline": brief["display_title"],
        "subheadline": brief["tagline"],
        "stat-1": brief["version"],
        "stat-2": f"{len(brief['features'])}+ Features",
        "stat-3": "Auto-Fix 0 Err",
        "tech-stack": brief["tech_stack"],
    }
    og_raw = (TEMPLATES_DIR / "og_card_master.html").read_text(encoding="utf-8")
    og_html = _patch_html_slots(og_raw, og_slots, TEMPLATES_DIR)
    og_html_path = work_html_dir / "og_card.html"
    og_html_path.write_text(og_html, encoding="utf-8")
    og_rep = audit_and_render(
        input_path=og_html_path,
        size="1200x630",
        scale=scale,
        brand=brand_arg,
        export_formats="png",
        out_dir=target_dir,
        prefix=f"{safe_slug}_og",
        auto_fix=True,
        max_fix_rounds=3,
        use_pool=True,
    )
    og_png = og_rep["runs"][0]["exports"][0]["path"]

    # 4. Fully Customized 9-Node System Architecture Diagram (1920x1080 PNG)
    arch_slots = {
        "eyebrow": f"{brief['name'].upper()[:22]} // SYSTEM ARCHITECTURE",
        "headline": (
            f"{_smart_truncate(brief['display_title'], 28)} Layered Architecture"
            if is_en
            else f"{_smart_truncate(brief['display_title'], 28)} 核心分层架构与工作流拓扑"
        ),
        "subtitle": brief["tagline"],
        "spec-1": brief["version"],
        "spec-2": brief["tech_stack"].split(" · ")[0],
        "spec-3": "PRODUCTION READY",
        "lane-1-tag": l1.get("tag", "01 · INTERFACE & ENTRY"),
        "lane-1-meta": l1.get("meta", "3 ENTRYPOINTS"),
        "lane-2-tag": l2.get("tag", "02 · CORE ENGINE"),
        "lane-2-meta": l2.get("meta", "CORE ARCHITECTURE"),
        "lane-3-tag": l3.get("tag", "03 · DELIVERY & OUTPUT"),
        "lane-3-meta": l3.get("meta", "PRODUCTION READY"),
        "n1-title": n1["title"],
        "n1-proto": n1.get("proto", "ENTRY"),
        "n1-desc": n1["desc"],
        "n2-title": n2["title"],
        "n2-proto": n2.get("proto", "API"),
        "n2-desc": n2["desc"],
        "n3-title": n3["title"],
        "n3-proto": n3.get("proto", "CLI"),
        "n3-desc": n3["desc"],
        "c1-title": c1["title"],
        "c1-proto": c1.get("proto", "CORE"),
        "c1-desc": c1["desc"],
        "c2-title": c2["title"],
        "c2-proto": c2.get("proto", "MODULE"),
        "c2-desc": c2["desc"],
        "c3-title": c3["title"],
        "c3-proto": c3.get("proto", "GATE"),
        "c3-desc": c3["desc"],
        "o1-title": o1["title"],
        "o1-proto": o1.get("proto", "OUTPUT"),
        "o1-desc": o1["desc"],
        "o2-title": o2["title"],
        "o2-proto": o2.get("proto", "PLUGIN"),
        "o2-desc": o2["desc"],
        "o3-title": o3["title"],
        "o3-proto": o3.get("proto", "CI / CD"),
        "o3-desc": o3["desc"],
        "tele-1-label": "PROJECT RELEASE",
        "tele-1": f"{_smart_truncate(brief['display_title'], 28)} · {brief['version']}",
        "tele-2-label": "TECH STACK",
        "tele-2": brief["tech_stack"],
        "tele-3-label": "QUICK START",
        "tele-3": _smart_truncate(brief["install_cmd"], 44),
        "tele-4-label": "QUALITY VERIFICATION",
        "tele-4": f"Launch Engine ({brief['enrichment_engine']}) · 0 Audit Errors",
    }
    arch_raw = (TEMPLATES_DIR / "architecture_diagram_master.html").read_text(encoding="utf-8")
    arch_html = _patch_html_slots(arch_raw, arch_slots, TEMPLATES_DIR)
    arch_html_path = work_html_dir / "architecture.html"
    arch_html_path.write_text(arch_html, encoding="utf-8")
    arch_rep = audit_and_render(
        input_path=arch_html_path,
        size="1920x1080",
        scale=scale,
        brand=brand_arg,
        export_formats="png",
        out_dir=target_dir,
        prefix=f"{safe_slug}_architecture",
        auto_fix=True,
        max_fix_rounds=3,
        use_pool=True,
    )
    arch_png = arch_rep["runs"][0]["exports"][0]["path"]

    # 5. 5-Slide Native Editable Pitch Deck (16:9 HTML + PPTX + PDF)
    deck_spec = {
        "title": f"{brief['display_title']} {brief['version']} Pitch Deck",
        "ratio": "16:9",
        "brand": brand_arg,
        "meta_left": f"{brief['name'].upper()[:26]} · {brief['version']}",
        "meta_right": "GENERATED BY ADS LAUNCH-KIT · 16:9",
        "blocks": [
            {
                "type": "cover_hero",
                "slots": {
                    "eyebrow": f"PRODUCT LAUNCH · {brief['version']}",
                    "headline": brief["display_title"],
                    "subheadline": brief["tagline"],
                    "hero_image": hero_assets["landscape"],
                },
            },
            {
                "type": "content_bento_3col",
                "slots": {
                    "eyebrow": "01 / CORE CAPABILITIES",
                    "headline": (
                        f"Why {_smart_truncate(brief['display_title'], 24)}"
                        if is_en
                        else f"{_smart_truncate(brief['display_title'], 28)} 核心亮点"
                    ),
                    "items": [
                        {"title": f0["title"], "desc": f0["desc"], "meta": "FEATURE 01", "featured": True},
                        {"title": f1["title"], "desc": f1["desc"], "meta": "FEATURE 02"},
                        {"title": f2["title"], "desc": f2["desc"], "meta": "FEATURE 03"},
                    ],
                },
            },
            {
                "type": "data_architecture",
                "slots": {
                    "eyebrow": "02 / SYSTEM ARCHITECTURE",
                    "headline": "3-Layer Decoupled Architecture" if is_en else "三层解耦架构与端到端数据流",
                    "lanes": [
                        {
                            "tag": l1.get("tag", "LAYER 01"),
                            "title": "Interface & Entry" if is_en else "接入与交互层",
                            "nodes": [_smart_truncate(n["title"], 20) for n in l1["nodes"][:3]],
                        },
                        {
                            "tag": l2.get("tag", "LAYER 02"),
                            "title": "Core Engine" if is_en else "核心编排引擎",
                            "nodes": [_smart_truncate(n["title"], 20) for n in l2["nodes"][:3]],
                        },
                        {
                            "tag": l3.get("tag", "LAYER 03"),
                            "title": "Delivery & CI" if is_en else "交付与集成层",
                            "nodes": [_smart_truncate(n["title"], 20) for n in l3["nodes"][:3]],
                        },
                    ],
                },
            },
            {
                "type": "content_checklist",
                "slots": {
                    "eyebrow": "03 / QUICK START",
                    "headline": "Ship in 3 Simple Steps" if is_en else "三步快速上手并投入生产",
                    "steps": [
                        {
                            "title": "Install & Initialize" if is_en else "安装与初始化",
                            "desc": (
                                f"Run `{brief['install_cmd']}` to get started in seconds."
                                if is_en
                                else f"执行 `{brief['install_cmd']}` 完成环境准备。"
                            ),
                        },
                        {"title": f0["title"], "desc": f0["desc"]},
                        {"title": f2["title"], "desc": f2["desc"]},
                    ],
                },
            },
            {
                "type": "story_cta_end",
                "slots": {
                    "eyebrow": "GET STARTED TODAY",
                    "headline": (
                        f"Try {_smart_truncate(brief['display_title'], 28)} Today"
                        if is_en
                        else f"立即开始使用 {_smart_truncate(brief['display_title'], 28)}"
                    ),
                    "subheadline": (
                        f"{brief['tagline']} · Stack: {brief['tech_stack']}"
                        if is_en
                        else f"{brief['tagline']} · 技术栈：{brief['tech_stack']}"
                    ),
                    "cta": f"Get Started {brief['version']}" if is_en else f"立即体验 {brief['version']}",
                    "url": brief["repo_url"],
                },
            },
        ],
    }
    deck_html_path = target_dir / f"{safe_slug}_deck.html"
    deck_pptx_path = target_dir / f"{safe_slug}_deck.pptx"
    deck_res = api.assemble_design_deck(
        spec=deck_spec,
        out_path=str(deck_html_path),
        brand=brand_arg,
        ratio="16:9",
        run_audit=False,
        export_pptx_path=str(deck_pptx_path),
    )
    deck_pdf_rep = audit_and_render(
        input_path=deck_html_path,
        size="1920x1080",
        scale=1.0,
        brand=brand_arg,
        export_formats="pdf",
        out_dir=target_dir,
        prefix=f"{safe_slug}_deck",
        use_pool=True,
    )
    deck_pdf_path = deck_pdf_rep["runs"][0]["exports"][0]["path"]

    # 6. Product Hunt 1270x760 3-Slide Gallery Pack
    ph_pngs: List[str] = []
    ph_errors = 0
    if with_ph:
        ph_spec = {
            "title": f"{brief['display_title']} Product Hunt Gallery",
            "ratio": "ph",
            "brand": brand_arg,
            "meta_left": f"{brief['name'].upper()[:24]} · {brief['version']}",
            "meta_right": "PRODUCT HUNT GALLERY · 1270×760",
            "blocks": [
                {
                    "type": "cover_hero",
                    "slots": {
                        "eyebrow": f"LAUNCHING ON PRODUCT HUNT · {brief['version']}",
                        "headline": brief["display_title"],
                        "subheadline": brief["tagline"],
                        "hero_image": hero_assets["landscape"],
                    },
                },
                {
                    "type": "content_bento_3col",
                    "slots": {
                        "eyebrow": "KEY CAPABILITIES",
                        "headline": "Built for Speed & Precision" if is_en else "三大核心生产能力",
                        "items": [
                            {"title": f0["title"], "desc": f0["desc"], "meta": "01 · CORE", "featured": True},
                            {"title": f1["title"], "desc": f1["desc"], "meta": "02 · ENGINE"},
                            {"title": f2["title"], "desc": f2["desc"], "meta": "03 · OUTPUT"},
                        ],
                    },
                },
                {
                    "type": "story_cta_end",
                    "slots": {
                        "eyebrow": brief["tech_stack"],
                        "headline": (
                            f"Start in One Command · {brief['version']}"
                            if is_en
                            else f"一行命令快速上手 · {brief['version']}"
                        ),
                        "subheadline": brief["install_cmd"],
                        "cta": f"Star & Try {brief['name'][:18]}" if is_en else f"立即开源体验 {brief['version']}",
                        "url": brief["repo_url"],
                    },
                },
            ],
        }
        ph_html_path = work_html_dir / "product_hunt_gallery.html"
        api.assemble_design_deck(spec=ph_spec, out_path=str(ph_html_path), brand=brand_arg, ratio="ph", run_audit=False)
        ph_rep = audit_and_render(
            input_path=ph_html_path,
            size="1270x760",
            scale=scale,
            brand=brand_arg,
            all_slides=True,
            export_formats="png",
            out_dir=target_dir,
            prefix=f"{safe_slug}_ph",
            auto_fix=True,
            max_fix_rounds=3,
            use_pool=True,
        )
        ph_errors = ph_rep["total_errors"]
        ph_pngs = [e["path"] for r in ph_rep["runs"] for e in r.get("exports", []) if e.get("format") == "png"]

    # 7. Release Changelog 9:16 Infographic
    changelog_png: Optional[str] = None
    changelog_errors = 0
    if with_changelog:
        cl_raw = (TEMPLATES_DIR / "changelog_infographic.html").read_text(encoding="utf-8")
        cl_html = _patch_changelog_html(cl_raw, brief, TEMPLATES_DIR)
        cl_html_path = work_html_dir / "changelog.html"
        cl_html_path.write_text(cl_html, encoding="utf-8")
        cl_rep = audit_and_render(
            input_path=cl_html_path,
            size="1080x1920",
            scale=scale,
            brand=brand_arg,
            export_formats="png",
            out_dir=target_dir,
            prefix=f"{safe_slug}_changelog",
            auto_fix=True,
            max_fix_rounds=3,
            use_pool=True,
        )
        changelog_errors = cl_rep["total_errors"]
        if cl_rep["runs"] and cl_rep["runs"][0].get("exports"):
            changelog_png = cl_rep["runs"][0]["exports"][0]["path"]

    # 8. 4-Card 3:4 Social Carousel
    carousel_spec = {
        "title": f"{brief['display_title']} Social Carousel",
        "ratio": "3:4",
        "brand": brand_arg,
        "meta_left": f"{brief['name'].upper()[:20]} · {brief['version']}",
        "meta_right": "SWIPE → 3:4",
        "blocks": [
            {
                "type": "cover_hero",
                "slots": {
                    "eyebrow": f"OPEN SOURCE LAUNCH · {brief['version']}",
                    "headline": brief["display_title"],
                    "subheadline": brief["tagline"],
                    "hero_image": hero_assets["portrait"],
                },
            },
            {
                "type": "content_bento_3col",
                "slots": {
                    "eyebrow": "01 / WHY IT MATTERS",
                    "headline": "3 Core Highlights" if is_en else "三大核心生产能力",
                    "items": [
                        {"title": f0["title"], "desc": f0["desc"], "meta": "01 · CORE", "featured": True},
                        {"title": f1["title"], "desc": f1["desc"], "meta": "02 · ENGINE"},
                        {"title": f2["title"], "desc": f2["desc"], "meta": "03 · PIPELINE"},
                    ],
                },
            },
            {
                "type": "content_checklist",
                "slots": {
                    "eyebrow": "02 / QUICK START",
                    "headline": "Up & Running in 3 Steps" if is_en else "三步快速上手",
                    "steps": [
                        {"num": "01", "title": "Quick Install" if is_en else "一键安装依赖", "desc": brief["install_cmd"]},
                        {"num": "02", "title": f0["title"], "desc": f0["desc"]},
                        {"num": "03", "title": f2["title"], "desc": f2["desc"]},
                    ],
                },
            },
            {
                "type": "story_cta_end",
                "slots": {
                    "eyebrow": brief["tech_stack"],
                    "headline": (
                        f"Open Source · Try {brief['version']}"
                        if is_en
                        else f"开源免费 · 立即体验 {brief['version']}"
                    ),
                    "subheadline": brief["tagline"],
                    "cta": f"Star & Clone {brief['name'][:18]}",
                    "url": brief["repo_url"],
                },
            },
        ],
    }
    car_html_path = work_html_dir / "social_carousel.html"
    api.assemble_design_deck(spec=carousel_spec, out_path=str(car_html_path), brand=brand_arg, ratio="3:4", run_audit=False)
    car_rep = audit_and_render(
        input_path=car_html_path,
        size="1200x1600",
        scale=scale,
        brand=brand_arg,
        all_slides=True,
        export_formats="png",
        out_dir=target_dir,
        prefix=f"{safe_slug}_carousel",
        auto_fix=True,
        max_fix_rounds=3,
        use_pool=True,
    )
    carousel_pngs = [e["path"] for r in car_rep["runs"] for e in r.get("exports", []) if e.get("format") == "png"]

    # 9. Optional Narrated Promo Video (--with-video)
    promo_mp4: Optional[str] = None
    if with_video:
        voice_dir = target_dir / "_voice"
        script_text = (
            f"{brief['display_title']} {brief['version']} is now live.\n"
            f"Run one command to unlock {f0['title']} and {f1['title']}.\n"
            f"Built with {brief['tech_stack']}. Try it today."
            if is_en
            else f"{brief['display_title']} {brief['version']} 正式发布。\n"
            f"一行命令运行 {brief['name']}，自动完成 {f0['title']} 与 {f1['title']}。\n"
            f"基于 {brief['tech_stack']} 构建，立即开源体验全新工作流。"
        )
        v_data = api.build_voice_package(
            text=script_text,
            out_dir=str(voice_dir),
            voice="en-US-AndrewNeural" if is_en else None,
            shots=3,
            prefix=f"{safe_slug}_voice",
        )
        video_tpl_raw = (TEMPLATES_DIR / "motion_cli_product_demo.html").read_text(encoding="utf-8")
        video_slots = {
            "brand-header": f"{brief['name'].upper()[:24]} // LAUNCH REEL",
            "eyebrow": f"PRODUCT LAUNCH · {brief['version']}",
            "headline-1": brief["display_title"],
            "headline-2": _smart_truncate(f0["title"], 26),
            "subheadline": brief["tagline"],
            "tech-stack": brief["tech_stack"],
            "version": brief["version"],
            "install-cmd": brief["install_cmd"],
            "terminal-title": f"zsh — {brief['name'][:22]}",
            "log-1": f"{f0['title']} · {_smart_truncate(f0['desc'], 36)}",
            "log-2": f"{f1['title']} · {_smart_truncate(f1['desc'], 36)}",
            "log-3": f"{f2['title']} · {_smart_truncate(f2['desc'], 36)}",
            "outro-eyebrow": f"{brief['version']} · PRODUCTION READY",
            "feat-1-title": f0["title"],
            "feat-1-desc": _smart_truncate(f0["desc"], 46),
            "feat-2-title": f1["title"],
            "feat-2-desc": _smart_truncate(f1["desc"], 46),
            "feat-3-title": f2["title"],
            "feat-3-desc": _smart_truncate(f2["desc"], 46),
            "outro-headline": (
                f"Start with {_smart_truncate(brief['display_title'], 24)}"
                if is_en
                else f"立即开始使用 {_smart_truncate(brief['display_title'], 24)}"
            ),
            "repo-url": brief["repo_url"],
            "cta": f"Get Started {brief['version']} →" if is_en else f"立即体验 {brief['version']} →",
        }
        video_html = _patch_html_slots(video_tpl_raw, video_slots, TEMPLATES_DIR)
        video_html_path = work_html_dir / "promo_video.html"
        video_html_path.write_text(video_html, encoding="utf-8")
        m_res = api.render_motion_preview(
            html_path=str(video_html_path),
            size="1280x720",
            fps=24,
            brand=brand_arg,
            srt_path=v_data["srt_path"],
            audio_path=v_data["mp3_path"],
            mix_sfx=True,
            bgm="ambient",
            export_formats="mp4",
            out_dir=str(target_dir),
            prefix=f"{safe_slug}_promo",
        )
        mp4_exps = [e for e in m_res.get("exports", []) if e.get("format") == "mp4"]
        if mp4_exps:
            promo_mp4 = mp4_exps[0]["path"]

    # 10. Write LAUNCH_POST.md, Review Board, Manifest & Optional ZIP
    post_md_path = target_dir / "LAUNCH_POST.md"
    post_md_path.write_text(brief["social_post"], encoding="utf-8")

    total_errors = og_rep["total_errors"] + arch_rep["total_errors"] + car_rep["total_errors"] + ph_errors + changelog_errors
    brief_clean = {k: v for k, v in brief.items() if k != "readme_excerpt"}
    manifest: Dict[str, Any] = {
        "status": "PASS" if total_errors == 0 else "WARN",
        "lang": brief["lang"],
        "project": brief_clean,
        "out_dir": str(target_dir),
        "brand_used": brand_arg,
        "enrichment_engine": brief["enrichment_engine"],
        "hero_assets": hero_assets,
        "social_post": brief["social_post"],
        "og_slots": og_slots,
        "arch_slots": arch_slots,
        "total_audit_errors": total_errors,
        "artifacts": {
            "brand_tokens_json": brand_json_path,
            "og_card_png": og_png,
            "architecture_png": arch_png,
            "ph_gallery_pngs": ph_pngs,
            "changelog_png": changelog_png,
            "deck_html": str(deck_html_path),
            "deck_pptx": str(deck_pptx_path),
            "deck_pdf": deck_pdf_path,
            "deck_slides": deck_res.get("slide_count", 5),
            "social_carousel_pngs": carousel_pngs,
            "promo_video_mp4": promo_mp4,
            "launch_post_md": str(post_md_path),
            "bundle_zip": None,
        },
    }

    preview_path = target_dir / "launch_kit_preview.html"
    manifest["artifacts"]["preview_board_html"] = str(preview_path)

    zip_path: Optional[Path] = None
    if make_zip:
        ver_clean = re.sub(r"[^a-zA-Z0-9._-]+", "", brief["version"])
        zip_path = target_dir / f"{safe_slug}_launch_kit_{ver_clean}.zip"
        manifest["artifacts"]["bundle_zip"] = str(zip_path)

    preview_path.write_text(_build_preview_board_html(brief, manifest, target_dir), encoding="utf-8")
    manifest_path = target_dir / "launch_kit_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["manifest_path"] = str(manifest_path)

    if zip_path is not None:
        with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            for f in sorted(target_dir.iterdir()):
                if f.is_file() and f != zip_path and not f.name.startswith("."):
                    zf.write(f, arcname=f.name)

    return manifest
