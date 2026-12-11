/**
 * R07 | 短视频平台防遮挡安全区参考线组件 (<SafeAreaOverlay>)
 * Renders platform UI occlusion red zones in Studio; automatically hidden during final render.
 */
import React from 'react';
import { getRemotionEnvironment } from 'remotion';
import { z } from 'zod';

export const PlatformGuideSchema = z.enum(['douyin', 'xiaohongshu', 'shorts', 'reels']);
export type PlatformGuide = z.infer<typeof PlatformGuideSchema>;

const PLATFORM_ZONES: Record<PlatformGuide, { top: string; bottom: string; right: string; label: string }> = {
  douyin: { top: '12%', bottom: '22%', right: '16%', label: 'Douyin Safe Area' },
  xiaohongshu: { top: '11%', bottom: '20%', right: '15%', label: 'Xiaohongshu Safe Area' },
  shorts: { top: '10%', bottom: '24%', right: '16%', label: 'YouTube Shorts Safe Area' },
  reels: { top: '13%', bottom: '23%', right: '15%', label: 'Instagram Reels Safe Area' },
};

export const SafeAreaOverlay: React.FC<{
  showSafeGuides?: boolean;
  platform?: PlatformGuide;
}> = ({ showSafeGuides = false, platform = 'douyin' }) => {
  const env = getRemotionEnvironment();
  if (!showSafeGuides || env.isRendering) return null;
  const zCfg = PLATFORM_ZONES[platform];

  const dangerStyle: React.CSSProperties = {
    position: 'absolute',
    backgroundColor: 'rgba(239, 68, 68, 0.22)',
    border: '1px dashed rgba(239, 68, 68, 0.85)',
    pointerEvents: 'none',
  };

  return (
    <div style={{ position: 'absolute', inset: 0, pointerEvents: 'none', zIndex: 9999 }}>
      <div style={{ ...dangerStyle, top: 0, left: 0, right: 0, height: zCfg.top }} />
      <div style={{ ...dangerStyle, bottom: 0, left: 0, right: 0, height: zCfg.bottom }} />
      <div style={{ ...dangerStyle, top: zCfg.top, bottom: zCfg.bottom, right: 0, width: zCfg.right }} />
      <div
        style={{
          position: 'absolute',
          top: 16,
          left: 16,
          padding: '6px 12px',
          borderRadius: 6,
          backgroundColor: 'rgba(239, 68, 68, 0.85)',
          color: '#FFFFFF',
          fontSize: 16,
          fontWeight: 700,
          fontFamily: 'monospace',
        }}
      >
        {zCfg.label} (Studio Only)
      </div>
    </div>
  );
};
