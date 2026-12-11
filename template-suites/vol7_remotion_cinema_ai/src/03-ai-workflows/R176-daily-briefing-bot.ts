export interface DailyNewsItem {
  category: string;
  headline: string;
  metric?: string;
}

export interface DailyBriefingPayload {
  dateIso: string;
  weatherSummary: string;
  marketTicker: string;
  topStories: DailyNewsItem[];
}

/** R176｜每日自动资讯 / 天气 / 行情播报视频机器人 */
export function formatDailyBriefingProps(payload: DailyBriefingPayload, fps = 30) {
  return {
    compositionId: "DailyBriefingVertical",
    outputVideo: `out/briefing_${payload.dateIso}.mp4`,
    outputCover: `out/briefing_${payload.dateIso}_cover.png`,
    durationInFrames: 30 * fps,
    props: {
      ...payload,
      topStories: payload.topStories.slice(0, 5),
    },
  };
}
