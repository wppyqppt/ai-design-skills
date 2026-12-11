import React from "react";
import { Audio, interpolate, useVideoConfig } from "remotion";

export interface VoiceoverInterval {
  startSec: number;
  endSec: number;
}

export interface AutoDuckingAudioProps {
  src: string;
  voiceoverIntervals: VoiceoverInterval[];
  /** Normal BGM volume (~-6dB = 0.50) */
  normalVolume?: number;
  /** Ducked BGM volume (~-18dB = 0.125) */
  duckedVolume?: number;
  attackSec?: number;
  releaseSec?: number;
}

export function computeDuckedVolume(
  frame: number,
  fps: number,
  intervals: VoiceoverInterval[],
  normalVolume = 0.501,
  duckedVolume = 0.126,
  attackSec = 0.3,
  releaseSec = 0.5,
): number {
  const t = frame / fps;
  let minVol = normalVolume;
  for (const seg of intervals) {
    const preStart = seg.startSec - attackSec;
    const postEnd = seg.endSec + releaseSec;
    if (t >= preStart && t <= postEnd) {
      let vol = duckedVolume;
      if (t < seg.startSec) {
        vol = interpolate(t, [preStart, seg.startSec], [normalVolume, duckedVolume], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
      } else if (t > seg.endSec) {
        vol = interpolate(t, [seg.endSec, postEnd], [duckedVolume, normalVolume], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        });
      }
      if (vol < minVol) minVol = vol;
    }
  }
  return minVol;
}

/** R207｜人声优先智能闪避混音组件（<AutoDuckingAudio>） */
export const AutoDuckingAudio: React.FC<AutoDuckingAudioProps> = ({
  src,
  voiceoverIntervals,
  normalVolume = 0.501,
  duckedVolume = 0.126,
  attackSec = 0.3,
  releaseSec = 0.5,
}) => {
  const { fps } = useVideoConfig();
  return (
    <Audio
      src={src}
      volume={(f) =>
        computeDuckedVolume(f, fps, voiceoverIntervals, normalVolume, duckedVolume, attackSec, releaseSec)
      }
    />
  );
};
