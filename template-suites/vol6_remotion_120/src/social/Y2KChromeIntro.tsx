/**
 * R93 | Y2K 酸性液态铬银星芒片头 (<Y2KChromeIntro>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const Y2KChromeIntroSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('Y2K CHROME 2026'),
});

const Inner: React.FC<z.infer<typeof Y2KChromeIntroSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const rot = frame * 2.5;
      return (
        <AbsoluteFill style={{ background: 'radial-gradient(circle, #1E1B4B 0%, #05050A 75%)', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ fontSize: 160, color: '#E2E8F0', transform: `rotate(${rot}deg)`, opacity: 0.25, position: 'absolute' }}>✦</div>
          <div style={{ fontSize: 92, fontWeight: 900, letterSpacing: '0.08em', background: 'linear-gradient(180deg, #FFFFFF 0%, #94A3B8 55%, #E2E8F0 100%)', WebkitBackgroundClip: 'text', color: 'transparent' }}>
            {title}
          </div>
        </AbsoluteFill>
      );
    
};

export const Y2KChromeIntro: React.FC<z.infer<typeof Y2KChromeIntroSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
