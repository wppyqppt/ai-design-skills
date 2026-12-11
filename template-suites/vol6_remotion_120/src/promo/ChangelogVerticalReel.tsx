/**
 * R49 | 版本更新 Changelog 竖屏迭代播报片 (<ChangelogVerticalReel>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const ChangelogVerticalReelSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  version: z.string().default('v4.2.0'),
  entries: z.array(z.object({ tag: z.enum(['NEW', 'IMPROVED', 'FIXED']), text: z.string() })).default([
    { tag: 'NEW', text: '新增 120 套全场景视频模板库' },
    { tag: 'IMPROVED', text: 'WebGL 流体背景渲染速度提升 2.4×' },
    { tag: 'FIXED', text: '修复竖屏字幕长词换行偏移问题' },
  ]),
});

const Inner: React.FC<z.infer<typeof ChangelogVerticalReelSchema>> = ({ version, entries }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();

  return (
    <AbsoluteFill style={{ padding: '14% 8%', justifyContent: 'center', gap: 28 }}>
      <div style={{ fontFamily: brand.typography.mono, fontSize: 84, fontWeight: 900, color: brand.colors.accent }}>{version}</div>
      {entries.map((e, i) => {
        const p = usePresetSpring(frame, 10 + i * 10, 'appleKeynote');
        const badgeColor = e.tag === 'NEW' ? brand.colors.positive : e.tag === 'IMPROVED' ? brand.colors.accent : '#F59E0B';
        return (
          <div key={i} style={{ padding: 24, borderRadius: 16, backgroundColor: brand.colors.surface, border: `1px solid ${brand.colors.border}`, opacity: p, transform: `translateY(${(1 - p) * 28}px)` }}>
            <span style={{ padding: '4px 12px', borderRadius: 6, backgroundColor: badgeColor, color: '#FFF', fontWeight: 800, fontSize: 16, fontFamily: brand.typography.mono }}>{e.tag}</span>
            <div style={{ marginTop: 12, fontSize: 28, fontWeight: 600 }}>{e.text}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

export const ChangelogVerticalReel: React.FC<z.infer<typeof ChangelogVerticalReelSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
