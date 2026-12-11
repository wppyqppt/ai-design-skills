/**
 * R84 | 长视频中段章节转场卡 (2.5s) (<ChapterBumper>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const ChapterBumperSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('PART 02 · 物理弹簧与运镜'),
});

const Inner: React.FC<z.infer<typeof ChapterBumperSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const p = usePresetSpring(frame, 4, 'appleKeynote');
      return (
        <AbsoluteFill style={{ padding: 100, justifyContent: 'center', gap: 20 }}>
          <div style={{ width: '100%', height: 4, background: brand.colors.border }}>
            <div style={{ width: `${55 * p}%`, height: '100%', background: brand.colors.accent }} />
          </div>
          <div style={{ fontSize: 74, fontWeight: 900, transform: `translateY(${(1 - p) * 32}px)`, opacity: p }}>{title}</div>
        </AbsoluteFill>
      );
    
};

export const ChapterBumper: React.FC<z.infer<typeof ChapterBumperSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
