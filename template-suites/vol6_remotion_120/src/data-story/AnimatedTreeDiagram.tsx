/**
 * R79 | 组织架构 / 思维导图逐级展开 (<AnimatedTreeDiagram>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const AnimatedTreeDiagramSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('模块化动效系统思维导图'),
});

const Inner: React.FC<z.infer<typeof AnimatedTreeDiagramSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const p1 = usePresetSpring(frame, 6, 'appleKeynote');
      const p2 = usePresetSpring(frame, 20, 'appleKeynote');
      const children = ['核心引擎', '动态 PPT', '商业宣传片', '数据叙事'];
      return (
        <AbsoluteFill style={{ padding: 64 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <svg viewBox="0 0 1100 500" style={{ width: '100%', flex: 1 }}>
            <rect x={80} y={210} width={220} height={80} rx={16} fill={brand.colors.accent} opacity={p1} />
            <text x={190} y={258} fill="#FFF" fontSize={24} fontWeight={800} textAnchor="middle">VOL6 120</text>
            {children.map((c, i) => {
              const cy = 90 + i * 110;
              return (
                <g key={c} opacity={p2}>
                  <path d={`M 300 250 C 460 250, 460 ${cy}, 620 ${cy}`} fill="none" stroke={brand.colors.border} strokeWidth={3} />
                  <rect x={620} y={cy - 32} width={260} height={64} rx={12} fill={brand.colors.surface} stroke={brand.colors.accent} strokeWidth={2} />
                  <text x={750} y={cy + 8} fill={brand.colors.textPrimary} fontSize={24} fontWeight={700} textAnchor="middle">{c}</text>
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      );
    
};

export const AnimatedTreeDiagram: React.FC<z.infer<typeof AnimatedTreeDiagramSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
