/**
 * R04 | 音画节拍同步与频谱驱动引擎 (Audio Beat Sync)
 * Deterministic BPM beat pulse & optional @remotion/media-utils spectrum extraction.
 */
import { useAudioData, visualizeAudio } from '@remotion/media-utils';
import { staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export interface BeatSyncResult {
  bassEnergy: number;
  beatPulse: number;
  beatIndex: number;
  spectrum: number[];
}

export function useAudioBeatSync(options: {
  audioSrc?: string;
  bpm?: number;
  beatOffsetsSec?: number[];
  numberOfSamples?: number;
}): BeatSyncResult {
  const { audioSrc, bpm = 120, beatOffsetsSec, numberOfSamples = 32 } = options;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const timeSec = frame / fps;

  const resolvedSrc = audioSrc
    ? audioSrc.startsWith('http') || audioSrc.startsWith('/')
      ? audioSrc
      : staticFile(audioSrc)
    : null;

  const audioData = useAudioData(resolvedSrc ?? '');

  let spectrum: number[];
  let bassEnergy: number;

  if (audioData && resolvedSrc) {
    spectrum = visualizeAudio({
      fps,
      frame,
      audioData,
      numberOfSamples,
      optimizeFor: 'speed',
    });
    const bassBins = spectrum.slice(0, Math.max(4, Math.floor(numberOfSamples / 6)));
    bassEnergy = Math.min(1, bassBins.reduce((a, b) => a + b, 0) / bassBins.length * 2.2);
  } else {
    // Deterministic analytical fallback when no audio file is mounted
    const beatDur = 60 / bpm;
    const phase = (timeSec % beatDur) / beatDur;
    const decay = Math.exp(-phase * 5.5);
    spectrum = Array.from({ length: numberOfSamples }, (_, i) => {
      const freq = 1 + i * 0.35;
      const wave = 0.5 + 0.5 * Math.sin(timeSec * Math.PI * 2 * (bpm / 60) * 0.5 + i * 0.6);
      return Math.min(1, Math.max(0.05, (decay * 0.65 + wave * 0.35) / Math.sqrt(freq)));
    });
    bassEnergy = Math.min(1, decay * 0.9 + 0.1);
  }

  let beatPulse = 0;
  let beatIndex = 0;

  if (beatOffsetsSec && beatOffsetsSec.length > 0) {
    let minDist = Infinity;
    beatOffsetsSec.forEach((t, idx) => {
      const d = timeSec - t;
      if (d >= 0 && d < minDist) {
        minDist = d;
        beatIndex = idx;
      }
    });
    beatPulse = minDist < 0.35 ? Math.exp(-minDist * 12) : 0;
  } else {
    const beatDur = 60 / bpm;
    beatIndex = Math.floor(timeSec / beatDur);
    const phase = (timeSec % beatDur) / beatDur;
    beatPulse = Math.exp(-phase * 6);
  }

  return { bassEnergy, beatPulse, beatIndex, spectrum };
}
