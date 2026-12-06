"""
Extensible Plugin Registry for `design_core` v2.0.

Supports zero-invasion registration via decorators or standard Python
`entry_points(group="ai_design_skills.plugins")` across 4 extension points:
  - audit_rules    : fn(report, png_bytes, width, height) -> Optional[List[Dict]]
  - fix_strategies : fn(page, issue, context) -> Optional[Dict]
  - exporters      : fn(input_path, out_dir, **kwargs) -> Dict
  - tts_providers  : fn(text, out_audio_path, **kwargs) -> Dict
"""

from __future__ import annotations

from importlib import metadata
from typing import Any, Callable, Dict, List, Optional


class PluginRegistry:
    def __init__(self) -> None:
        self.audit_rules: Dict[str, Callable[..., Any]] = {}
        self.fix_strategies: Dict[str, Callable[..., Any]] = {}
        self.exporters: Dict[str, Callable[..., Any]] = {}
        self.tts_providers: Dict[str, Callable[..., Any]] = {}
        self._entry_points_loaded = False

    def register_audit_rule(self, name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.audit_rules[name] = fn
            return fn

        return decorator

    def register_fix_strategy(self, error_code: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.fix_strategies[error_code] = fn
            return fn

        return decorator

    def register_exporter(self, format_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.exporters[format_name.lower()] = fn
            return fn

        return decorator

    def register_tts_provider(self, provider_name: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
        def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.tts_providers[provider_name.lower()] = fn
            return fn

        return decorator

    def unregister_audit_rule(self, name: str) -> None:
        self.audit_rules.pop(name, None)

    def unregister_exporter(self, format_name: str) -> None:
        self.exporters.pop(format_name.lower(), None)

    def discover_entry_points(self, group: str = "ai_design_skills.plugins") -> List[str]:
        """Discover and invoke installed third-party plugin entry points once."""
        if self._entry_points_loaded:
            return []
        self._entry_points_loaded = True
        loaded: List[str] = []
        try:
            eps = metadata.entry_points(group=group)
        except Exception:
            return loaded
        for ep in eps:
            try:
                hook = ep.load()
                if callable(hook):
                    hook(self)
                loaded.append(ep.name)
            except Exception:
                continue
        return loaded

    def run_audit_rules(
        self,
        report: Dict[str, Any],
        png_bytes: bytes,
        width: int,
        height: int,
    ) -> None:
        """Execute all registered custom audit rules and merge emitted errors/warnings."""
        self.discover_entry_points()
        for rule_name, rule_fn in list(self.audit_rules.items()):
            findings = rule_fn(report, png_bytes, width, height)
            if not findings:
                continue
            for item in findings:
                severity = str(item.get("severity", "warning")).lower()
                payload = {
                    "code": item.get("code", f"PLUGIN_{rule_name.upper()}"),
                    "category": item.get("category", "plugin"),
                    "selector": item.get("selector", "document"),
                    "message": item.get("message", f"Plugin rule '{rule_name}' triggered."),
                    "details": item.get("details", {}),
                }
                if severity == "error":
                    report["errors"].append(payload)
                else:
                    report["warnings"].append(payload)
        report["summary"]["error_count"] = len(report["errors"])
        report["summary"]["warning_count"] = len(report["warnings"])
        report["status"] = "PASS" if report["summary"]["error_count"] == 0 else "FAIL"

    def summary(self) -> Dict[str, List[str]]:
        self.discover_entry_points()
        return {
            "audit_rules": sorted(self.audit_rules.keys()),
            "fix_strategies": sorted(self.fix_strategies.keys()),
            "exporters": sorted(self.exporters.keys()),
            "tts_providers": sorted(self.tts_providers.keys()),
        }


plugins = PluginRegistry()
