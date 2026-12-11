/**
 * R96 | 8-Bit 像素风游戏开场与 RPG 对话框 (<PixelRPGIntro>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const PixelRPGIntroSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('WELCOME TO REMOTION QUEST!'),
});

const Inner: React.FC<z.infer<typeof PixelRPGIntroSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const shown = title.slice(0, Math.min(title.length, Math.floor(frame * 0.7)));
      return (
        <AbsoluteFill style={{ background: '#0F172A', justifyContent: 'flex-end', padding: 72, fontFamily: 'monospace' }}>
          <div style={{ border: '6px solid #FFFFFF', background: '#1E293B', padding: 36, color: '#FFFFFF', fontSize: 38, lineHeight: 1.5 }}>
            <div>{shown}</div>
            <div style={{ marginTop: 20, color: '#FACC15', opacity: frame % 20 < 10 ? 1 : 0 }}>▶ PRESS START</div>
          </div>
        </AbsoluteFill>
      );
    
};

export const PixelRPGIntro: React.FC<z.infer<typeof PixelRPGIntroSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
