/**
 * R14 | @remotion/lottie 帧精确同步微动画组件 (<SyncedLottie>)
 * Locks Lottie playback strictly to Remotion frame & remaps colors to Brand Tokens.
 */
import React, { useMemo } from 'react';
import { Lottie, type LottieAnimationData } from '@remotion/lottie';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { useBrand } from './brandTokens';

function hexToNormalizedRgb(hex: string): [number, number, number] {
  const clean = hex.replace('#', '');
  const num = parseInt(clean, 16);
  return [((num >> 16) & 255) / 255, ((num >> 8) & 255) / 255, (num & 255) / 255];
}

export const SyncedLottie: React.FC<{
  animationData: LottieAnimationData;
  playbackRate?: number;
  remapAccent?: boolean;
  style?: React.CSSProperties;
}> = ({ animationData, playbackRate = 1, remapAccent = true, style }) => {
  const brand = useBrand();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const themedData = useMemo(() => {
    if (!remapAccent) return animationData;
    const cloned = JSON.parse(JSON.stringify(animationData));
    const accentRgb = hexToNormalizedRgb(brand.colors.accent);
    const walk = (node: unknown) => {
      if (!node || typeof node !== 'object') return;
      const obj = node as Record<string, unknown>;
      if (obj.ty === 'fl' || obj.ty === 'st') {
        const c = obj.c as { k?: number[] } | undefined;
        if (c && Array.isArray(c.k) && c.k.length >= 3) {
          c.k = [...accentRgb, c.k[3] ?? 1];
        }
      }
      Object.values(obj).forEach(walk);
    };
    walk(cloned);
    return cloned as LottieAnimationData;
  }, [animationData, remapAccent, brand.colors.accent]);

  // Lottie component in @remotion/lottie is natively synchronized to useCurrentFrame()
  void frame;
  void fps;
  return <Lottie animationData={themedData} playbackRate={playbackRate} style={style} />;
};
