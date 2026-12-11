export interface UserAnniversaryPayload {
  userId: string;
  name: string;
  avatarUrl?: string;
  joinDateIso: string;
  stats: Array<{ label: string; value: number; unit?: string }>;
}

/** R177｜千人千面个性化用户欢迎 / 周年纪念视频 */
export function buildPersonalizedVideoJob(payload: UserAnniversaryPayload, referenceDateIso = "2026-12-10") {
  const joinMs = Date.parse(payload.joinDateIso);
  const refMs = Date.parse(referenceDateIso);
  const daysTogether = Number.isFinite(joinMs) && Number.isFinite(refMs)
    ? Math.max(1, Math.floor((refMs - joinMs) / 86400000))
    : 365;
  return {
    outputFile: `out/user_${payload.userId}_anniversary.mp4`,
    durationInFrames: 450,
    props: {
      ...payload,
      daysTogether,
      headline: `感谢 ${payload.name} 陪伴的第 ${daysTogether} 天`,
    },
  };
}
