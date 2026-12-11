"""
Core Playwright DOM + Pixel-Level Visual Auditor, Multi-Round Auto-Fix Runner,
and Multi-Format (PNG / Vector PDF / Editable PPTX) Exporter backed by BrowserPool.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

from ..browser import get_browser_pool
from ..js import load_js
from ..plugins import plugins
from ..tokens import APPLY_BRAND_TOKENS_JS, MULTI_SIZE_PRESETS, load_brand_tokens, parse_size
from .pixel import run_pixel_level_audit

HEALABLE_WARNING_CODES = {
    "PIXEL_LOW_CONTRAST",
    "PIXEL_HIGH_VARIANCE_BG",
    "UNPROTECTED_TEXT_OVER_IMAGE",
    "AP19_IMAGE_BLEED",
    "HEADLINE_LOOSE_LEADING",
    "BODY_TIGHT_LEADING",
    "ULTRA_THIN_WEIGHT",
    "LINE_MEASURE_TOO_WIDE",
    "ICON_OVERSCALED",
}


SLIDE_SELECTOR = ".slide-page[data-slide], .carousel-slide[data-slide], [data-slide]"


def resolve_layout_mode(layout_mode: Optional[str], full_page: bool = False) -> str:
    if layout_mode is not None:
        normalized = layout_mode.strip().lower()
        if normalized not in ("poster", "web"):
            raise ValueError(f"Invalid layout_mode {layout_mode!r}: expected 'poster' or 'web'.")
        return normalized
    return "web" if full_page else "poster"


def parse_click_selectors(click_selectors: Optional[Any]) -> List[str]:
    if not click_selectors:
        return []
    if isinstance(click_selectors, str):
        return [s.strip() for s in click_selectors.split(",") if s.strip()]
    if isinstance(click_selectors, (list, tuple)):
        return [str(s).strip() for s in click_selectors if str(s).strip()]
    return []


def _strip_internal_uids(report: Dict[str, Any]) -> None:
    for bucket in ("errors", "warnings"):
        for item in report.get(bucket, []):
            item.pop("_uid", None)
            item.pop("_uid_a", None)


def _run_audit_pass(
    page,
    width: int,
    height: int,
    scale: float,
    safe_margin_pct: float,
    ratio_tag: str,
    network_status: Dict[str, int],
    failed_requests: List[Dict[str, Any]],
    layout_mode: str = "poster",
    full_page: bool = False,
) -> Tuple[Dict[str, Any], bytes]:
    capture_full = bool(full_page and layout_mode == "web")
    if capture_full:
        try:
            page.evaluate("() => window.scrollTo(0, 0)")
        except Exception:
            pass
    report: Dict[str, Any] = page.evaluate(
        load_js("audit.js"),
        {
            "safeMarginPct": safe_margin_pct,
            "viewportW": width,
            "viewportH": height,
            "networkStatusMap": network_status,
            "layoutMode": layout_mode,
            "fullPage": capture_full,
        },
    )

    for bg_url in report.get("bg_urls", []):
        parsed = urlparse(bg_url)
        if parsed.scheme == "file":
            local_p = Path(unquote(parsed.path))
            if not local_p.exists():
                report["errors"].append(
                    {
                        "code": "BROKEN_LOCAL_BG_IMAGE",
                        "category": "media",
                        "selector": "css-background",
                        "message": f"Local CSS background-image file does not exist: {local_p}",
                        "details": {"url": bg_url},
                    }
                )
    report["viewport"]["device_scale_factor"] = scale
    report["viewport"]["layout_mode"] = layout_mode
    report["viewport"]["full_page"] = capture_full
    report["ratio"] = ratio_tag
    report["network_notes"] = [
        fr for fr in failed_requests if fr.get("resource_type") not in ("image", "media")
    ]
    for fr in failed_requests:
        if fr.get("resource_type") == "image":
            already = any(
                e.get("details", {}).get("src") == fr["url"]
                or e.get("details", {}).get("url") == fr["url"]
                for e in report["errors"]
            )
            if not already:
                report["errors"].append(
                    {
                        "code": "IMAGE_REQUEST_FAILED",
                        "category": "media",
                        "selector": "network",
                        "message": f"Image request failed: {fr['url']} ({fr.get('failure')})",
                        "details": fr,
                    }
                )
    report["summary"]["error_count"] = len(report["errors"])
    report["status"] = "PASS" if report["summary"]["error_count"] == 0 else "FAIL"

    audit_png_bytes = page.screenshot(type="png", full_page=capture_full)
    pixel_logical_w = int(report["viewport"].get("audit_width") or width) if capture_full else width
    pixel_logical_h = int(report["viewport"].get("audit_height") or height) if capture_full else height
    run_pixel_level_audit(
        png_bytes=audit_png_bytes,
        logical_w=pixel_logical_w,
        logical_h=pixel_logical_h,
        report=report,
    )
    plugins.run_audit_rules(report, audit_png_bytes, pixel_logical_w, pixel_logical_h)
    return report, audit_png_bytes


def audit_and_render_single(
    browser,
    input_path: Path,
    width: int,
    height: int,
    scale: float,
    safe_margin_pct: float,
    brand_tokens: Optional[Dict[str, Any]],
    query_string: Optional[str],
    export_formats: List[str],
    force_export: bool,
    out_dir: Path,
    file_prefix: str,
    ratio_tag: str,
    full_page: bool,
    timeout_ms: int,
    auto_fix: bool = False,
    max_fix_rounds: int = 3,
    fixed_html_out: Optional[Path] = None,
    layout_mode: Optional[str] = None,
    click_selectors: Optional[Any] = None,
) -> Dict[str, Any]:
    effective_layout_mode = resolve_layout_mode(layout_mode, full_page)
    parsed_click_selectors = parse_click_selectors(click_selectors)
    context = browser.new_context(
        viewport={"width": width, "height": height},
        device_scale_factor=scale,
    )
    page = context.new_page()

    network_status: Dict[str, int] = {}
    failed_requests: List[Dict[str, Any]] = []

    def on_response(resp) -> None:
        network_status[resp.url] = resp.status

    def on_request_failed(req) -> None:
        network_status[req.url] = 0
        failed_requests.append(
            {"url": req.url, "resource_type": req.resource_type, "failure": req.failure}
        )

    page.on("response", on_response)
    page.on("requestfailed", on_request_failed)

    file_url = input_path.resolve().as_uri()
    if query_string:
        file_url = f"{file_url}?{query_string.lstrip('?')}"

    page.goto(file_url, wait_until="domcontentloaded", timeout=timeout_ms)
    try:
        page.wait_for_load_state("networkidle", timeout=min(timeout_ms, 5000))
    except Exception:
        pass

    if brand_tokens is not None:
        page.evaluate(APPLY_BRAND_TOKENS_JS, brand_tokens)

    page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
    page.wait_for_timeout(120)

    report, viewport_png_bytes = _run_audit_pass(
        page=page,
        width=width,
        height=height,
        scale=scale,
        safe_margin_pct=safe_margin_pct,
        ratio_tag=ratio_tag,
        network_status=network_status,
        failed_requests=failed_requests,
        layout_mode=effective_layout_mode,
        full_page=full_page,
    )

    if auto_fix:
        initial_errors = report["summary"]["error_count"]
        initial_warnings = report["summary"]["warning_count"]
        fix_trace: List[Dict[str, Any]] = []
        autofix_js = load_js("autofix.js")

        for round_idx in range(1, max(1, max_fix_rounds) + 1):
            actionable = list(report["errors"]) + [
                w for w in report["warnings"] if w.get("code") in HEALABLE_WARNING_CODES
            ]
            if not actionable:
                break

            err_before = report["summary"]["error_count"]
            warn_before = report["summary"]["warning_count"]
            applied = page.evaluate(
                autofix_js,
                {
                    "issues": actionable,
                    "safeMarginPct": safe_margin_pct,
                    "viewportW": width,
                    "viewportH": height,
                },
            )
            if not applied:
                break

            page.evaluate(
                "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
            )
            page.wait_for_timeout(50)

            report, viewport_png_bytes = _run_audit_pass(
                page=page,
                width=width,
                height=height,
                scale=scale,
                safe_margin_pct=safe_margin_pct,
                ratio_tag=ratio_tag,
                network_status=network_status,
                failed_requests=failed_requests,
                layout_mode=effective_layout_mode,
                full_page=full_page,
            )
            fix_trace.append(
                {
                    "round": round_idx,
                    "actions_applied": applied,
                    "errors_before": err_before,
                    "errors_after": report["summary"]["error_count"],
                    "warnings_before": warn_before,
                    "warnings_after": report["summary"]["warning_count"],
                }
            )

        healed_path_str: Optional[str] = None
        healed_html_str: Optional[str] = None
        if fixed_html_out is not None:
            page.evaluate(
                "() => document.querySelectorAll('[data-ads-uid]').forEach((el) => el.removeAttribute('data-ads-uid'))"
            )
            healed_html_str = "<!DOCTYPE html>\n" + page.evaluate(
                "() => document.documentElement.outerHTML"
            )
            fixed_html_out.parent.mkdir(parents=True, exist_ok=True)
            fixed_html_out.write_text(healed_html_str, encoding="utf-8")
            healed_path_str = str(fixed_html_out.resolve())

        report["auto_fix"] = {
            "enabled": True,
            "rounds_executed": len(fix_trace),
            "initial_errors": initial_errors,
            "final_errors": report["summary"]["error_count"],
            "initial_warnings": initial_warnings,
            "final_warnings": report["summary"]["warning_count"],
            "healed": report["summary"]["error_count"] == 0
            and (initial_errors > 0 or report["summary"]["warning_count"] < initial_warnings),
            "fixed_html_path": healed_path_str,
            "trace": fix_trace,
        }

    _strip_internal_uids(report)

    exports: List[Dict[str, Any]] = []
    should_export = bool(export_formats) and (force_export or report["status"] == "PASS")
    if should_export:
        out_dir.mkdir(parents=True, exist_ok=True)
        safe_ratio = ratio_tag.replace(":", "x")
        stem = f"{file_prefix}_{safe_ratio}_{width}x{height}"

        if "png" in export_formats:
            png_path = out_dir / f"{stem}_@{int(scale) if float(scale).is_integer() else scale}x.png"
            if (not full_page) or (full_page and effective_layout_mode == "web"):
                png_path.write_bytes(viewport_png_bytes)
            else:
                page.screenshot(path=str(png_path), full_page=True, type="png")
            exports.append(
                {
                    "format": "png",
                    "ratio": ratio_tag,
                    "logical_size": f"{width}x{height}",
                    "pixel_size": f"{int(width * scale)}x{int(height * scale)}",
                    "path": str(png_path.resolve()),
                }
            )

        if "pdf" in export_formats:
            pdf_path = out_dir / f"{stem}.pdf"
            page.emulate_media(media="screen")
            page.pdf(
                path=str(pdf_path),
                width=f"{width}px",
                height=f"{height}px",
                print_background=True,
                margin={"top": "0px", "right": "0px", "bottom": "0px", "left": "0px"},
                prefer_css_page_size=False,
            )
            exports.append(
                {
                    "format": "pdf",
                    "ratio": ratio_tag,
                    "logical_size": f"{width}x{height}",
                    "vector_preserved": True,
                    "path": str(pdf_path.resolve()),
                }
            )

    report["exports"] = exports

    # Optional post-pass interactive trigger re-audit (`--click-selectors "<css1>,<css2>"`):
    # clicks each trigger sequentially (e.g. cart drawer, risk drawer, confirm modal) and re-audits
    # the opened overlay/drawer for contrast, overlap, and overflow.
    if parsed_click_selectors:
        existing_err_keys = {
            (e.get("code"), e.get("selector"), e.get("message")) for e in report.get("errors", [])
        }
        existing_warn_keys = {
            (w.get("code"), w.get("selector"), w.get("message")) for w in report.get("warnings", [])
        }
        interactive_audits: List[Dict[str, Any]] = []
        click_timeout = min(timeout_ms, 3500)

        for sel in parsed_click_selectors:
            loc = page.locator(sel).first
            if loc.count() == 0:
                not_found_err = {
                    "code": "CLICK_SELECTOR_NOT_FOUND",
                    "category": "interaction",
                    "selector": sel,
                    "interaction_selector": sel,
                    "message": f"Interactive audit trigger selector not found in DOM: {sel}",
                }
                interactive_audits.append(
                    {
                        "selector": sel,
                        "clicked": False,
                        "status": "FAIL",
                        "error_count": 1,
                        "warning_count": 0,
                        "errors": [not_found_err],
                        "warnings": [],
                    }
                )
                report["errors"].append(not_found_err)
                continue

            click_error: Optional[str] = None
            try:
                loc.click(timeout=click_timeout)
            except Exception as first_exc:
                # If an earlier drawer/modal backdrop intercepted pointer events, dismiss via Escape and retry once.
                try:
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(160)
                    loc.click(timeout=click_timeout)
                except Exception as retry_exc:
                    click_error = f"{first_exc} (after Escape retry: {retry_exc})"

            if click_error is not None:
                fail_err = {
                    "code": "CLICK_SELECTOR_FAILED",
                    "category": "interaction",
                    "selector": sel,
                    "interaction_selector": sel,
                    "message": f"Failed to click interactive trigger {sel}: {click_error}",
                }
                interactive_audits.append(
                    {
                        "selector": sel,
                        "clicked": False,
                        "status": "FAIL",
                        "error_count": 1,
                        "warning_count": 0,
                        "errors": [fail_err],
                        "warnings": [],
                    }
                )
                report["errors"].append(fail_err)
                continue

            page.evaluate("() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))")
            page.wait_for_timeout(280)

            click_rep, _ = _run_audit_pass(
                page=page,
                width=width,
                height=height,
                scale=scale,
                safe_margin_pct=safe_margin_pct,
                ratio_tag=f"{ratio_tag}[click:{sel}]",
                network_status=network_status,
                failed_requests=failed_requests,
                layout_mode=effective_layout_mode,
                full_page=False,
            )
            _strip_internal_uids(click_rep)

            new_errors: List[Dict[str, Any]] = []
            for err in click_rep.get("errors", []):
                key = (err.get("code"), err.get("selector"), err.get("message"))
                if key not in existing_err_keys:
                    existing_err_keys.add(key)
                    tagged = {**err, "interaction_selector": sel}
                    report["errors"].append(tagged)
                    new_errors.append(tagged)

            new_warnings: List[Dict[str, Any]] = []
            for warn in click_rep.get("warnings", []):
                key = (warn.get("code"), warn.get("selector"), warn.get("message"))
                if key not in existing_warn_keys:
                    existing_warn_keys.add(key)
                    tagged = {**warn, "interaction_selector": sel}
                    report["warnings"].append(tagged)
                    new_warnings.append(tagged)

            interactive_audits.append(
                {
                    "selector": sel,
                    "clicked": True,
                    "status": click_rep["status"],
                    "error_count": len(click_rep.get("errors", [])),
                    "warning_count": len(click_rep.get("warnings", [])),
                    "new_error_count": len(new_errors),
                    "new_warning_count": len(new_warnings),
                    "checked_text_elements": click_rep["summary"].get("checked_text_elements", 0),
                    "pixel_contrast_checked": click_rep["summary"].get("pixel_contrast_checked", 0),
                    "errors": click_rep.get("errors", []),
                    "warnings": click_rep.get("warnings", []),
                }
            )

        report["interactive_audits"] = interactive_audits
        report["summary"]["error_count"] = len(report["errors"])
        report["summary"]["warning_count"] = len(report["warnings"])
        report["summary"]["interactive_triggers_checked"] = len(interactive_audits)
        report["status"] = "PASS" if report["summary"]["error_count"] == 0 else "FAIL"

    context.close()
    return report


def audit_and_render(
    input_path: Path,
    size: str = "1920x1080",
    scale: float = 2.0,
    brand: Optional[str] = None,
    query_string: Optional[str] = None,
    export_formats: Optional[str] = None,
    auto_export: bool = False,
    multi_size: Optional[str] = None,
    out_dir: Optional[Path] = None,
    prefix: Optional[str] = None,
    safe_margin_pct: float = 6.0,
    all_slides: bool = False,
    full_page: bool = False,
    timeout_ms: int = 15000,
    auto_fix: bool = False,
    max_fix_rounds: int = 3,
    fixed_html_out: Optional[Path] = None,
    use_pool: bool = True,
    layout_mode: Optional[str] = None,
    click_selectors: Optional[Any] = None,
) -> Dict[str, Any]:
    input_path = Path(input_path).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    effective_layout_mode = resolve_layout_mode(layout_mode, full_page)

    brand_tokens = load_brand_tokens(brand)
    resolved_out_dir = (
        Path(out_dir).expanduser().resolve() if out_dir else input_path.parent / "exports"
    )
    resolved_prefix = prefix or input_path.stem
    resolved_fixed_out = Path(fixed_html_out).expanduser().resolve() if fixed_html_out else None

    targets: List[Tuple[str, int, int]] = []
    if multi_size:
        for item in [s.strip() for s in multi_size.split(",") if s.strip()]:
            if item in MULTI_SIZE_PRESETS:
                w, h = MULTI_SIZE_PRESETS[item]
            else:
                w, h = parse_size(item)
            targets.append((item, w, h))
    else:
        w, h = parse_size(size)
        targets.append((size, w, h))

    explicit_formats: List[str] = []
    if export_formats:
        explicit_formats = [f.strip().lower() for f in export_formats.split(",") if f.strip()]
    elif auto_export or multi_size:
        explicit_formats = ["png"]
    force_export = bool(export_formats)

    def _execute(browser) -> List[Dict[str, Any]]:
        runs: List[Dict[str, Any]] = []
        slide_ids: List[Optional[str]] = [None]
        if all_slides:
            probe_ctx = browser.new_context(viewport={"width": targets[0][1], "height": targets[0][2]})
            probe_page = probe_ctx.new_page()
            probe_page.goto(input_path.as_uri(), wait_until="domcontentloaded", timeout=timeout_ms)
            found_slides = probe_page.evaluate(
                """(sel) => {
                    const seen = new Set();
                    const ids = [];
                    for (const el of document.querySelectorAll(sel)) {
                        const val = (el.getAttribute('data-slide') || '').trim();
                        if (!val || seen.has(val)) continue;
                        seen.add(val);
                        ids.push(val);
                    }
                    return ids;
                }""",
                SLIDE_SELECTOR,
            )
            probe_ctx.close()
            if found_slides:
                slide_ids = found_slides

        for ratio_tag, tw, th in targets:
            for slide_id in slide_ids:
                qs = query_string
                run_prefix = resolved_prefix
                run_ratio = ratio_tag
                run_formats = list(explicit_formats)
                if slide_id is not None:
                    qs = f"{qs}&slide={slide_id}" if qs else f"slide={slide_id}"
                    run_prefix = f"{resolved_prefix}_slide{slide_id}"
                    run_ratio = f"{ratio_tag}_slide{slide_id}"
                    run_formats = [f for f in explicit_formats if f not in ("pdf", "pptx")]

                rep = audit_and_render_single(
                    browser=browser,
                    input_path=input_path,
                    width=tw,
                    height=th,
                    scale=scale,
                    safe_margin_pct=safe_margin_pct,
                    brand_tokens=brand_tokens,
                    query_string=qs,
                    export_formats=run_formats,
                    force_export=force_export,
                    out_dir=resolved_out_dir,
                    file_prefix=run_prefix,
                    ratio_tag=run_ratio,
                    full_page=full_page,
                    timeout_ms=timeout_ms,
                    auto_fix=auto_fix,
                    max_fix_rounds=max_fix_rounds,
                    fixed_html_out=resolved_fixed_out,
                    layout_mode=effective_layout_mode,
                    click_selectors=click_selectors,
                )
                runs.append(rep)

            if all_slides and len(slide_ids) > 1 and "pdf" in explicit_formats:
                all_passed = all(r["status"] == "PASS" for r in runs)
                if force_export or all_passed:
                    pdf_rep = audit_and_render_single(
                        browser=browser,
                        input_path=input_path,
                        width=tw,
                        height=th,
                        scale=scale,
                        safe_margin_pct=safe_margin_pct,
                        brand_tokens=brand_tokens,
                        query_string=query_string,
                        export_formats=["pdf"],
                        force_export=True,
                        out_dir=resolved_out_dir,
                        file_prefix=resolved_prefix,
                        ratio_tag=f"{ratio_tag}_deck_pdf",
                        full_page=False,
                        timeout_ms=timeout_ms,
                        layout_mode=effective_layout_mode,
                    )
                    runs.append(pdf_rep)

            if "pptx" in explicit_formats:
                all_passed = all(r["status"] == "PASS" for r in runs)
                if force_export or all_passed:
                    from ..exporters.pptx import export_html_to_pptx

                    pptx_path = resolved_out_dir / f"{resolved_prefix}_{ratio_tag.replace(':', 'x')}_{tw}x{th}.pptx"
                    pptx_res = export_html_to_pptx(
                        input_path=input_path,
                        output_path=pptx_path,
                        width=tw,
                        height=th,
                        brand=brand,
                        query_string=query_string,
                        all_slides=all_slides or (len(slide_ids) > 1),
                        timeout_ms=timeout_ms,
                        browser=browser,
                    )
                    runs[-1].setdefault("exports", []).append(
                        {
                            "format": "pptx",
                            "ratio": ratio_tag,
                            "logical_size": f"{tw}x{th}",
                            "editable_textboxes": pptx_res["total_editable_textboxes"],
                            "slides_exported": pptx_res["slides_exported"],
                            "path": pptx_res["pptx_path"],
                        }
                    )
        return runs

    if use_pool:
        runs = get_browser_pool().run(_execute)
    else:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            try:
                br = p.chromium.launch(headless=True)
            except Exception:
                br = p.chromium.launch(channel="chromium", headless=True)
            try:
                runs = _execute(br)
            finally:
                br.close()

    overall_errors = sum(r["summary"]["error_count"] for r in runs)
    overall_warnings = sum(r["summary"]["warning_count"] for r in runs)
    return {
        "input": str(input_path),
        "brand_override": brand,
        "layout_mode": effective_layout_mode,
        "overall_status": "PASS" if overall_errors == 0 else "FAIL",
        "total_errors": overall_errors,
        "total_warnings": overall_warnings,
        "runs": runs,
    }
