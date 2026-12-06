"""Shared core engine for ai-design-skills v2.0."""

from . import api, browser, color, paths, registry, tokens
from .audit import audit_and_render, run_pixel_level_audit
from .browser import BrowserPool, get_browser_pool
from .exporters import export_html_to_pptx
from .plugins import PluginRegistry, plugins
from .registry import get_template, list_templates, load_template_manifest, sync_docs_bundle

__version__ = "2.0.0"

__all__ = [
    "__version__",
    "api",
    "audit_and_render",
    "browser",
    "BrowserPool",
    "color",
    "export_html_to_pptx",
    "get_browser_pool",
    "get_template",
    "list_templates",
    "load_template_manifest",
    "paths",
    "PluginRegistry",
    "plugins",
    "registry",
    "run_pixel_level_audit",
    "sync_docs_bundle",
    "tokens",
]
