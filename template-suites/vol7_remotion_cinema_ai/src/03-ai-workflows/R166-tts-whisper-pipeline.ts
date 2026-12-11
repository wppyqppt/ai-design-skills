import type { WordTimestamp } from "../shared/types";

export interface AutoAlignedScene {
  id: string;
  startFrame: number;
  durationInFrames: number;
  text: string;
  words: WordTimestamp[];
  keywordHint: string;
}

/** R166｜TTS 配音 + Whisper 词级对齐自动分镜管线 */
export function buildScenesFromWhisper(
  words: WordTimestamp[],
  fps = 30,
  maxWordsPerScene = 12,
): AutoAlignedScene[] {
  const scenes: AutoAlignedScene[] = [];
  for (let i = 0; i < words.length; i += maxWordsPerScene) {
    const chunk = words.slice(i, i + maxWordsPerScene);
    if (chunk.length === 0) continue;
    const startSec = chunk[0].startSec;
    const endSec = chunk[chunk.length - 1].endSec;
    const startFrame = Math.round(startSec * fps);
    const durationInFrames = Math.max(15, Math.round((endSec - startSec) * fps));
    const longest = [...chunk].sort((a, b) => b.word.length - a.word.length)[0];
    scenes.push({
      id: `scene_${String(scenes.length + 1).padStart(2, "0")}`,
      startFrame,
      durationInFrames,
      text: chunk.map((w) => w.word).join(" "),
      words: chunk,
      keywordHint: longest?.word ?? "",
    });
  }
  return scenes;
}
