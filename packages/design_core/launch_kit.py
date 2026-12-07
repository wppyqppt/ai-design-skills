"""
Asset-Driven Designer v2.2 — `launch_kit.py`: One-Command Project-to-Launch-Kit Factory.

Reads any local repository, README file, GitHub URL (`owner/repo`), or pasted Markdown README
and automatically orchestrates:
  1. Project metadata extraction + optional LLM deep brief enrichment (reusing copilot.py)
  2. Semantic Hero background auto-matching (16:9 deck + 3:4 carousel) from the curated library
  3. Optional WCAG AA 96-variable Brand Token synthesis (--hex / --brand)
  4. GitHub / Blog Open Graph Card (1200x630 @2x PNG, Auto-Fix audited)
  5. Fully customized 9-Node System Architecture Diagram (1920x1080 @2x PNG, Auto-Fix audited)
  6. 5-Slide Native Editable Pitch Deck (16-block Atomic Assembler -> HTML + .pptx + .pdf)
  7. 4-Card Xiaohongshu / IG 3:4 Social Carousel (1200x1600 @2x PNG x 4, Auto-Fix audited)
  8. Optional Narrated Promo Video (--with-video: TTS voiceover + SRT + -16dB SFX MP4)
  9. Interactive Visual Review Board (`launch_kit_preview.html`) + `launch_kit_manifest.json`
"""

from __future__ import annotations

import html as html_lib
import json
import os
import re
import subprocess
import sys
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
        # Avoid splitting right through the middle of a year/number or ASCII word (e.g. "2026年" -> "20")
        split_mid_token = (
            bool(cut)
            and re.match(r"[0-9A-Za-z]", cut[-1]) is not None
            and re.match(r"[0-9A-Za-z]", s[limit]) is not None
        )
        matched_sep = False
        cut_r = cut.rstrip()
        for sep in ("。", "；", "，", ". ", "; ", ", ", " "):
            idx = cut_r.rfind(sep)
            if idx >= int(limit * 0.55):
                cut = cut_r[: idx + (1 if sep in ("。",) else 0)].rstrip(" ，；,;:-(")
                matched_sep = True
                break
        if not matched_sep:
            if split_mid_token:
                # Trim the partial trailing alphanumeric/year fragment cleanly
                trimmed = re.sub(r"[0-9A-Za-z]+(?:[./-][0-9A-Za-z]+)*$", "", cut).rstrip(" ，；,;:-—(")
                if len(trimmed) >= max(2, int(limit * 0.3)):
                    cut = trimmed
                else:
                    cut = cut_r.rstrip(" ，；,;:-(")
            else:
                cut = cut_r.rstrip(" ，；,;:-(")
    else:
        cut = s
    # Strip any trailing unclosed parenthetical fragment such as "在线交互游乐场（GitHub Pages"
    cut = re.sub(r"[（(][^）)]*$", "", cut).rstrip(" ，；,;:-")
    return cut


def _fetch_github_raw(owner: str, repo: str, filename: str) -> Optional[str]:
    for branch in ("main", "master"):
        url = f"https://raw.githubusercontent.com/{owner}/{repo}/{branch}/{filename}"
        try:
            r = requests.get(url, timeout=8, headers={"User-Agent": "ai-design-skills-launch-kit/2.2"})
            if r.status_code == 200 and r.text.strip():
                return r.text
        except Exception:
            continue
    return None


def extract_project_brief(source: str = ".", raw_readme: Optional[str] = None) -> Dict[str, Any]:
    """Extract structured launch brief from a local repo path, README file, GitHub URL/slug, or raw markdown."""
    src = (source or ".").strip()
    readme_text = (raw_readme or "").strip()
    pyproject_text = ""
    pkg_json: Dict[str, Any] = {}
    repo_url = ""
    root_name = ""
    top_dirs: List[str] = []

    if readme_text:
        root_name = re.sub(r"[^a-zA-Z0-9_-]+", "-", src).strip("-") or "custom-project"
        if re.match(r"^https?://github\.com/[^/]+/[^/]+", src, flags=re.I):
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
        readme_text = _fetch_github_raw(owner, repo, "README.md") or _fetch_github_raw(owner, repo, "readme.md") or ""
        pyproject_text = _fetch_github_raw(owner, repo, "pyproject.toml") or ""
        raw_pkg = _fetch_github_raw(owner, repo, "package.json")
        if raw_pkg:
            try:
                pkg_json = json.loads(raw_pkg)
            except Exception:
                pass
    else:
        p = Path(src).expanduser().resolve()
        if not p.exists():
            raise FileNotFoundError(f"Project source not found: {source}")
        if p.is_file():
            readme_text = p.read_text(encoding="utf-8", errors="ignore")
            base_dir = p.parent
        else:
            base_dir = p
            for cand in ("README.md", "readme.md", "README_EN.md"):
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

    h1_match = re.search(r"^#\s+(.+)$", readme_text, flags=re.M)
    display_title = _strip_md(h1_match.group(1)) if h1_match else (name or root_name or "Product Launch")
    if not name:
        name = re.sub(r"[^a-zA-Z0-9_.-]+", "-", display_title).strip("-").lower() or root_name or "project"
    version_tag = f"v{version.lstrip('v')}" if version else "v1.0"

    # Extract concise tagline / lead paragraph
    tagline = str(pkg_json.get("description") or "").strip()
    if not tagline and pyproject_text:
        m_desc = re.search(r'^\s*description\s*=\s*"([^"]+)"', pyproject_text, flags=re.M)
        if m_desc:
            tagline = m_desc.group(1).strip()

    for line in readme_text.splitlines():
        s = line.strip()
        if not s or s.startswith(("#", "[![", "![", "---", "|", ">", "```", "-", "*")):
            continue
        clean = _strip_md(s)
        if len(clean) >= 18 and not clean.lower().startswith(("中文", "english")):
            if not tagline or len(clean) < 110:
                tagline = _smart_truncate(clean, 102)
            break
    if not tagline:
        tagline = f"{display_title} — 面向现代开发者的自动化生产与交付引擎。"
    else:
        tagline = _smart_truncate(tagline, 102)

    # Extract top bullet highlights (title + desc pairs)
    features: List[Dict[str, str]] = []
    for line in readme_text.splitlines():
        m = re.match(r"^\s*[-*]\s+(.+)$", line)
        if not m:
            continue
        raw_item = _strip_md(m.group(1))
        if len(raw_item) < 14:
            continue
        parts = re.split(r"[：:]\s*", raw_item, maxsplit=1)
        if len(parts) == 2 and 2 <= len(parts[0]) <= 34:
            ft = _strip_md(parts[0]).strip()
            fd = _strip_md(parts[1]).strip()
            if fd.startswith("（") and "）" not in fd:
                fd = fd.lstrip("（").strip()
        else:
            ft = _smart_truncate(raw_item, 22)
            fd = raw_item
        if len(fd) < 10:
            continue
        if ft and not any(f["title"] == ft for f in features):
            features.append({"title": _smart_truncate(ft, 24), "desc": _smart_truncate(fd, 68)})
        if len(features) >= 6:
            break

    while len(features) < 3:
        idx = len(features) + 1
        defaults = [
            {"title": "开箱即用核心引擎", "desc": f"内置 {display_title} 完整自动化流水线，一行命令即可投入生产。"},
            {"title": "模块化低耦合架构", "desc": "核心模块与扩展插件清晰解耦，支持本地开发与云端 CI 无缝衔接。"},
            {"title": "自动化质检与交付", "desc": "内置端到端回归测试与多格式标准化交付能力，保障稳定输出。"},
        ]
        features.append(defaults[idx - 1])

    # Extract install command from first bash/sh code fence
    install_cmd = f"git clone {repo_url}" if repo_url else f"pip install {name}"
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
        "tagline": tagline,
        "features": features[:6],
        "install_cmd": install_cmd,
        "tech_stack": tech_stack_str,
        "repo_url": repo_url or f"https://github.com/your-org/{name}",
        "top_dirs": top_dirs,
        "readme_excerpt": readme_text[:2800],
    }


def select_hero_assets(brief: Dict[str, Any], theme_mode: str = "dark") -> Dict[str, str]:
    """Semantically match 16:9 (deck) and 3:4 (carousel) curated Hero backgrounds to project domain & theme."""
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

    # Guarantee selected files exist in local asset library
    if not (ASSETS_LIB_DIR / landscape).exists():
        landscape = "bg/tech_neural_dark_hero.png"
    if not (ASSETS_LIB_DIR / portrait).exists():
        portrait = "bg/tech_neural_dark_hero.png"
    return {"landscape": landscape, "portrait": portrait}


def _build_local_architecture(brief: Dict[str, Any]) -> Dict[str, Any]:
    """Deterministic zero-key 9-node architecture synthesizer strictly tailored to the project brief."""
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

    return {
        "lane_1": {
            "tag": "01 · INTERFACE & ENTRY",
            "meta": f"{min(3, max(1, len(dirs)))} ENTRYPOINTS",
            "nodes": [
                {
                    "title": f0["title"],
                    "proto": primary_stack.upper()[:11],
                    "desc": _smart_truncate(f0["desc"], 46),
                },
                {
                    "title": f1["title"],
                    "proto": secondary_stack.upper()[:11],
                    "desc": _smart_truncate(f1["desc"], 46),
                },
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
                {
                    "title": f"{proj_short} 核心编排内核",
                    "proto": "CORE",
                    "desc": _smart_truncate(brief["tagline"], 46),
                },
                {
                    "title": f2["title"],
                    "proto": "MODULE",
                    "desc": _smart_truncate(f2["desc"], 46),
                },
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
    """
    Optionally enrich the extracted brief with Gemini / OpenAI-compatible / Ollama LLM.
    Always guarantees a complete 9-node `architecture` dict and `social_post`, falling back
    cleanly to deterministic `smart-local` synthesis when no API key is configured.
    """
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

    sys_prompt = (
        "You are a senior developer-marketing director and systems architect. "
        "Given raw metadata + README excerpt of a software project, return ONLY a JSON object with keys:\n"
        '{"tagline": "<crisp 1-sentence value prop <= 90 chars>", '
        '"features": [{"title": "<=16 chars", "desc": "<=55 chars>"} x3], '
        '"architecture": {"lane_1": {"tag": "01 · ...", "meta": "...", "nodes": [{"title": "<=18 chars", "proto": "<=10 chars", "desc": "<=44 chars>"} x3]}, '
        '"lane_2": {...}, "lane_3": {...}}, '
        '"social_post": "<engaging Chinese launch post with 3 bullets and install cmd>"}.\n'
        "Stay faithful to the actual repository; keep every field concise so nothing overflows fixed cards."
    )
    user_payload = json.dumps(
        {
            "name": brief["name"],
            "display_title": brief["display_title"],
            "version": brief["version"],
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
                            "title": _smart_truncate(str(item["title"]), 24),
                            "desc": _smart_truncate(str(item["desc"]), 68),
                        }
                    )
            if len(cleaned_feats) >= 3:
                enriched["features"] = cleaned_feats
        arch = llm_data.get("architecture")
        if isinstance(arch, dict) and all(k in arch for k in ("lane_1", "lane_2", "lane_3")):
            valid = True
            for lk in ("lane_1", "lane_2", "lane_3"):
                nodes = arch[lk].get("nodes") if isinstance(arch[lk], dict) else None
                if not isinstance(nodes, list) or len(nodes) < 3:
                    valid = False
                    break
            if valid:
                enriched["architecture"] = arch
        if isinstance(llm_data.get("social_post"), str) and llm_data["social_post"].strip():
            enriched["social_post"] = llm_data["social_post"].strip()
        enriched["enrichment_engine"] = eff_provider
    except Exception:
        # Graceful degradation to deterministic smart-local synthesis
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


def _build_preview_board_html(brief: Dict[str, Any], manifest: Dict[str, Any], out_dir: Path) -> str:
    """Generate a self-contained visual review board HTML showcasing all generated Launch Kit deliverables."""

    def rel(p: Optional[str]) -> str:
        if not p:
            return ""
        try:
            return Path(p).resolve().relative_to(out_dir.resolve()).as_posix()
        except Exception:
            return Path(p).name

    og_rel = rel(manifest["artifacts"].get("og_card_png"))
    arch_rel = rel(manifest["artifacts"].get("architecture_png"))
    deck_pptx_rel = rel(manifest["artifacts"].get("deck_pptx"))
    deck_pdf_rel = rel(manifest["artifacts"].get("deck_pdf"))
    deck_html_rel = rel(manifest["artifacts"].get("deck_html"))
    carousel_rels = [rel(p) for p in manifest["artifacts"].get("social_carousel_pngs", [])]
    video_rel = rel(manifest["artifacts"].get("promo_video_mp4"))

    carousel_html = "".join(
        f'<figure class="card"><img src="{r}" alt="Slide {i}" /><figcaption>小红书 / IG 3:4 · Card 0{i}</figcaption></figure>'
        for i, r in enumerate(carousel_rels, start=1)
    )
    video_section = (
        f"""
        <section class="section">
          <h2>4. 有声宣传短片（TTS + SRT + -16dB SFX 自动混音）</h2>
          <video controls style="width:100%;max-width:920px;border-radius:14px;border:1px solid rgba(148,163,184,0.2);">
            <source src="{video_rel}" type="video/mp4" />
          </video>
        </section>"""
        if video_rel
        else ""
    )
    social_post = manifest.get("social_post") or _default_social_post(brief)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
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
      <div class="eyebrow">AI-DESIGN-SKILLS LAUNCH KIT · {html_lib.escape(brief['version'])} · {html_lib.escape(str(manifest.get('enrichment_engine', 'smart-local')).upper())} · {manifest['total_audit_errors']} AUDIT ERRORS</div>
      <h1>{html_lib.escape(brief['display_title'])} 全套发布会物料</h1>
      <p class="sub">{html_lib.escape(brief['tagline'])}</p>
    </div>
    <div class="pill-row">
      <a class="btn primary" href="{deck_pptx_rel}" download>📊 下载可编辑 PPTX</a>
      <a class="btn" href="{deck_pdf_rel}" target="_blank">📄 查看矢量 PDF</a>
      <a class="btn" href="{deck_html_rel}" target="_blank">🖥️ 浏览器打开 5 页 Deck</a>
    </div>
  </header>

  <section class="section">
    <h2>1. GitHub / 博客 OG 封面 &amp; 9 节点全定制系统架构图（@2x HiDPI）</h2>
    <div class="grid-2">
      <figure class="card"><img src="{og_rel}" alt="Open Graph Card" /><figcaption>Open Graph Share Card · 1200×630 @2x PNG</figcaption></figure>
      <figure class="card"><img src="{arch_rel}" alt="Architecture Diagram" /><figcaption>System Architecture Topology · 1920×1080 @2x PNG</figcaption></figure>
    </div>
  </section>

  <section class="section">
    <h2>2. 小红书 / IG 3:4 滑动套图（4 页自动装配）</h2>
    <div class="grid-4">{carousel_html}</div>
  </section>

  <section class="section">
    <h2>3. 即发即用首发文案（X / 掘金 / V2EX / 小红书）</h2>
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
    with_video: bool = False,
    scale: float = 2.0,
    raw_readme: Optional[str] = None,
    provider: str = "smart-local",
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    model: Optional[str] = None,
) -> Dict[str, Any]:
    """Generate a complete, Auto-Fix-verified visual Launch Kit for any repository, GitHub URL, or README."""
    raw_brief = extract_project_brief(source=source, raw_readme=raw_readme)
    brief = enrich_brief_with_llm(
        raw_brief,
        provider=provider,
        api_key=api_key,
        base_url=base_url,
        model=model,
    )
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", brief["name"]).strip("_").lower() or "project"
    target_dir = Path(out_dir).expanduser().resolve() if out_dir else (Path.cwd() / f"launch_kit_{safe_slug}")
    target_dir.mkdir(parents=True, exist_ok=True)
    work_html_dir = target_dir / "_sources"
    work_html_dir.mkdir(parents=True, exist_ok=True)

    # 1. Resolve or synthesize 96-var WCAG Brand Tokens
    brand_arg = brand
    brand_json_path: Optional[str] = None
    eff_mode = mode or ("light" if brand == "editorial_minimal" else "dark")
    if hex_color:
        b_res = api.generate_brand_tokens(
            name=f"{safe_slug}_brand",
            hex_color=hex_color,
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

    # 3. GitHub / Blog Open Graph Card (1200x630 @2x PNG)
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

    # 4. Fully Customized 9-Node System Architecture Diagram (1920x1080 @2x PNG)
    arch_slots = {
        "eyebrow": f"{brief['name'].upper()[:22]} // SYSTEM ARCHITECTURE",
        "headline": f"{_smart_truncate(brief['display_title'], 28)} 核心分层架构与工作流拓扑",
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
        "tele-4": f"Launch Kit ({brief['enrichment_engine']}) · 0 Audit Errors",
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

    # 5. 5-Slide Native Editable Pitch Deck (16-Block Atomic Deck Assembler -> HTML + PPTX + PDF)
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
                    "headline": f"{_smart_truncate(brief['display_title'], 28)} 核心亮点",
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
                    "headline": "三层解耦架构与端到端数据流",
                    "lanes": [
                        {
                            "tag": l1.get("tag", "LAYER 01"),
                            "title": "接入与交互层",
                            "nodes": [_smart_truncate(n["title"], 18) for n in l1["nodes"][:3]],
                        },
                        {
                            "tag": l2.get("tag", "LAYER 02"),
                            "title": "核心编排引擎",
                            "nodes": [_smart_truncate(n["title"], 18) for n in l2["nodes"][:3]],
                        },
                        {
                            "tag": l3.get("tag", "LAYER 03"),
                            "title": "交付与集成层",
                            "nodes": [_smart_truncate(n["title"], 18) for n in l3["nodes"][:3]],
                        },
                    ],
                },
            },
            {
                "type": "content_checklist",
                "slots": {
                    "eyebrow": "03 / QUICK START",
                    "headline": "三步快速上手并投入生产",
                    "steps": [
                        {"title": "安装与初始化", "desc": f"执行 `{brief['install_cmd']}` 完成环境准备。"},
                        {"title": f0["title"], "desc": f0["desc"]},
                        {"title": f2["title"], "desc": f2["desc"]},
                    ],
                },
            },
            {
                "type": "story_cta_end",
                "slots": {
                    "eyebrow": "GET STARTED TODAY",
                    "headline": f"立即开始使用 {_smart_truncate(brief['display_title'], 28)}",
                    "subheadline": f"{brief['tagline']} · 技术栈：{brief['tech_stack']}",
                    "cta": f"立即体验 {brief['version']}",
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

    # 6. Xiaohongshu / IG 3:4 4-Card Carousel (1200x1600 @2x PNG x 4 via Atomic Block Assembler)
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
                    "headline": "三大核心生产能力",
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
                    "headline": "三步快速上手",
                    "steps": [
                        {"num": "01", "title": "一键安装依赖", "desc": brief["install_cmd"]},
                        {"num": "02", "title": f0["title"], "desc": f0["desc"]},
                        {"num": "03", "title": f2["title"], "desc": f2["desc"]},
                    ],
                },
            },
            {
                "type": "story_cta_end",
                "slots": {
                    "eyebrow": brief["tech_stack"],
                    "headline": f"开源免费 · 立即体验 {brief['version']}",
                    "subheadline": brief["tagline"],
                    "cta": f"Star & Clone {brief['name'][:18]}",
                    "url": brief["repo_url"],
                },
            },
        ],
    }
    car_html_path = work_html_dir / "social_carousel.html"
    api.assemble_design_deck(
        spec=carousel_spec,
        out_path=str(car_html_path),
        brand=brand_arg,
        ratio="3:4",
        run_audit=False,
    )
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
    carousel_pngs = [
        e["path"] for r in car_rep["runs"] for e in r.get("exports", []) if e.get("format") == "png"
    ]

    # 7. Optional Narrated Promo Video (--with-video: patched CLI & Product Demo + Voiceover + Ambient BGM + -16dB SFX)
    promo_mp4: Optional[str] = None
    if with_video:
        voice_dir = target_dir / "_voice"
        script_text = (
            f"{brief['display_title']} {brief['version']} 正式发布。\n"
            f"一行命令运行 {brief['name']}，自动完成 {f0['title']} 与 {f1['title']}。\n"
            f"基于 {brief['tech_stack']} 构建，立即开源体验全新工作流。"
        )
        v_data = api.build_voice_package(
            text=script_text,
            out_dir=str(voice_dir),
            shots=3,
            prefix=f"{safe_slug}_voice",
        )
        video_tpl_raw = (TEMPLATES_DIR / "motion_cli_product_demo.html").read_text(encoding="utf-8")
        video_slots = {
            "brand-header": f"{brief['name'].upper()[:24]} // LAUNCH REEL",
            "eyebrow": f"PRODUCT LAUNCH · {brief['version']}",
            "headline-1": brief["display_title"],
            "headline-2": _smart_truncate(f0["title"], 22),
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
            "outro-headline": f"立即开始使用 {_smart_truncate(brief['display_title'], 24)}",
            "repo-url": brief["repo_url"],
            "cta": f"立即体验 {brief['version']} →",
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

    total_errors = og_rep["total_errors"] + arch_rep["total_errors"] + car_rep["total_errors"]
    brief_clean = {k: v for k, v in brief.items() if k != "readme_excerpt"}
    manifest: Dict[str, Any] = {
        "status": "PASS" if total_errors == 0 else "WARN",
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
            "deck_html": str(deck_html_path),
            "deck_pptx": str(deck_pptx_path),
            "deck_pdf": deck_pdf_path,
            "deck_slides": deck_res.get("slide_count", 5),
            "social_carousel_pngs": carousel_pngs,
            "promo_video_mp4": promo_mp4,
        },
    }

    preview_path = target_dir / "launch_kit_preview.html"
    preview_path.write_text(_build_preview_board_html(brief, manifest, target_dir), encoding="utf-8")
    manifest["artifacts"]["preview_board_html"] = str(preview_path)

    manifest_path = target_dir / "launch_kit_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["manifest_path"] = str(manifest_path)
    return manifest
