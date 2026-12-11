/**
 * R99 | 折纸三折页 3D 物理展开动画 (<OrigamiTriFold3D>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const OrigamiTriFold3DSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('INVITATION · 2026 EXHIBITION'),
});

const Inner: React.FC<z.infer<typeof OrigamiTriFold3DSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const openP = usePresetSpring(frame, 8, 'editorialSlow');
      return (
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', perspective: 1600, background: '#EAE4D9', color: '#1F1D1A' }}>
          <div style={{ display: 'flex', gap: 4 }}>
            <div style={{ width: 320, height: 460, background: '#FAF6EE', border: '1px solid rgba(0,0,0,0.1)', transformOrigin: 'right center', transform: `rotateY(${(1 - openP) * 78}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 28, fontWeight: 700 }}>PANEL I</div>
            <div style={{ width: 340, height: 460, background: '#FFFFFF', border: '1px solid rgba(0,0,0,0.12)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30, fontWeight: 800, textAlign: 'center', padding: 24 }}>{title}</div>
            <div style={{ width: 320, height: 460, background: '#FAF6EE', border: '1px solid rgba(0,0,0,0.1)', transformOrigin: 'left center', transform: `rotateY(${(1 - openP) * -78}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 28, fontWeight: 700 }}>PANEL III</div>
          </div>
        </AbsoluteFill>
      );
    
};

export const OrigamiTriFold3D: React.FC<z.infer<typeof OrigamiTriFold3DSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
