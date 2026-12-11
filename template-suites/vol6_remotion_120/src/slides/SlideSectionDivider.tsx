/**
 * R17 | 动态 PPT 02：大字章节过渡过场 (<SlideSectionDivider>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideSectionDividerSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  chapterNumber: z.string().default('02'),
  chapterTitle: z.string().default('核心技术架构与性能突破'),
  progressRatio: z.number().min(0).max(1).default(0.45),
});

const Inner: React.FC<z.infer<typeof SlideSectionDividerSchema>> = ({
  chapterNumber, chapterTitle, progressRatio,
}) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const numP = usePresetSpring(frame, 0, 'editorialSlow');
  const barP = usePresetSpring(frame, 8, 'swissCrisp', 28);
  const titleP = usePresetSpring(frame, 16, 'appleKeynote');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'center' }}>
      <div
        style={{
          position: 'absolute',
          right: layout.padX,
          top: '18%',
          fontSize: layout.h1Size * 3.8,
          fontWeight: 900,
          color: brand.colors.accent,
          opacity: 0.12 * numP,
          transform: `translateX(${(1 - numP) * 90}px)`,
          fontFamily: brand.typography.display,
        }}
      >
        {chapterNumber}
      </div>
      <div style={{ width: '100%', height: 2, backgroundColor: brand.colors.border, marginBottom: 32 }}>
        <div style={{ width: `${progressRatio * barP * 100}%`, height: '100%', backgroundColor: brand.colors.accent }} />
      </div>
      <div style={{ fontFamily: brand.typography.mono, fontSize: layout.bodySize, color: brand.colors.accent, marginBottom: 12 }}>
        SECTION {chapterNumber}
      </div>
      <h2
        style={{
          margin: 0,
          fontSize: layout.h1Size,
          fontWeight: 800,
          opacity: titleP,
          transform: `translateY(${(1 - titleP) * 32}px)`,
        }}
      >
        {chapterTitle}
      </h2>
    </AbsoluteFill>
  );
};

export const SlideSectionDivider: React.FC<z.infer<typeof SlideSectionDividerSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
