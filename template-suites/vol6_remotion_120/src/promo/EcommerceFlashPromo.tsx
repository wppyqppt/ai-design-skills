/**
 * R48 | 9:16 电商新消费爆款卖点快剪片 (<EcommerceFlashPromo>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SafeAreaOverlay } from '../core/SafeAreaOverlay';
import { usePresetSpring } from '../core/motionPresets';

export const EcommerceFlashPromoSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  hook: z.string().default('超轻钛金属 · 仅重 168g'),
  price: z.string().default('¥599'),
  showSafeGuides: z.boolean().default(false),
});

const Inner: React.FC<z.infer<typeof EcommerceFlashPromoSchema>> = ({ hook, price, showSafeGuides }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const p = usePresetSpring(frame, 4, 'nikePunchy');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: '16% 10%' }}>
      <div style={{ textAlign: 'center', transform: `scale(${p})` }}>
        <div style={{ display: 'inline-block', padding: '8px 20px', borderRadius: 999, backgroundColor: brand.colors.accent, color: '#FFF', fontWeight: 800, fontSize: 24 }}>新品首发</div>
        <h1 style={{ fontSize: 68, fontWeight: 900, margin: '28px 0' }}>{hook}</h1>
        <div style={{ fontSize: 88, fontWeight: 900, color: '#FACC15' }}>{price}</div>
      </div>
      <SafeAreaOverlay showSafeGuides={showSafeGuides} platform="douyin" />
    </AbsoluteFill>
  );
};

export const EcommerceFlashPromo: React.FC<z.infer<typeof EcommerceFlashPromoSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
