/**
 * R95 | Risograph 孔版 12fps 手工定格动画 (<RisoStopMotion12fps>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { quantizeFrame } from '../core/motionPresets';
import { HalftoneWaveBg } from '../components/fx/HalftoneWaveBg';

export const RisoStopMotion12fpsSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('RISO PRINT STUDIO'),
});

const Inner: React.FC<z.infer<typeof RisoStopMotion12fpsSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const q = quantizeFrame(frame, fps, 12);
      const jx = ((q * 7) % 5) - 2;
      return (
        <AbsoluteFill style={{ background: '#FAF5EB', alignItems: 'center', justifyContent: 'center' }}>
          <HalftoneWaveBg cols={20} rows={12} risoDual />
          <div style={{ position: 'relative', zIndex: 2, fontSize: 82, fontWeight: 900, color: '#0D9488', transform: `translateX(${jx}px)`, textShadow: '4px 3px 0 rgba(244,63,94,0.7)' }}>
            {title}
          </div>
        </AbsoluteFill>
      );
    
};

export const RisoStopMotion12fps: React.FC<z.infer<typeof RisoStopMotion12fpsSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
