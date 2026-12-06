"""Shared core runtime for the ai-design-skills multi-skill suite."""

from .paths import (
    BRANDS_DIR,
    DEFAULT_DB_PATH,
    LIBRARY_DIR,
    REFERENCES_DIR,
    REPO_ROOT,
    SCRIPTS_DIR,
    SKILL_ROOT,
    TEMPLATES_DIR,
)

__version__ = "1.0.0"

__all__ = [
    "__version__",
    "REPO_ROOT",
    "SKILL_ROOT",
    "SCRIPTS_DIR",
    "BRANDS_DIR",
    "TEMPLATES_DIR",
    "REFERENCES_DIR",
    "LIBRARY_DIR",
    "DEFAULT_DB_PATH",
]
