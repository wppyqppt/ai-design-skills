/**
 * R27 | 动态 PPT 12：客户 Logo 墙波浪点亮页 (<SlideLogoWall>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideLogoWallSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('深受行业领军团队信赖'),
  endorsement: z.string().default('服务 500+ 科技、咨询与消费品牌设计工程团队'),
  logos: z.array(z.string()).default([
    'APEX LABS', 'NORTHSTAR', 'KINETIC AI', 'LUMINA',
    'VERDANT', 'HELIOS', 'PRISM STUDIO', 'ORBITAL',
    'SYNAPSE', 'MONOLITH', 'VECTORWORKS', 'QUARTZ',
  ]),
});

const Inner: React.FC<z.infer<typeof SlideLogoWallSchema>> = ({ headline, endorsement, logos }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const endP = usePresetSpring(frame, 42, 'appleKeynote');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'space-between', alignItems: 'center' }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.8, fontWeight: 800 }}>{headline}</h2>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${layout.isVertical ? 2 : 4}, 1fr)`, gap: 22, width: '100%' }}>
        {logos.map((name, i) => {
          const diagDelay = (Math.floor(i / 4) + (i % 4)) * 5;
          const p = usePresetSpring(frame, 6 + diagDelay, 'appleKeynote');
          return (
            <div
              key={name}
              style={{
                height: 96,
                borderRadius: brand.radii.sm,
                border: `1px solid ${brand.colors.border}`,
                backgroundColor: brand.colors.surface,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontFamily: brand.typography.mono,
                fontWeight: 700,
                letterSpacing: '0.12em',
                fontSize: layout.bodySize,
                opacity: p * 0.85,
              }}
            >
              {name}
            </div>
          );
        })}
      </div>
      <div style={{ fontSize: layout.h2Size * 0.85, color: brand.colors.accent, fontWeight: 700, opacity: endP, transform: `translateY(${(1 - endP) * 20}px)` }}>
        {endorsement}
      </div>
    </AbsoluteFill>
  );
};

export const SlideLogoWall: React.FC<z.infer<typeof SlideLogoWallSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
