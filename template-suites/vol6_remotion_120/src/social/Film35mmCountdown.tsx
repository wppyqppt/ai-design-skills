/**
 * R97 | 35mm 电影胶片倒计时与暗房显影片 (<Film35mmCountdown>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';

export const Film35mmCountdownSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('FEATURE PRESENTATION'),
});

const Inner: React.FC<z.infer<typeof Film35mmCountdownSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const sec = Math.max(0, 3 - Math.floor(frame / 30));
      return (
        <AbsoluteFill style={{ background: '#171717', color: '#E5E5E5', alignItems: 'center', justifyContent: 'center' }}>
          {sec > 0 ? (
            <div style={{ width: 320, height: 320, borderRadius: 999, border: '6px solid #E5E5E5', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 160, fontWeight: 900 }}>
              {sec}
            </div>
          ) : (
            <div style={{ fontSize: 78, fontWeight: 800, letterSpacing: '0.18em' }}>{title}</div>
          )}
          <PrintTextureOverlay kind="film-grain" opacity={0.26} />
        </AbsoluteFill>
      );
    
};

export const Film35mmCountdown: React.FC<z.infer<typeof Film35mmCountdownSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
