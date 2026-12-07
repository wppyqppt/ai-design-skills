#!/usr/bin/env python3
"""
Asset-Driven Designer — Deterministic Code Motion Renderer, Keyframe Auditor & Video Exporter.

Absorbs battle-tested patterns from ConardLi/garden-skills (`motion-showreel`):
  1. Deterministic virtual-clock stepping via `window.renderAt(t)` and `window.TIMELINE_SPEC`.
  2. Bit-level determinism verification (`--check-determinism`) at midpoint timestamp.
  3. Multi-keyframe DOM geometric + Refactoring UI audit across every shot peak frame.
  4. Timestamped Contact Sheet (`contact_sheet.png`) preview generation before heavy MP4 export.
  5. Black-frame detection & FFmpeg piped export to H.264 MP4 and/or palette-optimized GIF (+ optional audio mux).
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from render_and_audit import AUDIT_JS, load_brand_tokens, parse_size  # noqa: E402
from sync_timeline_srt import build_timeline_spec, load_subtitles  # noqa: E402


def build_contact_sheet(
    frames: List[Tuple[float, str, bytes]],
    out_path: Path,
    cols: int = 3,
    thumb_w: int = 480,
) -> str:
    if not frames:
        return ""
    imgs: List[Tuple[float, str, Image.Image]] = []
    for t_val, label, png_bytes in frames:
        im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        ratio = im.height / max(im.width, 1)
        thumb_h = int(round(thumb_w * ratio))
        im = im.resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        imgs.append((t_val, label, im))

    tw, th = imgs[0][2].size
    rows = math.ceil(len(imgs) / cols)
    pad = 16
    header_h = 28
    sheet_w = cols * tw + (cols + 1) * pad
    sheet_h = rows * (th + header_h) + (rows + 1) * pad
    sheet = Image.new("RGB", (sheet_w, sheet_h), (12, 16, 28))
    draw = ImageDraw.Draw(sheet)

    for idx, (t_val, label, im) in enumerate(imgs):
        r = idx // cols
        c = idx % cols
        x = pad + c * (tw + pad)
        y = pad + r * (th + header_h + pad)
        draw.text((x + 4, y + 6), f"t={t_val:.2f}s  |  {label}", fill=(203, 213, 225))
        sheet.paste(im, (x, y + header_h))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return str(out_path.resolve())


def is_black_frame(png_bytes: bytes, threshold: float = 3.5) -> Tuple[bool, float]:
    im = Image.open(io.BytesIO(png_bytes)).convert("L")
    arr = np.asarray(im, dtype=np.float32)
    mean_luma = float(np.mean(arr))
    return mean_luma < threshold, round(mean_luma, 2)


def compare_frame_determinism(png_bytes_a: bytes, png_bytes_b: bytes) -> Dict[str, Any]:
    """
    Compare two Playwright PNG captures by hashing decoded raw RGB pixel bytes.
    Avoids false `exact_sha256_match: false` caused by PNG metadata/compression differences
    when decoded pixels are bit-for-bit identical (`mean_abs_pixel_diff == 0.0`).
    """
    im1 = Image.open(io.BytesIO(png_bytes_a)).convert("RGB")
    im2 = Image.open(io.BytesIO(png_bytes_b)).convert("RGB")
    raw1 = im1.tobytes()
    raw2 = im2.tobytes()
    h1 = hashlib.sha256(raw1).hexdigest()
    h2 = hashlib.sha256(raw2).hexdigest()
    arr1 = np.asarray(im1, dtype=np.float32)
    arr2 = np.asarray(im2, dtype=np.float32)
    if arr1.shape != arr2.shape:
        mean_abs_diff = 255.0
    else:
        mean_abs_diff = float(np.mean(np.abs(arr1 - arr2)))
    return {
        "passed": (h1 == h2) or (mean_abs_diff < 0.05),
        "exact_sha256_match": h1 == h2,
        "mean_abs_pixel_diff": round(mean_abs_diff, 5),
        "sha256": h1[:16],
        "hash_basis": "decoded_rgb_bytes",
    }


def extract_sfx_cue_time(cue: Any, index: int = 0) -> float:
    """Extract numeric timestamp (seconds) from an sfx_cue dict supporting canonical `t` or legacy `time`."""
    if not isinstance(cue, dict):
        raise ValueError(
            f"Invalid sfx_cues[{index}]: expected JSON object with 't' (or 'time') in seconds, got {type(cue).__name__}."
        )
    has_t = "t" in cue and cue.get("t") is not None
    has_time = "time" in cue and cue.get("time") is not None
    if not has_t and not has_time:
        raise ValueError(
            f"Invalid sfx_cues[{index}]: missing required timestamp key 't' (or alias 'time'); got keys {sorted(cue.keys())}."
        )
    raw_val = cue.get("t", cue.get("time", 0.0)) if has_t else cue.get("time", 0.0)
    try:
        return float(raw_val)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            f"Invalid sfx_cues[{index}] timestamp {raw_val!r}: expected numeric seconds."
        ) from exc


def normalize_sfx_cues(raw_cues: List[Any]) -> List[Dict[str, Any]]:
    """Validate and normalize `sfx_cues` entries to canonical `t` timestamps, sorted chronologically."""
    normalized: List[Dict[str, Any]] = []
    for idx, cue in enumerate(raw_cues):
        t_val = extract_sfx_cue_time(cue, index=idx)
        entry = dict(cue)
        entry["t"] = round(t_val, 3)
        normalized.append(entry)
    normalized.sort(key=lambda c: float(c["t"]))
    return normalized


# ---------------------------------------------------------------------------
# M07: Procedural Restrained Studio SFX Synthesizer & FFmpeg Audio Mixer
# ---------------------------------------------------------------------------
def synthesize_sfx_wav(sfx_type: str, out_wav: Path, sr: int = 48000) -> None:
    """Synthesize clean, non-fatiguing studio transition SFX (zero harsh metallic dings)."""
    rng = np.random.default_rng(42)
    if sfx_type == "soft_riser_in":
        dur = 0.38
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        noise = rng.normal(0, 0.25, len(t))
        kernel = np.ones(28) / 28.0
        smooth = np.convolve(noise, kernel, mode="same")
        tone = 0.18 * np.sin(2 * np.pi * (140 + 180 * (t / dur)) * t)
        env = np.sin(np.pi * (t / dur)) ** 1.4
        mono = (smooth + tone) * env
    elif sfx_type == "warm_sub_resolve":
        dur = 0.50
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        chord = (
            0.35 * np.sin(2 * np.pi * 130.81 * t)
            + 0.22 * np.sin(2 * np.pi * 196.00 * t)
            + 0.14 * np.sin(2 * np.pi * 261.63 * t)
        )
        env = np.minimum(1.0, t / 0.03) * np.exp(-t * 5.2)
        mono = chord * env
    elif sfx_type == "subtle_tick":
        dur = 0.045
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        mono = 0.25 * np.sin(2 * np.pi * 920 * t) * np.exp(-t * 85.0)
    else:
        dur = 0.34
        t = np.linspace(0, dur, int(sr * dur), endpoint=False)
        noise = rng.normal(0, 0.32, len(t))
        kernel = np.ones(16) / 16.0
        smooth = np.convolve(noise, kernel, mode="same")
        sub = 0.16 * np.sin(2 * np.pi * (240 - 110 * (t / dur)) * t)
        env = np.sin(np.pi * (t / dur)) ** 1.8
        mono = (smooth + sub) * env

    peak = float(np.max(np.abs(mono))) or 1.0
    mono = (mono / peak) * 0.65
    pcm = np.clip(mono * 32767.0, -32768, 32767).astype(np.int16)
    stereo = np.column_stack([pcm, pcm]).ravel()
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def synthesize_bgm_wav(style: str, duration: float, out_wav: Path, sr: int = 48000) -> None:
    """Synthesize royalty-free, non-fatiguing studio BGM beds (`ambient` or `pulse`) purely in NumPy."""
    dur = max(1.0, float(duration))
    n = int(sr * dur)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float64)

    # Warm Cmaj9 -> Am9 -> Fmaj7 -> G6 chord progression (Hz)
    chords = [
        (130.81, 196.00, 246.94, 293.66),  # Cmaj9
        (110.00, 164.81, 196.00, 246.94),  # Am9
        (87.31, 130.81, 164.81, 220.00),   # Fmaj7
        (98.00, 146.83, 196.00, 246.94),   # G6
    ]
    seg_dur = max(2.2, dur / len(chords))
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    for idx, freqs in enumerate(chords):
        start_s = idx * seg_dur
        if start_s >= dur:
            break
        end_s = min(dur, (idx + 1) * seg_dur + 0.65)
        i0 = int(start_s * sr)
        i1 = min(n, int(end_s * sr))
        if i1 <= i0:
            continue
        lt = t[i0:i1] - start_s
        local_len = max(0.2, end_s - start_s)
        env = np.minimum(1.0, lt / 0.55) * np.minimum(1.0, np.maximum(0.0, (local_len - lt) / 0.75))
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for fi, f in enumerate(freqs):
            weight = 0.34 if fi == 0 else (0.22 if fi == 1 else 0.14)
            # Gentle stereo detune for wide warm studio pad
            pad_l += weight * np.sin(2.0 * np.pi * (f * 0.9985) * lt)
            pad_r += weight * np.sin(2.0 * np.pi * (f * 1.0015) * lt)
            # Soft second harmonic warmth
            pad_l += (weight * 0.18) * np.sin(2.0 * np.pi * (f * 2.0) * lt)
            pad_r += (weight * 0.18) * np.sin(2.0 * np.pi * (f * 2.0) * lt)
        left[i0:i1] += pad_l * env
        right[i0:i1] += pad_r * env

    if style == "pulse":
        # Subtle 108 BPM warm rhythmic pulse modulation (no harsh high-hat noise)
        bpm_hz = 108.0 / 60.0
        pulse_mod = 0.72 + 0.28 * (0.5 + 0.5 * np.sin(2.0 * np.pi * bpm_hz * t - np.pi / 2.0)) ** 2
        # Soft sub-kick thump on quarter notes
        beat_phase = (t * bpm_hz) % 1.0
        sub_kick = 0.22 * np.sin(2.0 * np.pi * (62.0 + 48.0 * np.exp(-beat_phase * 28.0)) * beat_phase) * np.exp(-beat_phase * 14.0)
        left = left * pulse_mod + sub_kick
        right = right * pulse_mod + sub_kick
    else:
        # Gentle atmospheric breathing LFO
        lfo = 0.85 + 0.15 * np.sin(2.0 * np.pi * 0.18 * t)
        left *= lfo
        right *= lfo

    # Global smooth fade-in (0.7s) & fade-out (1.1s)
    fade_in = np.minimum(1.0, t / 0.7)
    fade_out = np.minimum(1.0, np.maximum(0.0, (dur - t) / 1.1))
    master_env = fade_in * fade_out
    left *= master_env
    right *= master_env

    peak = float(max(np.max(np.abs(left)), np.max(np.abs(right)), 1e-6))
    left = (left / peak) * 0.62
    right = (right / peak) * 0.62
    pcm_l = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
    pcm_r = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)
    stereo = np.column_stack([pcm_l, pcm_r]).ravel()
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())


def build_mixed_audio_track(
    duration: float,
    sfx_cues: List[Dict[str, Any]],
    voice_audio: Optional[Path],
    sfx_volume_db: float,
    out_audio_path: Path,
    bgm_style: str = "none",
    bgm_volume_db: float = -21.0,
) -> Path:
    """Mix optional voiceover MP3/WAV, procedural BGM (with sidechain ducking under voice), and restrained SFX (-16dB)."""
    with tempfile.TemporaryDirectory(prefix="ads_sfxmix_") as tmp_s:
        tmp = Path(tmp_s)
        inputs: List[str] = []
        filter_parts: List[str] = []
        mix_labels: List[str] = []
        in_idx = 0
        has_voice = bool(voice_audio and voice_audio.exists())
        has_bgm = bgm_style in ("ambient", "pulse")

        if has_voice:
            inputs += ["-i", str(voice_audio)]
            if has_bgm:
                filter_parts.append(
                    f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                    f"apad=whole_dur={duration:.3f},asplit=2[voice_mix][voice_sc]"
                )
                mix_labels.append("[voice_mix]")
            else:
                filter_parts.append(
                    f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                    f"apad=whole_dur={duration:.3f}[voice]"
                )
                mix_labels.append("[voice]")
            in_idx += 1
        elif not has_bgm:
            inputs += ["-f", "lavfi", "-t", f"{duration:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
            filter_parts.append(f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo[bed]")
            mix_labels.append("[bed]")
            in_idx += 1

        if has_bgm:
            bgm_wav = tmp / f"bgm_{bgm_style}.wav"
            synthesize_bgm_wav(bgm_style, duration, bgm_wav)
            inputs += ["-i", str(bgm_wav)]
            bgm_gain = bgm_volume_db if has_voice else max(bgm_volume_db, -14.0)
            if has_voice:
                filter_parts.append(
                    f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                    f"volume={bgm_gain:.1f}dB[bgm_pre];"
                    f"[bgm_pre][voice_sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=45:release=320:makeup=1[bgm_duck]"
                )
                mix_labels.append("[bgm_duck]")
            else:
                filter_parts.append(
                    f"[{in_idx}:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                    f"volume={bgm_gain:.1f}dB[bgm_bed]"
                )
                mix_labels.append("[bgm_bed]")
            in_idx += 1

        safe_cues: List[Dict[str, Any]] = []
        last_t = -999.0
        for cue in normalize_sfx_cues(sfx_cues):
            ct = float(cue["t"])
            if 0.0 <= ct <= duration and (ct - last_t >= 1.2):
                safe_cues.append(cue)
                last_t = ct

        for idx, cue in enumerate(safe_cues):
            wav_p = tmp / f"sfx_{idx:02d}.wav"
            synthesize_sfx_wav(str(cue.get("type", "air_whoosh_clean")), wav_p)
            delay_ms = max(0, int(round(float(cue["t"]) * 1000)))
            inputs += ["-i", str(wav_p)]
            lbl = f"[sfx{idx}]"
            filter_parts.append(
                f"[{in_idx}:a]volume={sfx_volume_db:.1f}dB,adelay={delay_ms}|{delay_ms},apad=whole_dur={duration:.3f}{lbl}"
            )
            mix_labels.append(lbl)
            in_idx += 1

        amix_in = "".join(mix_labels)
        if len(mix_labels) == 1:
            filter_parts.append(f"{amix_in}alimiter=limit=0.92:attack=5:release=50[aout]")
        else:
            filter_parts.append(
                f"{amix_in}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0,"
                f"alimiter=limit=0.92:attack=5:release=50[aout]"
            )
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            *inputs,
            "-filter_complex", ";".join(filter_parts),
            "-map", "[aout]",
            "-t", f"{duration:.3f}",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
            str(out_audio_path),
        ]
        subprocess.run(cmd, check=True)
    return out_audio_path


def export_video_stream(
    page,
    duration: float,
    fps: int,
    out_dir: Path,
    prefix: str,
    width: int,
    height: int,
    export_formats: List[str],
    audio_path: Optional[Path],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    out_dir.mkdir(parents=True, exist_ok=True)
    total_frames = max(1, int(round(duration * fps)))
    exports: List[Dict[str, Any]] = []
    qa_flags: List[Dict[str, Any]] = []

    mp4_path = out_dir / f"{prefix}_{width}x{height}_{fps}fps.mp4"
    gif_path = out_dir / f"{prefix}_{width}x{height}_{fps}fps.gif"

    # Build FFmpeg pipeline writing MP4 from piped PNG frames (pads short audio instead of truncating video)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "png", "-r", str(fps), "-i", "-",
    ]
    if audio_path:
        cmd += [
            "-i", str(audio_path),
            "-filter_complex", "[1:a]apad[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:a", "aac", "-b:a", "192k",
            "-t", f"{duration:.3f}",
        ]
    cmd += [
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-movflags", "+faststart",
        str(mp4_path),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None

    black_frames = 0
    for f_idx in range(total_frames):
        t = f_idx / float(fps)
        page.evaluate("(tVal) => window.renderAt(tVal)", t)
        frame_bytes = page.screenshot(type="png")
        if f_idx % max(1, fps // 2) == 0:
            is_blk, luma = is_black_frame(frame_bytes)
            if is_blk:
                black_frames += 1
                qa_flags.append({"code": "BLACK_FRAME", "t": round(t, 2), "mean_luma": luma})
        proc.stdin.write(frame_bytes)

    proc.stdin.close()
    stderr_out = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"FFmpeg MP4 encoding failed (code {ret}): {stderr_out}")

    if "mp4" in export_formats:
        exports.append({
            "format": "mp4",
            "size": f"{width}x{height}",
            "fps": fps,
            "duration_sec": duration,
            "frames": total_frames,
            "path": str(mp4_path.resolve()),
        })

    if "gif" in export_formats:
        # High-quality palettegen/paletteuse GIF from the encoded MP4
        gif_fps = min(fps, 20)
        gif_w = min(width, 960)
        gif_cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(mp4_path),
            "-vf", f"fps={gif_fps},scale={gif_w}:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=256[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3",
            str(gif_path),
        ]
        subprocess.run(gif_cmd, check=True)
        exports.append({
            "format": "gif",
            "width": gif_w,
            "fps": gif_fps,
            "duration_sec": duration,
            "path": str(gif_path.resolve()),
        })
        if "mp4" not in export_formats and mp4_path.exists():
            mp4_path.unlink(missing_ok=True)

    return exports, qa_flags


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic HTML5/SVG motion renderer, keyframe DOM auditor, Contact Sheet generator, and MP4/GIF exporter."
    )
    parser.add_argument("input", type=Path, help="Path to motion HTML file exposing window.renderAt(t)")
    parser.add_argument("--size", type=str, default="1280x720", help="Video resolution WxH (default: 1280x720; use 1920x1080 for 1080p)")
    parser.add_argument("--fps", type=int, default=None, help="Override FPS (defaults to TIMELINE_SPEC.fps or 30)")
    parser.add_argument("--duration", type=float, default=None, help="Override duration in seconds (defaults to TIMELINE_SPEC.duration)")
    parser.add_argument("--brand", type=str, default=None, help="Optional brands/*.json preset or path")
    parser.add_argument("--srt", type=Path, default=None, help="Optional .srt/.vtt/.json voiceover transcript to auto-align shots, captions & SFX cues")
    parser.add_argument("--timeline-json", type=Path, default=None, help="Optional prebuilt timeline_spec.json to inject into window.TIMELINE_SPEC")
    parser.add_argument("--shots", type=int, default=3, help="Number of visual shots when aligning from --srt (default: 3)")
    parser.add_argument("--lead-ms", type=int, default=60, help="Visual anticipation ahead of SRT speech onset in ms (default: 60)")
    parser.add_argument("--outro-pad", type=float, default=0.8, help="Extra hold time after final SRT cue in seconds (default: 0.8)")
    parser.add_argument("--min-sfx-gap", type=float, default=1.8, help="Minimum gap between SFX cues in seconds when aligning from --srt (default: 1.8)")
    parser.add_argument("--samples", type=int, default=9, help="Number of frames on the preview contact sheet (default: 9)")
    parser.add_argument("--export", type=str, default=None, help="Optional video export formats: mp4, gif, or mp4,gif (omit for preview-first Contact Sheet + Audit only)")
    parser.add_argument("--audio", type=Path, default=None, help="Optional audio track (mp3/wav) to mux into MP4")
    parser.add_argument("--mix-sfx", action="store_true", help="Automatically synthesize & mix restrained SFX cues (-16dB) with voiceover via FFmpeg amix")
    parser.add_argument("--sfx-volume-db", type=float, default=-16.0, help="SFX mix attenuation in dB (default: -16.0)")
    parser.add_argument("--bgm", choices=["none", "ambient", "pulse"], default="none", help="Optional procedural royalty-free BGM bed with auto voiceover ducking")
    parser.add_argument("--bgm-volume-db", type=float, default=-21.0, help="BGM bed volume in dB when voiceover is present (default: -21.0)")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory")
    parser.add_argument("--prefix", type=str, default=None, help="Output filename prefix")
    parser.add_argument("--safe-margin-pct", type=float, default=6.0, help="Short-edge safe margin pct (default: 6.0)")
    parser.add_argument("--skip-determinism", action="store_true", help="Skip bit-level determinism double-render check")
    parser.add_argument("--strict", action="store_true", help="Exit with code 2 if overall_status is FAIL")
    parser.add_argument("--fail-on-warn", action="store_true", help="With --strict, also exit with code 2 if any warnings exist")
    args = parser.parse_args()

    input_path = args.input.expanduser().resolve()
    if not input_path.exists():
        print(json.dumps({"status": "ERROR", "message": f"File not found: {input_path}"}, ensure_ascii=False), file=sys.stderr)
        return 1

    audio_resolved: Optional[Path] = None
    if args.audio is not None:
        audio_resolved = args.audio.expanduser().resolve()
        if not audio_resolved.exists():
            print(json.dumps({"status": "ERROR", "message": f"Audio file not found: {audio_resolved}"}, ensure_ascii=False), file=sys.stderr)
            return 1

    width, height = parse_size(args.size)
    brand_tokens = load_brand_tokens(args.brand)
    out_dir = (args.out_dir.expanduser().resolve() if args.out_dir else input_path.parent / "motion_exports")
    prefix = args.prefix or input_path.stem
    export_formats = [f.strip().lower() for f in args.export.split(",") if f.strip()] if args.export else []

    external_timeline: Optional[Dict[str, Any]] = None
    if args.timeline_json:
        external_timeline = json.loads(args.timeline_json.expanduser().resolve().read_text(encoding="utf-8"))
    elif args.srt:
        cues = load_subtitles(args.srt.expanduser().resolve())
        external_timeline = build_timeline_spec(
            cues=cues,
            fps=args.fps or 30,
            num_shots=args.shots,
            lead_ms=args.lead_ms,
            outro_pad=args.outro_pad,
            min_sfx_gap=args.min_sfx_gap,
        )

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception:
            browser = p.chromium.launch(channel="chromium", headless=True)

        context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1.0)
        page = context.new_page()

        network_status: Dict[str, int] = {}
        page.on("response", lambda r: network_status.__setitem__(r.url, r.status))
        page.on("requestfailed", lambda r: network_status.__setitem__(r.url, 0))

        file_url = f"{input_path.as_uri()}?manual=1"
        page.goto(file_url, wait_until="domcontentloaded", timeout=15000)
        try:
            page.wait_for_load_state("networkidle", timeout=4000)
        except Exception:
            pass

        if brand_tokens is not None:
            page.evaluate(
                """(tokens) => {
                    if (typeof window.applyBrandTokens === 'function') {
                        window.applyBrandTokens(tokens);
                    } else {
                        const vars = tokens.css_variables || tokens;
                        Object.entries(vars).forEach(([k, v]) => {
                            if (k.startsWith('--')) document.documentElement.style.setProperty(k, String(v));
                        });
                    }
                }""",
                brand_tokens,
            )
        if external_timeline is not None:
            page.evaluate(
                """(spec) => {
                    if (typeof window.applyTimelineSpec === 'function') {
                        window.applyTimelineSpec(spec);
                    } else {
                        window.TIMELINE_SPEC = Object.assign({}, window.TIMELINE_SPEC || {}, spec);
                    }
                }""",
                external_timeline,
            )
        page.evaluate("() => (document.fonts ? document.fonts.ready : Promise.resolve())")
        page.evaluate(
            "() => Promise.all(Array.from(document.images).map((img) => img.decode ? img.decode().catch(() => {}) : Promise.resolve()))"
        )

        has_render = page.evaluate("() => typeof window.renderAt === 'function'")
        if not has_render:
            browser.close()
            print(json.dumps({"status": "ERROR", "message": "Page does not expose window.renderAt(t)."}, ensure_ascii=False), file=sys.stderr)
            return 1

        spec = page.evaluate("() => window.TIMELINE_SPEC || { duration: 6.0, fps: 30, shots: [] }")
        duration = float(args.duration if args.duration is not None else spec.get("duration", 6.0))
        fps = int(args.fps if args.fps is not None else spec.get("fps", 30))
        shots = spec.get("shots", [])
        try:
            normalized_sfx_cues = normalize_sfx_cues(list(spec.get("sfx_cues", [])))
        except ValueError as exc:
            context.close()
            browser.close()
            print(json.dumps({"status": "ERROR", "message": str(exc)}, ensure_ascii=False), file=sys.stderr)
            return 1

        # 1. Determinism Check (flush paint via rAF and compare decoded raw RGB pixel bytes)
        determinism_report: Dict[str, Any] = {"checked": not args.skip_determinism, "passed": True}
        if not args.skip_determinism:
            mid_t = round(duration * 0.5, 3)
            page.evaluate("(t) => new Promise(r => { window.renderAt(t); requestAnimationFrame(() => requestAnimationFrame(r)); })", mid_t)
            b1 = page.screenshot(type="png")
            page.evaluate("(t) => new Promise(r => { window.renderAt(t); requestAnimationFrame(() => requestAnimationFrame(r)); })", 0.1)
            page.evaluate("(t) => new Promise(r => { window.renderAt(t); requestAnimationFrame(() => requestAnimationFrame(r)); })", mid_t)
            b2 = page.screenshot(type="png")
            cmp_res = compare_frame_determinism(b1, b2)
            determinism_report = {
                "checked": True,
                "t": mid_t,
                **cmp_res,
            }

        # 2. Multi-Keyframe DOM & Refactoring UI Audit (at every shot peak_t)
        audit_points: List[Tuple[str, float]] = []
        if shots:
            for sh in shots:
                pt = float(sh.get("peak_t", (float(sh.get("start", 0)) + float(sh.get("end", duration))) / 2.0))
                audit_points.append((f"shot_{sh.get('id', '?')}_{sh.get('name', '')}", pt))
        else:
            audit_points = [("early", duration * 0.2), ("mid", duration * 0.5), ("late", duration * 0.85)]

        keyframe_audits: List[Dict[str, Any]] = []
        total_errors = 0 if determinism_report["passed"] else 1
        total_warnings = 0
        for label, t_pt in audit_points:
            page.evaluate("(t) => window.renderAt(t)", t_pt)
            rep = page.evaluate(
                AUDIT_JS,
                {
                    "safeMarginPct": args.safe_margin_pct,
                    "viewportW": width,
                    "viewportH": height,
                    "networkStatusMap": network_status,
                },
            )
            total_errors += rep["summary"]["error_count"]
            total_warnings += rep["summary"]["warning_count"]
            keyframe_audits.append({
                "keyframe": label,
                "t": round(t_pt, 2),
                "status": rep["status"],
                "error_count": rep["summary"]["error_count"],
                "warning_count": rep["summary"]["warning_count"],
                "errors": rep["errors"],
                "warnings": rep["warnings"],
            })

        # 3. Preview Contact Sheet (always generated for Visual Director Review)
        sample_count = max(3, args.samples)
        sheet_frames: List[Tuple[float, str, bytes]] = []
        black_sample_flags: List[Dict[str, Any]] = []
        for idx in range(sample_count):
            t_s = round((idx / max(1, sample_count - 1)) * max(0.0, duration - 0.05), 2)
            page.evaluate("(t) => window.renderAt(t)", t_s)
            png_b = page.screenshot(type="png")
            blk, luma = is_black_frame(png_b)
            if blk:
                black_sample_flags.append({"t": t_s, "mean_luma": luma})
            shot_lbl = next(
                (sh.get("name", f"S{sh.get('id')}") for sh in shots if float(sh.get("start", 0.0)) <= t_s <= float(sh.get("end", duration))),
                f"F{idx+1}",
            )
            sheet_frames.append((t_s, shot_lbl, png_b))

        sheet_path = build_contact_sheet(
            sheet_frames,
            out_dir / f"{prefix}_contact_sheet.png",
            cols=3,
        )

        # 4. Optional Video Export (MP4 / GIF) via FFmpeg (+ optional M07 SFX auto-mix)
        exports: List[Dict[str, Any]] = []
        video_qa_flags: List[Dict[str, Any]] = []
        if export_formats:
            final_audio = audio_resolved
            if (args.mix_sfx and normalized_sfx_cues) or args.bgm in ("ambient", "pulse"):
                out_dir.mkdir(parents=True, exist_ok=True)
                mixed_audio_path = out_dir / f"{prefix}_mixed_audio.m4a"
                build_mixed_audio_track(
                    duration=duration,
                    sfx_cues=normalized_sfx_cues if args.mix_sfx else [],
                    voice_audio=final_audio,
                    sfx_volume_db=args.sfx_volume_db,
                    out_audio_path=mixed_audio_path,
                    bgm_style=args.bgm,
                    bgm_volume_db=args.bgm_volume_db,
                )
                final_audio = mixed_audio_path

            exports, video_qa_flags = export_video_stream(
                page=page,
                duration=duration,
                fps=fps,
                out_dir=out_dir,
                prefix=prefix,
                width=width,
                height=height,
                export_formats=export_formats,
                audio_path=final_audio,
            )

        context.close()
        browser.close()

    # 5. Voiceover Rhythm & Restrained SFX Cue QA + Cue Sheet Export
    rhythm_warnings: List[Dict[str, Any]] = list(spec.get("rhythm_warnings", []))
    sfx_cues = normalized_sfx_cues
    for i in range(1, len(sfx_cues)):
        t_cur = float(sfx_cues[i]["t"])
        t_prev = float(sfx_cues[i - 1]["t"])
        gap = t_cur - t_prev
        if gap < 1.2:
            rhythm_warnings.append({
                "code": "SFX_OVER_DENSE",
                "t": t_cur,
                "gap_sec": round(gap, 2),
                "message": f"SFX cues at {t_prev}s and {t_cur}s are only {gap:.2f}s apart; trim repetitive transition dings.",
            })
    total_warnings += len(rhythm_warnings)

    sfx_cue_sheet_path: Optional[str] = None
    if sfx_cues:
        out_dir.mkdir(parents=True, exist_ok=True)
        cue_p = out_dir / f"{prefix}_sfx_cues.json"
        cue_p.write_text(
            json.dumps({"duration": duration, "fps": fps, "sfx_cues": sfx_cues, "shots": shots}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        sfx_cue_sheet_path = str(cue_p.resolve())

    output = {
        "input": str(input_path),
        "resolution": f"{width}x{height}",
        "fps": fps,
        "duration_sec": duration,
        "brand_override": args.brand,
        "srt_source": str(args.srt.expanduser().resolve()) if args.srt else None,
        "determinism": determinism_report,
        "overall_status": "PASS" if (total_errors == 0 and len(black_sample_flags) == 0 and len(video_qa_flags) == 0) else "FAIL",
        "total_errors": total_errors,
        "total_warnings": total_warnings,
        "contact_sheet": sheet_path,
        "sfx_cue_sheet": sfx_cue_sheet_path,
        "sfx_cue_count": len(sfx_cues),
        "rhythm_warnings": rhythm_warnings,
        "black_frame_flags": black_sample_flags + video_qa_flags,
        "keyframe_audits": keyframe_audits,
        "exports": exports,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    if args.strict and (output["overall_status"] != "PASS" or (args.fail_on_warn and total_warnings > 0)):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
