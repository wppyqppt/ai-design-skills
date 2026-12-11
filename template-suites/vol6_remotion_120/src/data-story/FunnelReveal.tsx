/**
 * R74 | 转化漏斗逐层收缩揭示 (<FunnelReveal>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const FunnelRevealSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('用户增长全链路转化漏斗'),
});

const Inner: React.FC<z.infer<typeof FunnelRevealSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const stages = [
        { label: '曝光触达', val: '100%', w: 88 },
        { label: '点击访问', val: '46%', w: 68 },
        { label: '注册试用', val: '24%', w: 50 },
        { label: '付费转化', val: '11.4%', w: 34 },
      ];
      return (
        <AbsoluteFill style={{ padding: 72, justifyContent: 'center', alignItems: 'center', gap: 18 }}>
          <h2 style={{ margin: '0 0 24px 0', fontSize: 44, fontWeight: 800 }}>{title}</h2>
          {stages.map((st, i) => {
            const p = usePresetSpring(frame, i * 10, 'appleKeynote');
            return (
              <div key={st.label} style={{ width: `${st.w * p}%`, height: 78, borderRadius: 12, background: brand.colors.accent, opacity: 1 - i * 0.14, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 32px', color: '#FFF', fontSize: 28, fontWeight: 700 }}>
                <span>{st.label}</span>
                <span>{st.val}</span>
              </div>
            );
          })}
        </AbsoluteFill>
      );
    
};

export const FunnelReveal: React.FC<z.infer<typeof FunnelRevealSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
