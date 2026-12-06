#!/usr/bin/env python3
"""
Asset-Driven Designer — Voiceover SRT/JSON Beat Aligner & Restrained SFX Cue Generator.

Solves the common AI motion pitfall of weak voiceover pacing and repetitive "ding-ding-ding"
transition SFX by:
  1. Parsing .srt / .vtt / .json timed transcripts into exact cue timestamps.
  2. Grouping cues into visual shots anchored on natural speaker breath pauses (>= 0.35s).
  3. Applying subtle visual anticipation (--lead-ms, default 60ms) so kinetic text lands right on beat.
  4. Emitting a restrained SFX cue sheet (capped by --min-sfx-gap) for DaVinci / Premiere / ChatCut.
  5. Outputting a Single-Source-of-Truth `TIMELINE_SPEC` JSON consumable by `render_motion.py`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

TIME_RE = re.compile(
    r"(?P<h>\d{1,2}):(?P<m>\d{2}):(?P<s>\d{2})(?:[,.](?P<ms>\d{1,3}))?"
)


def parse_timestamp_sec(ts: str) -> float:
    m = TIME_RE.search(ts.strip())
    if not m:
        raise ValueError(f"Invalid timestamp: {ts}")
    h = int(m.group("h"))
    mi = int(m.group("m"))
    s = int(m.group("s"))
    ms_str = m.group("ms") or "0"
    ms = int(ms_str.ljust(3, "0")[:3])
    return round(h * 3600 + mi * 60 + s + ms / 1000.0, 3)


def parse_srt_or_vtt(path: Path) -> List[Dict[str, Any]]:
    raw = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    # Strip WEBVTT header if present
    raw = re.sub(r"^WEBVTT[^\n]*\n+", "", raw, flags=re.I)
    blocks = re.split(r"\n{2,}", raw.strip())
    cues: List[Dict[str, Any]] = []
    idx = 0
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        arrow_line_idx = next((i for i, ln in enumerate(lines) if "-->" in ln), None)
        if arrow_line_idx is None:
            continue
        parts = lines[arrow_line_idx].split("-->")
        if len(parts) < 2:
            continue
        start = parse_timestamp_sec(parts[0])
        end = parse_timestamp_sec(parts[1].split()[0])
        text = " ".join(lines[arrow_line_idx + 1 :]).strip()
        # Strip basic HTML/ASS tags
        text = re.sub(r"<[^>]+>", "", text).strip()
        if not text:
            continue
        idx += 1
        cues.append({"index": idx, "start": start, "end": max(end, start + 0.2), "text": text})
    return cues


def load_subtitles(path: Path) -> List[Dict[str, Any]]:
    ext = path.suffix.lower()
    if ext == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        items = data.get("subtitles", data) if isinstance(data, dict) else data
        cues = []
        for i, item in enumerate(items, 1):
            cues.append({
                "index": i,
                "start": round(float(item["start"]), 3),
                "end": round(float(item["end"]), 3),
                "text": str(item["text"]).strip(),
            })
        return cues
    return parse_srt_or_vtt(path)


def estimate_reading_speed(text: str, dur: float) -> Dict[str, Any]:
    clean = re.sub(r"\s+", "", text)
    cjk_count = len(re.findall(r"[\u4e00-\u9fff]", clean))
    is_cjk = (cjk_count / max(len(clean), 1)) > 0.4
    char_count = len(clean) if is_cjk else len(text.strip())
    cps = round(char_count / max(dur, 0.2), 2)
    threshold = 9.5 if is_cjk else 22.0
    return {"chars": char_count, "cps": cps, "is_cjk": is_cjk, "too_fast": cps > threshold}


def build_timeline_spec(
    cues: List[Dict[str, Any]],
    fps: int = 30,
    num_shots: int = 3,
    pause_threshold: float = 0.35,
    lead_ms: int = 60,
    outro_pad: float = 0.8,
    min_sfx_gap: float = 1.8,
) -> Dict[str, Any]:
    if not cues:
        raise ValueError("No valid subtitle cues found.")

    lead_sec = max(0.0, lead_ms / 1000.0)
    timed_subs: List[Dict[str, Any]] = []
    rhythm_warnings: List[Dict[str, Any]] = []
    holds: List[Dict[str, Any]] = []

    for i, cue in enumerate(cues):
        vis_start = round(max(0.0, cue["start"] - lead_sec), 3)
        dur = max(0.2, cue["end"] - cue["start"])
        speed = estimate_reading_speed(cue["text"], dur)
        if speed["too_fast"]:
            rhythm_warnings.append({
                "code": "SUBTITLE_TOO_FAST",
                "cue_index": cue["index"],
                "start": cue["start"],
                "cps": speed["cps"],
                "text": cue["text"][:40],
                "message": f"Cue #{cue['index']} reading speed ({speed['cps']} chars/s) is high; consider splitting or slowing voiceover.",
            })
        timed_subs.append({
            "index": cue["index"],
            "start": cue["start"],
            "visual_start": vis_start,
            "end": cue["end"],
            "text": cue["text"],
            "cps": speed["cps"],
        })
        if i > 0:
            gap = round(cue["start"] - cues[i - 1]["end"], 3)
            if gap >= 0.9:
                holds.append({
                    "start": cues[i - 1]["end"],
                    "end": cue["start"],
                    "reason": f"Natural speaker pause ({gap:.2f}s) between cue #{i} and #{i+1}",
                })

    total_duration = round(cues[-1]["end"] + max(0.4, outro_pad), 2)
    holds.append({
        "start": round(cues[-1]["end"], 2),
        "end": total_duration,
        "reason": "Final outro lockup readability hold",
    })

    # Partition cues into `num_shots` visual shots preferring natural speech pause boundaries
    n = len(cues)
    target_shots = max(1, min(num_shots, n))
    split_indices: List[int] = [0]

    if target_shots > 1:
        for k in range(1, target_shots):
            ideal_t = (k / float(target_shots)) * cues[-1]["end"]
            best_idx = None
            best_cost = float("inf")
            prev_split = split_indices[-1]
            # Leave at least 1 cue per remaining shot
            max_idx = n - (target_shots - k)
            for cand in range(prev_split + 1, max_idx + 1):
                gap = max(0.0, cues[cand]["start"] - cues[cand - 1]["end"])
                time_dist = abs(cues[cand]["start"] - ideal_t)
                # Reward splitting on real breath pauses (>= pause_threshold)
                pause_bonus = 1.2 if gap >= pause_threshold else 0.0
                cost = time_dist - pause_bonus
                if cost < best_cost:
                    best_cost = cost
                    best_idx = cand
            if best_idx is not None:
                split_indices.append(best_idx)
    split_indices.append(n)

    default_shot_names = ["OPENING", "TELEMETRY", "OUTRO_CTA"]
    shots: List[Dict[str, Any]] = []
    for s_i in range(len(split_indices) - 1):
        a, b = split_indices[s_i], split_indices[s_i + 1]
        group = cues[a:b]
        s_start = 0.0 if s_i == 0 else round(max(0.0, group[0]["start"] - lead_sec), 3)
        if s_i == len(split_indices) - 2:
            s_end = total_duration
        else:
            next_start = cues[b]["start"]
            s_end = round(max(group[-1]["end"], next_start - lead_sec), 3)
        peak_t = round(s_start + (s_end - s_start) * 0.55, 2)
        shot_name = default_shot_names[s_i] if s_i < len(default_shot_names) else f"SCENE_{s_i + 1}"
        shots.append({
            "id": s_i + 1,
            "name": shot_name,
            "start": s_start,
            "end": s_end,
            "peak_t": peak_t,
            "cue_range": [group[0]["index"], group[-1]["index"]],
            "lead_text": group[0]["text"],
        })

    # Generate restrained SFX cue sheet (no mechanical ding-ding-ding spam)
    sfx_cues: List[Dict[str, Any]] = []
    last_sfx_t = -999.0

    def add_sfx(t_val: float, sfx_type: str, intensity: str, reason: str) -> None:
        nonlocal last_sfx_t
        if t_val - last_sfx_t >= min_sfx_gap:
            sfx_cues.append({
                "t": round(t_val, 3),
                "type": sfx_type,
                "intensity": intensity,
                "reason": reason,
            })
            last_sfx_t = t_val

    add_sfx(0.05, "soft_riser_in", "low", "Opening kinetic title entrance")
    for sh in shots[1:-1]:
        add_sfx(sh["start"], "air_whoosh_clean", "medium", f"Spatial transition into {sh['name']}")
    if len(shots) >= 2:
        last_sh = shots[-1]
        add_sfx(last_sh["start"], "warm_sub_resolve", "medium", f"Outro lockup {last_sh['name']}")

    return {
        "duration": total_duration,
        "fps": fps,
        "visual_lead_ms": lead_ms,
        "min_sfx_gap_sec": min_sfx_gap,
        "shots": shots,
        "subtitles": timed_subs,
        "holds": holds,
        "sfx_cues": sfx_cues,
        "rhythm_warnings": rhythm_warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Align SRT/VTT/JSON voiceover timestamps into a deterministic TIMELINE_SPEC + restrained SFX cue sheet."
    )
    parser.add_argument("input", type=Path, help="Path to .srt, .vtt, or .json transcript file")
    parser.add_argument("--fps", type=int, default=30, help="Target FPS (default: 30)")
    parser.add_argument("--shots", type=int, default=3, help="Number of visual shots to partition cues into (default: 3)")
    parser.add_argument("--lead-ms", type=int, default=60, help="Visual anticipation ahead of speech onset in ms (default: 60)")
    parser.add_argument("--outro-pad", type=float, default=0.8, help="Extra hold time after final subtitle in seconds (default: 0.8)")
    parser.add_argument("--min-sfx-gap", type=float, default=1.8, help="Minimum gap between SFX cues to prevent repetitive ding spam (default: 1.8)")
    parser.add_argument("--out", type=Path, default=None, help="Output path for timeline_spec.json")
    args = parser.parse_args()

    in_path = args.input.expanduser().resolve()
    if not in_path.exists():
        print(json.dumps({"error": f"Transcript file not found: {in_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1

    cues = load_subtitles(in_path)
    spec = build_timeline_spec(
        cues=cues,
        fps=args.fps,
        num_shots=args.shots,
        lead_ms=args.lead_ms,
        outro_pad=args.outro_pad,
        min_sfx_gap=args.min_sfx_gap,
    )

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(spec, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
