/**
 * R94 | 包豪斯几何碰撞无缝 6 秒循环 (<BauhausLoop>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const BauhausLoopSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('BAUHAUS LOOP'),
});

const Inner: React.FC<z.infer<typeof BauhausLoopSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const ang = (frame / 180) * Math.PI * 2;
      const dx = Math.sin(ang) * 140;
      return (
        <AbsoluteFill style={{ background: '#F4F1EA', alignItems: 'center', justifyContent: 'center' }}>
          <svg width={640} height={640} viewBox="0 0 400 400">
            <rect x={60 + dx * 0.4} y={60} width={120} height={120} fill="#E63946" />
            <circle cx={260 - dx * 0.4} cy={200} r={68} fill="#1D3557" />
            <polygon points={`${120 + dx * 0.3},340 ${220 + dx * 0.3},220 ${300 + dx * 0.3},340`} fill="#FFB703" />
          </svg>
        </AbsoluteFill>
      );
    
};

export const BauhausLoop: React.FC<z.infer<typeof BauhausLoopSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
