/**
 * R86 | 2.5D 画展与建筑摄影视差纪录片 (<ArchParallaxDoc>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { ParallaxPhotoCard } from '../components/fx/ParallaxPhotoCard';
import { PrintTextureOverlay } from '../core/PrintTextureOverlay';

export const ArchParallaxDocSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('空间与光影的几何诗学'),
});

const Inner: React.FC<z.infer<typeof ArchParallaxDocSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      return (
        <AbsoluteFill style={{ background: '#0B0B0D', justifyContent: 'center', padding: '10% 8%' }}>
          <ParallaxPhotoCard title={title} caption="EXHIBITION NO. 086 · CURATED ARCHIVE" height={540} />
          <PrintTextureOverlay kind="film-grain" opacity={0.18} />
        </AbsoluteFill>
      );
    
};

export const ArchParallaxDoc: React.FC<z.infer<typeof ArchParallaxDocSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
