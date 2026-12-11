/**
 * R54 | 客户好评与五星证言墙轮播片 (<TestimonialWallReel>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';

export const TestimonialWallReelSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  reviews: z.array(z.object({ user: z.string(), text: z.string() })).default([
    { user: 'Alex · 创意总监', text: '一套模板搞定全季度社媒视频，团队效率翻了三倍！' },
    { user: 'Lin · 独立开发者', text: 'Zod 调参太丝滑了，非程序员同事也能直接改文案出片。' },
    { user: 'Maya · 品牌经理', text: '终于不用担心不同剪辑师把品牌配色和字体做歪了。' },
  ]),
});

const Inner: React.FC<z.infer<typeof TestimonialWallReelSchema>> = ({ reviews }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const active = Math.floor(frame / 60) % reviews.length;

  return (
    <AbsoluteFill style={{ padding: 72, justifyContent: 'center', gap: 24 }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 24 }}>
        {reviews.map((r, i) => (
          <LiquidGlassCard key={r.user} highlight={i === active} style={{ transform: i === active ? 'scale(1.06)' : 'scale(0.94)', opacity: i === active ? 1 : 0.5 }}>
            <div style={{ color: '#FACC15', fontSize: 24, marginBottom: 14 }}>★★★★★</div>
            <div style={{ fontSize: 24, lineHeight: 1.5, marginBottom: 20 }}>“{r.text}”</div>
            <div style={{ fontSize: 18, color: brand.colors.textSecondary }}>{r.user}</div>
          </LiquidGlassCard>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const TestimonialWallReel: React.FC<z.infer<typeof TestimonialWallReelSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
