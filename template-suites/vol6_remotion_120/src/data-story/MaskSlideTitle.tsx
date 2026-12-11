/**
 * R57 | 遮罩切片平滑上升大字 (<MaskSlideTitle>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const MaskSlideTitleSchema = z.object({
  brandId: BrandIdSchema.default('consulting-light'),
  indexCode: z.string().default('NO. 057'),
  lines: z.array(z.string()).default(['SWISS PRECISION', 'IN EVERY FRAME']),
});

const Inner: React.FC<z.infer<typeof MaskSlideTitleSchema>> = ({ indexCode, lines }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const ruleP = usePresetSpring(frame, 4, 'swissCrisp', 22);

  return (
    <AbsoluteFill style={{ padding: 100, justifyContent: 'center', gap: 18 }}>
      <div style={{ fontFamily: brand.typography.mono, fontSize: 20, color: brand.colors.textSecondary }}>{indexCode}</div>
      <div style={{ width: `${ruleP * 100}%`, height: 2, backgroundColor: brand.colors.textPrimary, marginBottom: 16 }} />
      {lines.map((line, i) => {
        const p = usePresetSpring(frame, 8 + i * 6, 'swissCrisp', 22);
        return (
          <div key={line} style={{ overflow: 'hidden' }}>
            <div style={{ fontSize: 96, fontWeight: 800, lineHeight: 1.08, transform: `translateY(${(1 - p) * 110}%)` }}>{line}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const MaskSlideTitle: React.FC<z.infer<typeof MaskSlideTitleSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
