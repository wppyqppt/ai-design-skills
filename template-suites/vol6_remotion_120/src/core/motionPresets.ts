/**
 * R02 | 大师级物理弹簧与缓动曲线库 (Motion Presets)
 * 5 deterministic named presets: appleKeynote, nikePunchy, swissCrisp, editorialSlow, stopMotion12fps
 */
import { Easing, interpolate, spring, useVideoConfig } from 'remotion';
import { z } from 'zod';

export const MotionPresetSchema = z.enum([
  'appleKeynote',
  'nikePunchy',
  'swissCrisp',
  'editorialSlow',
  'stopMotion12fps',
]);
export type MotionPresetName = z.infer<typeof MotionPresetSchema>;

export const SPRING_CONFIGS = {
  appleKeynote: { damping: 20, stiffness: 120, mass: 1, overshootClamping: true },
  nikePunchy: { damping: 11, stiffness: 220, mass: 0.9, overshootClamping: false },
  editorialSlow: { damping: 28, stiffness: 80, mass: 1.2, overshootClamping: true },
} as const;

export function quantizeFrame(frame: number, fps: number, targetFps = 12): number {
  const step = Math.max(1, Math.round(fps / targetFps));
  return Math.floor(frame / step) * step;
}

export function usePresetSpring(
  frame: number,
  delay = 0,
  preset: MotionPresetName = 'appleKeynote',
  durationInFrames = 24
): number {
  const { fps } = useVideoConfig();
  const localFrame = Math.max(0, frame - delay);

  if (preset === 'swissCrisp') {
    return interpolate(localFrame, [0, durationInFrames], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.exp),
    });
  }

  if (preset === 'stopMotion12fps') {
    const stepped = quantizeFrame(localFrame, fps, 12);
    return interpolate(stepped, [0, durationInFrames], [0, 1], {
      extrapolateLeft: 'clamp',
      extrapolateRight: 'clamp',
      easing: Easing.out(Easing.cubic),
    });
  }

  return spring({
    frame: localFrame,
    fps,
    config: SPRING_CONFIGS[preset],
  });
}
