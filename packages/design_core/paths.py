"""Path resolution for shared design_core engine across repository and installed environments."""

from __future__ import annotations

import os
from pathlib import Path


def _resolve_repo_root() -> Path:
    env_root = os.environ.get("ADS_REPO_ROOT")
    if env_root:
        p = Path(env_root).expanduser().resolve()
        if p.exists():
            return p
    # packages/design_core/paths.py -> repo root
    candidate = Path(__file__).resolve().parent.parent.parent
    if (candidate / "skills" / "asset-driven-designer").exists():
        return candidate
    # Fallback to global installed skill directory
    global_skill = Path.home() / ".gemini" / "antigravity" / "skills" / "asset-driven-designer"
    if global_skill.exists():
        return global_skill.parent.parent
    return candidate


REPO_ROOT: Path = _resolve_repo_root()
SKILL_ROOT: Path = (
    REPO_ROOT / "skills" / "asset-driven-designer"
    if (REPO_ROOT / "skills" / "asset-driven-designer").exists()
    else Path.home() / ".gemini" / "antigravity" / "skills" / "asset-driven-designer"
)
SCRIPTS_DIR: Path = SKILL_ROOT / "scripts"
BRANDS_DIR: Path = SKILL_ROOT / "brands"
TEMPLATES_DIR: Path = SKILL_ROOT / "templates"
REFERENCES_DIR: Path = SKILL_ROOT / "references"
LIBRARY_DIR: Path = SKILL_ROOT / "assets" / "library"
DEFAULT_DB_PATH: Path = REFERENCES_DIR / "assets.db"
