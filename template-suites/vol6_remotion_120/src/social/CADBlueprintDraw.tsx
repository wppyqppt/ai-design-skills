/**
 * R98 | CAD 工程蓝图正交线稿逐线绘制片 (<CADBlueprintDraw>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SvgDrawPath } from '../components/fx/SvgDrawPath';

export const CADBlueprintDrawSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('ORTHOGRAPHIC SPEC · REV 4.0'),
});

const Inner: React.FC<z.infer<typeof CADBlueprintDrawSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      return (
        <AbsoluteFill style={{ background: '#0B2545', color: '#E0F2FE', padding: 72, justifyContent: 'space-between' }}>
          <div style={{ fontFamily: brand.typography.mono, fontSize: 26, letterSpacing: '0.16em' }}>{title}</div>
          <svg viewBox="0 0 1000 460" style={{ width: '100%', flex: 1 }}>
            <SvgDrawPath d="M 120 80 H 880 V 380 H 120 Z" pathLength={2200} startFrame={0} durationFrames={32} stroke="#7DD3FC" strokeWidth={3} />
            <SvgDrawPath d="M 260 150 H 740 V 310 H 260 Z M 500 80 V 380" pathLength={1800} startFrame={20} durationFrames={36} stroke="#E0F2FE" strokeWidth={2.5} />
          </svg>
        </AbsoluteFill>
      );
    
};

export const CADBlueprintDraw: React.FC<z.infer<typeof CADBlueprintDrawSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
