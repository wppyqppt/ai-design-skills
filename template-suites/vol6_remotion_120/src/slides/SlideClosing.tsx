/**
 * R35 | 动态 PPT 20：优雅致谢与联系二维码尾页 (<SlideClosing>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideClosingSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  headline: z.string().default('感谢聆听 · Q&A'),
  website: z.string().default('https://example.com'),
  email: z.string().default('contact@example.com'),
});

const Inner: React.FC<z.infer<typeof SlideClosingSchema>> = ({ headline, website, email }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const p = usePresetSpring(frame, 6, 'editorialSlow');
  const scanY = interpolate(frame % 60, [0, 60], [0, 140]);

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
      <div style={{ opacity: p, transform: `translateY(${(1 - p) * 28}px)` }}>
        <h2 style={{ margin: 0, fontSize: layout.h1Size * 1.2, fontWeight: 800 }}>{headline}</h2>
        <div style={{ marginTop: 24, fontFamily: brand.typography.mono, fontSize: layout.h2Size * 0.8, color: brand.colors.textSecondary }}>
          {website} &nbsp;·&nbsp; {email}
        </div>
      </div>
      <div
        style={{
          position: 'absolute',
          right: layout.padX,
          bottom: layout.padY,
          width: 140,
          height: 140,
          borderRadius: 16,
          border: `1px solid ${brand.colors.border}`,
          backgroundColor: '#FFFFFF',
          overflow: 'hidden',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#111827',
          fontWeight: 800,
          fontFamily: brand.typography.mono,
        }}
      >
        QR CODE
        <div style={{ position: 'absolute', left: 0, right: 0, top: scanY, height: 3, backgroundColor: brand.colors.accent, opacity: 0.7 }} />
      </div>
    </AbsoluteFill>
  );
};

export const SlideClosing: React.FC<z.infer<typeof SlideClosingSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
