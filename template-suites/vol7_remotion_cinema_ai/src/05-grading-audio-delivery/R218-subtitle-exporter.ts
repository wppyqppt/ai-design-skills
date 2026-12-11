import fs from "node:fs";
import type { SubtitleCue } from "../shared/types";

function formatTimestamp(sec: number, separator: "," | "."): string {
  const ms = Math.max(0, Math.round(sec * 1000));
  const hh = String(Math.floor(ms / 3600000)).padStart(2, "0");
  const mm = String(Math.floor((ms % 3600000) / 60000)).padStart(2, "0");
  const ss = String(Math.floor((ms % 60000) / 1000)).padStart(2, "0");
  const rem = String(ms % 1000).padStart(3, "0");
  return `${hh}:${mm}:${ss}${separator}${rem}`;
}

export function cuesToSrt(cues: SubtitleCue[]): string {
  return cues
    .map((c, idx) => `${idx + 1}\n${formatTimestamp(c.startSec, ",")} --> ${formatTimestamp(c.endSec, ",")}\n${c.text}\n`)
    .join("\n");
}

export function cuesToVtt(cues: SubtitleCue[]): string {
  const body = cues
    .map((c) => `${formatTimestamp(c.startSec, ".")} --> ${formatTimestamp(c.endSec, ".")}\n${c.text}\n`)
    .join("\n");
  return `WEBVTT\n\n${body}`;
}

/** R218｜字幕文件（SRT / VTT）自动同步导出器 */
export function exportSubtitles(cues: SubtitleCue[], srtPath: string, vttPath?: string): void {
  fs.writeFileSync(srtPath, cuesToSrt(cues), "utf-8");
  if (vttPath) fs.writeFileSync(vttPath, cuesToVtt(cues), "utf-8");
}
