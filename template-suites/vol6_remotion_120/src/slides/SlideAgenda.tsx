/**
 * R18 | 动态 PPT 03：动态议程与进度导航页 (<SlideAgenda>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { useAspectLayout } from '../core/MultiAspectProvider';

export const SlideAgendaSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  heading: z.string().default('今日汇报议程'),
  activeIndex: z.number().int().min(0).default(1),
  items: z.array(z.string()).default([
    '01 市场背景与核心痛点洞察',
    '02 新一代引擎架构与能力演示',
    '03 商业化落地与标杆客户案例',
    '04 财务预测与 2027 路线图',
  ]),
});

const Inner: React.FC<z.infer<typeof SlideAgendaSchema>> = ({ heading, activeIndex, items }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const layout = useAspectLayout();
  const focusP = usePresetSpring(frame, 36, 'appleKeynote');

  return (
    <AbsoluteFill style={{ padding: `${layout.padY}px ${layout.padX}px`, justifyContent: 'center', gap: 36 }}>
      <h2 style={{ margin: 0, fontSize: layout.h1Size * 0.85, fontWeight: 800 }}>{heading}</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
        {items.map((text, idx) => {
          const enter = usePresetSpring(frame, idx * 4, 'appleKeynote');
          const isTarget = idx === activeIndex;
          const dimOpacity = isTarget ? 1 : 1 - 0.6 * focusP;
          return (
            <div
              key={idx}
              style={{
                padding: '22px 30px',
                borderRadius: brand.radii.card,
                border: `1.5px solid ${isTarget ? brand.colors.accent : brand.colors.border}`,
                backgroundColor: isTarget ? 'rgba(59,130,246,0.14)' : brand.colors.surface,
                fontSize: layout.h2Size,
                fontWeight: isTarget ? 700 : 500,
                opacity: enter * dimOpacity,
                transform: `translateX(${(1 - enter) * 48}px)`,
              }}
            >
              {text}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

export const SlideAgenda: React.FC<z.infer<typeof SlideAgendaSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
