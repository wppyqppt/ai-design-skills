#!/usr/bin/env python3
"""Deterministic offline frame exporter for any Vol.2 HTML template via window.renderAt(t).

Usage:
  python3 _remotion/render_frames.py 01_kinetic_typography/M01_kinetic_word_slam.html out.mp4
Requires: playwright (`pip install playwright && playwright install chromium`) + ffmpeg.
"""
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    if len(sys.argv) < 3:
        print("Usage: python3 render_frames.py <template.html> <output.mp4>")
        sys.exit(1)

    html_file = Path(sys.argv[1]).resolve()
    out_mp4 = Path(sys.argv[2]).resolve()

    from playwright.sync_api import sync_playwright

    with tempfile.TemporaryDirectory(prefix="motion_frames_") as tmp:
        tmp_dir = Path(tmp)
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width": 1920, "height": 1080})
            page.goto(f"file://{html_file}?headless=1", wait_until="load")
            spec = page.evaluate("() => window.TIMELINE_SPEC")
            fps = int(spec.get("fps", 60))
            duration = float(spec.get("duration", 4.0))
            w = int(spec.get("width", 1920))
            h = int(spec.get("height", 1080))
            page.set_viewport_size({"width": w, "height": h})
            total_frames = int(round(duration * fps))
            stage = page.locator("#stage")
            for f in range(total_frames):
                t = f / fps
                page.evaluate("(ts) => window.renderAt(ts)", t)
                stage.screenshot(path=str(tmp_dir / f"frame_{f:05d}.png"))
            browser.close()

        subprocess.run(
            [
                "ffmpeg", "-y", "-framerate", str(fps),
                "-i", str(tmp_dir / "frame_%05d.png"),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16",
                str(out_mp4),
            ],
            check=True,
        )
    print(f"Exported {out_mp4}")


if __name__ == "__main__":
    main()
