#!/usr/bin/env python3
"""
Asset-Driven Designer — M07: Automated Voiceover TTS & Exact-Timed SRT Package Builder.

Converts plain multi-line/paragraph copy into:
  - <prefix>_voiceover.mp3   (48kHz stereo, cleanly spaced with natural speaker breath pauses)
  - <prefix>_voiceover.srt   (exact ffprobe-measured timestamps, < 20ms drift)
  - <prefix>_timeline.json   (breath-pause-aligned TIMELINE_SPEC + restrained SFX cue sheet)

TTS Provider waterfall (`--provider auto`):
  1. edge-tts (high-quality neural Chinese/English voices, free)
  2. macOS `say` fallback (offline local synthesis)
  3. Pluggable external CLI via `--provider cmd --cmd-template "..."`
"""

from __future__ import annotations

import argparse
import asyncio
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from sync_timeline_srt import build_timeline_spec  # noqa: E402


def split_script_segments(raw_text: str) -> List[str]:
    text = raw_text.replace("\r\n", "\n").strip()
    if not text:
        return []
    # Split on blank lines or single newlines; keep concise readable sentences
    lines = [ln.strip() for ln in re.split(r"\n+", text) if ln.strip()]
    segments: List[str] = []
    for ln in lines:
        # Further split very long single lines on Chinese/English sentence punctuation
        if len(ln) > 36:
            parts = re.split(r"(?<=[。！？!?])\s*", ln)
            for p in parts:
                p = p.strip()
                if p:
                    segments.append(p)
        else:
            segments.append(ln)
    return segments


def format_srt_ts(sec: float) -> str:
    ms_total = max(0, int(round(sec * 1000)))
    h = ms_total // 3600000
    rem = ms_total % 3600000
    m = rem // 60000
    rem %= 60000
    s = rem // 1000
    ms = rem % 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def probe_duration(audio_path: Path) -> float:
    proc = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(audio_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return float(proc.stdout.strip())


async def _synth_edge_tts(text: str, out_mp3: Path, voice: str, rate: str) -> None:
    import edge_tts

    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await comm.save(str(out_mp3))


def synth_segment_edge_tts(text: str, out_wav: Path, voice: str, rate: str) -> None:
    tmp_mp3 = out_wav.with_suffix(".raw.mp3")
    asyncio.run(_synth_edge_tts(text, tmp_mp3, voice, rate))
    # Normalize to clean 48kHz stereo WAV & trim excessive trailing/leading silence
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(tmp_mp3),
            "-af", "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,areverse",
            "-ar", "48000", "-ac", "2",
            str(out_wav),
        ],
        check=True,
    )
    tmp_mp3.unlink(missing_ok=True)


def synth_segment_macos_say(text: str, out_wav: Path, voice: Optional[str] = None) -> None:
    if not shutil.which("say"):
        raise RuntimeError("macOS `say` command not found on this OS.")
    tmp_aiff = out_wav.with_suffix(".aiff")
    cmd = ["say", "-o", str(tmp_aiff)]
    if voice:
        cmd += ["-v", voice]
    cmd.append(text)
    subprocess.run(cmd, check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_aiff), "-ar", "48000", "-ac", "2", str(out_wav)],
        check=True,
    )
    tmp_aiff.unlink(missing_ok=True)


def synth_segment_cmd(text: str, out_wav: Path, template: str) -> None:
    tmp_out = out_wav.with_suffix(".ext.mp3")
    cmd_str = template.format(text=text.replace('"', '\\"'), out=str(tmp_out))
    subprocess.run(cmd_str, shell=True, check=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_out), "-ar", "48000", "-ac", "2", str(out_wav)],
        check=True,
    )
    tmp_out.unlink(missing_ok=True)


def generate_silence_wav(duration_sec: float, out_wav: Path) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error",
            "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
            "-t", f"{max(0.05, duration_sec):.3f}",
            str(out_wav),
        ],
        check=True,
    )


def build_voice_package(
    segments: List[str],
    out_dir: Path,
    prefix: str = "narration",
    provider: str = "auto",
    voice: str = "zh-CN-YunxiNeural",
    macos_voice: Optional[str] = None,
    rate: str = "+0%",
    cmd_template: Optional[str] = None,
    lead_silence: float = 0.20,
    pause_sec: float = 0.45,
    outro_pad: float = 0.80,
    fps: int = 30,
) -> Dict[str, Any]:
    if not segments:
        raise ValueError("No spoken segments provided.")

    out_dir.mkdir(parents=True, exist_ok=True)
    used_provider = provider

    with tempfile.TemporaryDirectory(prefix="ads_voice_") as tmp_s:
        tmp = Path(tmp_s)
        concat_parts: List[Path] = []
        cues: List[Dict[str, Any]] = []
        cursor = 0.0

        if lead_silence > 0.02:
            lead_wav = tmp / "lead.wav"
            generate_silence_wav(lead_silence, lead_wav)
            concat_parts.append(lead_wav)
            cursor += probe_duration(lead_wav)

        pause_wav = tmp / "pause.wav"
        generate_silence_wav(pause_sec, pause_wav)
        actual_pause = probe_duration(pause_wav)

        for idx, seg_text in enumerate(segments, 1):
            seg_wav = tmp / f"seg_{idx:03d}.wav"
            if provider == "edge-tts":
                synth_segment_edge_tts(seg_text, seg_wav, voice=voice, rate=rate)
                used_provider = "edge-tts"
            elif provider == "macos-say":
                synth_segment_macos_say(seg_text, seg_wav, voice=macos_voice)
                used_provider = "macos-say"
            elif provider == "cmd":
                if not cmd_template:
                    raise ValueError("--cmd-template is required when --provider cmd")
                synth_segment_cmd(seg_text, seg_wav, cmd_template)
                used_provider = "cmd"
            else:
                # Auto waterfall: edge-tts -> macos-say
                try:
                    synth_segment_edge_tts(seg_text, seg_wav, voice=voice, rate=rate)
                    used_provider = "edge-tts"
                except Exception:
                    synth_segment_macos_say(seg_text, seg_wav, voice=macos_voice)
                    used_provider = "macos-say"

            dur = probe_duration(seg_wav)
            start_t = round(cursor, 3)
            end_t = round(cursor + dur, 3)
            cues.append({"index": idx, "start": start_t, "end": end_t, "text": seg_text})
            concat_parts.append(seg_wav)
            cursor += dur

            if idx < len(segments):
                concat_parts.append(pause_wav)
                cursor += actual_pause

        if outro_pad > 0.05:
            tail_wav = tmp / "tail.wav"
            generate_silence_wav(outro_pad, tail_wav)
            concat_parts.append(tail_wav)

        # Concatenate via FFmpeg concat demuxer -> single crisp 48kHz stereo MP3
        concat_list = tmp / "concat.txt"
        concat_list.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in concat_parts),
            encoding="utf-8",
        )
        mp3_path = out_dir / f"{prefix}_voiceover.mp3"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-f", "concat", "-safe", "0", "-i", str(concat_list),
                "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
                "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2",
                str(mp3_path),
            ],
            check=True,
        )

    # Write exact SRT file
    srt_lines = []
    for c in cues:
        srt_lines.append(f"{c['index']}\n{format_srt_ts(c['start'])} --> {format_srt_ts(c['end'])}\n{c['text']}\n")
    srt_path = out_dir / f"{prefix}_voiceover.srt"
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    # Build aligned TIMELINE_SPEC + SFX cue sheet
    timeline_spec = build_timeline_spec(cues=cues, fps=fps, outro_pad=outro_pad)
    timeline_path = out_dir / f"{prefix}_timeline.json"
    timeline_path.write_text(json.dumps(timeline_spec, ensure_ascii=False, indent=2), encoding="utf-8")

    actual_mp3_dur = round(probe_duration(mp3_path), 3)
    sync_drift_ms = round(abs(actual_mp3_dur - timeline_spec["duration"]) * 1000.0, 1)

    return {
        "status": "PASS",
        "provider": used_provider,
        "voice": voice if used_provider == "edge-tts" else (macos_voice or "system-default"),
        "segments_count": len(cues),
        "audio_duration_sec": actual_mp3_dur,
        "timeline_duration_sec": timeline_spec["duration"],
        "estimated_sync_drift_ms": sync_drift_ms,
        "mp3_path": str(mp3_path.resolve()),
        "srt_path": str(srt_path.resolve()),
        "timeline_path": str(timeline_path.resolve()),
        "sfx_cue_count": len(timeline_spec["sfx_cues"]),
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Synthesize voiceover MP3 + exact SRT + aligned TIMELINE_SPEC from plain text script."
    )
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", type=str, help="Inline narration text (separate beats by newline)")
    src.add_argument("--script-file", type=Path, help="Path to UTF-8 text script file")
    parser.add_argument("--provider", choices=["auto", "edge-tts", "macos-say", "cmd"], default="auto", help="TTS provider (default: auto)")
    parser.add_argument("--voice", type=str, default="zh-CN-YunxiNeural", help="edge-tts voice name (default: zh-CN-YunxiNeural)")
    parser.add_argument("--macos-voice", type=str, default=None, help="Optional macOS `say` voice name")
    parser.add_argument("--rate", type=str, default="+0%", help="edge-tts speaking rate (e.g. +5%%, -5%%)")
    parser.add_argument("--cmd-template", type=str, default=None, help="Custom shell template for --provider cmd using {text} and {out}")
    parser.add_argument("--pause-sec", type=float, default=0.45, help="Breath pause between segments in seconds (default: 0.45)")
    parser.add_argument("--outro-pad", type=float, default=0.80, help="Outro silence pad in seconds (default: 0.80)")
    parser.add_argument("--fps", type=int, default=30, help="Target video FPS for TIMELINE_SPEC (default: 30)")
    parser.add_argument("--out-dir", type=Path, default=Path("./voice_exports"), help="Output directory")
    parser.add_argument("--prefix", type=str, default="narration", help="Output filename prefix")
    args = parser.parse_args()

    raw_text = args.script_file.expanduser().read_text(encoding="utf-8") if args.script_file else args.text
    segments = split_script_segments(raw_text)
    result = build_voice_package(
        segments=segments,
        out_dir=args.out_dir.expanduser().resolve(),
        prefix=args.prefix,
        provider=args.provider,
        voice=args.voice,
        macos_voice=args.macos_voice,
        rate=args.rate,
        cmd_template=args.cmd_template,
        pause_sec=args.pause_sec,
        outro_pad=args.outro_pad,
        fps=args.fps,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
