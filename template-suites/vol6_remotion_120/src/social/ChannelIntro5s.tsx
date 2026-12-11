/**
 * R83 | YouTube / B 站 16:9 频道通用片头 (5s) (<ChannelIntro5s>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const ChannelIntro5sSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('DESIGN ENGINEERING LAB'),
});

const Inner: React.FC<z.infer<typeof ChannelIntro5sSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const p = usePresetSpring(frame, 42, 'nikePunchy');
      const flashes = ['MOTION', 'SYSTEMS', 'CODE', 'CRAFT'];
      const isFlash = frame < 40;
      return (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
          {isFlash ? (
            <div style={{ fontSize: 132, fontWeight: 900, color: brand.colors.accent }}>{flashes[Math.floor(frame / 10) % flashes.length]}</div>
          ) : (
            <div style={{ textAlign: 'center', transform: `scale(${0.88 + p * 0.12})`, opacity: p }}>
              <div style={{ fontSize: 82, fontWeight: 900, letterSpacing: '0.1em' }}>{title}</div>
              <div style={{ fontSize: 26, color: brand.colors.textSecondary, marginTop: 14 }}>每周更新 · 深度视频与动效工程</div>
            </div>
          )}
        </AbsoluteFill>
      );
    
};

export const ChannelIntro5s: React.FC<z.infer<typeof ChannelIntro5sSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
