export interface PodcastHighlight {
  id: string;
  guestName: string;
  quote: string;
  startSec: number;
  endSec: number;
  aspect: "1:1" | "9:16";
}

export interface PodcastRenderJob {
  outputFile: string;
  compositionId: string;
  props: PodcastHighlight & { audioPath: string; durationInFrames: number };
}

/** R171｜播客长音频智能切片 + 金句字幕批量包装器 */
export function createPodcastClipJobs(
  audioPath: string,
  highlights: PodcastHighlight[],
  fps = 30,
): PodcastRenderJob[] {
  return highlights.map((h) => ({
    outputFile: `out/podcast_${h.id}_${h.aspect.replace(":", "x")}.mp4`,
    compositionId: h.aspect === "9:16" ? "PodcastClipVertical" : "PodcastClipSquare",
    props: {
      ...h,
      audioPath,
      durationInFrames: Math.max(fps * 5, Math.round((h.endSec - h.startSec) * fps)),
    },
  }));
}
