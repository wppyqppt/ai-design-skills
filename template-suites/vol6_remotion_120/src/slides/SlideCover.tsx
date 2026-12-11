/**
 * R16 | 动态 PPT 01：电影感开场封面场景 (<SlideCover>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';
import { SmartAsset } from '../core/SmartAsset';

export const SlideCoverSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  badge: z.string().default('KEYNOTE 2026'),
  title: z.string().default('下一代确定性视频引擎'),
  subtitle: z.string().default('用 React 与物理弹簧构建电影级动态演示'),
  presenter: z.string().default('产品设计工程团队'),
  date: z.string().default('2026.12.10'),
  bgAssetPath: z.string().default(''),
});

const SlideCoverInner: React.FC<z.infer<typeof SlideCoverSchema>> = ({
  badge, title, subtitle, presenter, date, bgAssetPath,
}) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const bgScale = interpolate(frame, [0, 150], [1.0, 1.035], { extrapolateRight: 'clamp' });
  const badgeP = usePresetSpring(frame, 4, 'appleKeynote');
  const titleP = usePresetSpring(frame, 14, 'appleKeynote');
  const subP = usePresetSpring(frame, 26, 'appleKeynote');
  const metaP = usePresetSpring(frame, 36, 'appleKeynote');

  return (
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <SmartAsset
        assetPath={bgAssetPath}
        mediaType="image"
        safeZone="left-column"
        scale={bgScale}
        scrimOpacity={brand.mode === 'dark' ? 0.58 : 0.12}
        fallbackGradient={
          brand.mode === 'dark'
            ? 'radial-gradient(circle at 75% 25%, rgba(59,130,246,0.28) 0%, #090B10 68%)'
            : `linear-gradient(135deg, ${brand.colors.bg} 0%, ${brand.colors.surfaceElevated} 100%)`
        }
      />
      <div
        style={{
          position: 'relative',
          zIndex: 2,
          height: '100%',
          padding: `${layout.padY}px ${layout.padX}px`,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
        }}
      >
        <div
          style={{
            opacity: badgeP,
            transform: `translateY(${(1 - badgeP) * 16}px)`,
            fontFamily: brand.typography.mono,
            fontSize: Math.round(layout.bodySize * 0.9),
            letterSpacing: '0.18em',
            color: brand.colors.accent,
            fontWeight: 700,
          }}
        >
          {badge}
        </div>

        <div style={{ maxWidth: layout.isVertical ? '100%' : '76%' }}>
          <div style={{ overflow: 'hidden' }}>
            <h1
              style={{
                margin: 0,
                fontSize: Math.round(layout.h1Size * 1.18),
                fontWeight: 800,
                lineHeight: 1.12,
                fontFamily: brand.typography.display,
                transform: `translateY(${(1 - titleP) * 110}%)`,
              }}
            >
              {title}
            </h1>
          </div>
          <p
            style={{
              marginTop: 24,
              fontSize: layout.h2Size,
              color: brand.colors.textSecondary,
              lineHeight: 1.45,
              opacity: subP,
              transform: `translateY(${(1 - subP) * 24}px)`,
            }}
          >
            {subtitle}
          </p>
        </div>

        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            borderTop: `1px solid ${brand.colors.border}`,
            paddingTop: 20,
            opacity: metaP,
            fontFamily: brand.typography.mono,
            fontSize: Math.round(layout.bodySize * 0.95),
            color: brand.colors.textSecondary,
          }}
        >
          <span>{presenter}</span>
          <span>{date}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const SlideCover: React.FC<z.infer<typeof SlideCoverSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}>
    <SlideCoverInner {...props} />
  </BrandProvider>
);
