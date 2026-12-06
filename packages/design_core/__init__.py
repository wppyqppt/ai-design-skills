"""Shared core engine for ai-design-skills v2.2."""

from . import api, browser, color, copilot, launch_kit, paths, registry, tokens, wechat_article
from .audit import audit_and_render, run_pixel_level_audit
from .browser import BrowserPool, get_browser_pool
from .copilot import run_design_copilot
from .exporters import export_html_to_pptx
from .launch_kit import extract_project_brief, generate_launch_kit
from .plugins import PluginRegistry, plugins
from .registry import get_template, list_templates, load_template_manifest, sync_docs_bundle
from .wechat_article import markdown_to_wechat_inline_html, render_wechat_article

__version__ = "2.3.0"

__all__ = [
    "__version__",
    "api",
    "audit_and_render",
    "browser",
    "BrowserPool",
    "color",
    "copilot",
    "export_html_to_pptx",
    "extract_project_brief",
    "generate_launch_kit",
    "get_browser_pool",
    "get_template",
    "launch_kit",
    "list_templates",
    "load_template_manifest",
    "markdown_to_wechat_inline_html",
    "paths",
    "PluginRegistry",
    "plugins",
    "registry",
    "render_wechat_article",
    "run_design_copilot",
    "run_pixel_level_audit",
    "sync_docs_bundle",
    "tokens",
    "wechat_article",
]
