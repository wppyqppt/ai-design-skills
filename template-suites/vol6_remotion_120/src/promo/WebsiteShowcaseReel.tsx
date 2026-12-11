/**
 * R44 | 官网长页面丝滑自动滚动美化视频 (<WebsiteShowcaseReel>)
 */
import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const WebsiteShowcaseReelSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  url: z.string().default('https://studio.example.com'),
  sections: z.array(z.string()).default(['Hero · 确定性视频引擎', 'Features · 120 套模板', 'Pricing · 灵活授权', 'CTA · 立即免费试用']),
});

const Inner: React.FC<z.infer<typeof WebsiteShowcaseReelSchema>> = ({ url, sections }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const scrollY = interpolate(frame, [15, 135], [0, 960], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.inOut(Easing.cubic) });

  return (
    <AbsoluteFill style={{ padding: 64, alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ width: '88%', height: '86%', borderRadius: 22, overflow: 'hidden', border: `1px solid ${brand.colors.border}`, background: brand.colors.surface, boxShadow: '0 36px 90px rgba(0,0,0,0.45)', display: 'flex', flexDirection: 'column' }}>
        <div style={{ padding: '14px 22px', borderBottom: `1px solid ${brand.colors.border}`, display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FF5F56' }} />
          <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FFBD2E' }} />
          <span style={{ width: 12, height: 12, borderRadius: 99, background: '#27C93F' }} />
          <span style={{ marginLeft: 16, fontFamily: brand.typography.mono, fontSize: 16, color: brand.colors.textSecondary }}>{url}</span>
        </div>
        <div style={{ flex: 1, overflow: 'hidden', position: 'relative' }}>
          <div style={{ transform: `translateY(${-scrollY}px)`, padding: 48, display: 'flex', flexDirection: 'column', gap: 36 }}>
            {sections.map((sec, i) => (
              <div key={sec} style={{ height: 340, borderRadius: 18, background: i === 0 ? `linear-gradient(135deg, ${brand.colors.accent}, #1E293B)` : brand.colors.surfaceElevated, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 42, fontWeight: 800 }}>
                {sec}
              </div>
            ))}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const WebsiteShowcaseReel: React.FC<z.infer<typeof WebsiteShowcaseReelSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
