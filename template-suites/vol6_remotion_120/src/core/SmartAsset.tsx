/**
 * R05 | 本地素材库自动绑定与安全区适配组件 (<SmartAsset>)
 * Resolves ~/DesignAssets/ paths, applies safe_zones_json gradient scrims, loops muted videos.
 */
import React from 'react';
import { Img, OffthreadVideo, staticFile } from 'remotion';
import { z } from 'zod';

export const SafeZoneSchema = z.enum(['left-column', 'right-column', 'top-half', 'bottom-bar', 'full-dim']);
export type SafeZoneLayout = z.infer<typeof SafeZoneSchema>;

export const SmartAssetPropsSchema = z.object({
  assetPath: z.string().default('DesignAssets/bg/dark_luxury_stilllife/sample.webp'),
  mediaType: z.enum(['image', 'video']).default('image'),
  safeZone: SafeZoneSchema.default('left-column'),
  startFrom: z.number().int().min(0).default(0),
  scrimOpacity: z.number().min(0).max(0.95).default(0.62),
  fallbackGradient: z.string().default('radial-gradient(circle at 25% 25%, #1e293b 0%, #090b10 75%)'),
});

const SCRIM_GRADIENTS: Record<SafeZoneLayout, (op: number) => string> = {
  'left-column': (op) => `linear-gradient(90deg, rgba(0,0,0,${op}) 0%, rgba(0,0,0,${op * 0.55}) 48%, rgba(0,0,0,0.08) 100%)`,
  'right-column': (op) => `linear-gradient(270deg, rgba(0,0,0,${op}) 0%, rgba(0,0,0,${op * 0.55}) 48%, rgba(0,0,0,0.08) 100%)`,
  'top-half': (op) => `linear-gradient(180deg, rgba(0,0,0,${op}) 0%, rgba(0,0,0,${op * 0.3}) 55%, rgba(0,0,0,0.05) 100%)`,
  'bottom-bar': (op) => `linear-gradient(0deg, rgba(0,0,0,${op}) 0%, rgba(0,0,0,${op * 0.4}) 40%, rgba(0,0,0,0.05) 100%)`,
  'full-dim': (op) => `rgba(0,0,0,${op})`,
};

export const SmartAsset: React.FC<z.infer<typeof SmartAssetPropsSchema> & { scale?: number }> = ({
  assetPath,
  mediaType = 'image',
  safeZone = 'left-column',
  startFrom = 0,
  scrimOpacity = 0.62,
  fallbackGradient = 'radial-gradient(circle at 25% 25%, #1e293b 0%, #090b10 75%)',
  scale = 1,
}) => {
  const hasRealPath = Boolean(assetPath && !assetPath.includes('sample.'));
  const resolved = hasRealPath
    ? assetPath.startsWith('http') || assetPath.startsWith('/')
      ? assetPath
      : staticFile(assetPath)
    : null;

  return (
    <div style={{ position: 'absolute', inset: 0, overflow: 'hidden', background: fallbackGradient }}>
      {resolved && mediaType === 'video' && (
        <OffthreadVideo
          src={resolved}
          muted
          loop
          startFrom={startFrom}
          style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})` }}
        />
      )}
      {resolved && mediaType === 'image' && (
        <Img
          src={resolved}
          style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})` }}
        />
      )}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: SCRIM_GRADIENTS[safeZone](scrimOpacity),
        }}
      />
    </div>
  );
};
