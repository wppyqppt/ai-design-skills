export type SupportedLocale = "zh" | "en" | "ja" | "es";

export interface LocalizedSceneAudio {
  sceneId: string;
  text: string;
  audioDurationSec: number;
}

/** R178｜多语种自动翻译配音 + 字幕重排管线 */
export function retimeScenesForLocale(
  locale: SupportedLocale,
  scenes: LocalizedSceneAudio[],
  fps = 30,
  paddingFrames = 12,
) {
  let cursor = 0;
  const maxCharsPerLine = locale === "zh" || locale === "ja" ? 18 : 38;
  return scenes.map((scene) => {
    const durationInFrames = Math.ceil(scene.audioDurationSec * fps) + paddingFrames;
    const startFrame = cursor;
    cursor += durationInFrames;
    const wrapped = scene.text.length > maxCharsPerLine
      ? `${scene.text.slice(0, maxCharsPerLine)}\n${scene.text.slice(maxCharsPerLine)}`
      : scene.text;
    return { ...scene, locale, startFrame, durationInFrames, wrappedText: wrapped };
  });
}
