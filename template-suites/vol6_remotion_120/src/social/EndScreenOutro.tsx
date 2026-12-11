/**
 * R85 | YouTube / B 站片尾三连与推荐位尾版 (10s) (<EndScreenOutro>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const EndScreenOutroSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('感谢观看 · 欢迎订阅与三连'),
});

const Inner: React.FC<z.infer<typeof EndScreenOutroSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const pulse = 1 + 0.06 * Math.sin(frame * 0.18);
      return (
        <AbsoluteFill style={{ padding: 72, justifyContent: 'space-between' }}>
          <div style={{ fontSize: 42, fontWeight: 800 }}>{title}</div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 0.7fr', gap: 28, alignItems: 'center', flex: 1 }}>
            <div style={{ aspectRatio: '16/9', borderRadius: 16, border: `2px dashed ${brand.colors.border}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: brand.colors.textSecondary }}>推荐视频位 1</div>
            <div style={{ aspectRatio: '16/9', borderRadius: 16, border: `2px dashed ${brand.colors.border}`, display: 'flex', alignItems: 'center', justifyContent: 'center', color: brand.colors.textSecondary }}>推荐视频位 2</div>
            <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 16 }}>
              <div style={{ width: 150, height: 150, borderRadius: 999, background: brand.colors.accent, transform: `scale(${pulse})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 900, color: '#FFF', fontSize: 28 }}>SUBSCRIBE</div>
            </div>
          </div>
        </AbsoluteFill>
      );
    
};

export const EndScreenOutro: React.FC<z.infer<typeof EndScreenOutroSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
