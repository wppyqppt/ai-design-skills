/**
 * R89 | 每日书摘 / 极简日签竖屏短视频 (<DailyQuoteReel>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';

export const DailyQuoteReelSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('凡是过往，皆为序章。'),
});

const Inner: React.FC<z.infer<typeof DailyQuoteReelSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const p = usePresetSpring(frame, 10, 'editorialSlow');
      return (
        <AbsoluteFill style={{ background: '#F6F1E7', color: '#24201C', padding: '16% 10%', justifyContent: 'space-between' }}>
          <div style={{ fontFamily: brand.typography.mono, fontSize: 88, fontWeight: 800, opacity: 0.25 }}>10 DEC</div>
          <div style={{ fontFamily: brand.typography.serif, fontSize: 56, lineHeight: 1.5, fontWeight: 700, opacity: p }}>{title}</div>
          <div style={{ fontSize: 24, color: '#6B6257' }}>— 每日书摘 · 极简日签</div>
          <PrintTextureOverlay kind="washi-fiber" opacity={0.18} />
        </AbsoluteFill>
      );
    
};

export const DailyQuoteReel: React.FC<z.infer<typeof DailyQuoteReelSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
