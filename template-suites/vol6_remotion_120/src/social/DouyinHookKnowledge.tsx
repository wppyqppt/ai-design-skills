/**
 * R81 | 9:16 抖音 / 小红书 3 秒强 Hook 知识口播模板 (<DouyinHookKnowledge>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';
import { SafeAreaOverlay } from '../core/SafeAreaOverlay';

export const DouyinHookKnowledgeSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('3 秒看懂确定性视频引擎'),
});

const Inner: React.FC<z.infer<typeof DouyinHookKnowledgeSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const hookP = usePresetSpring(frame, 0, 'nikePunchy');
      const cardIdx = Math.min(2, Math.floor(Math.max(0, frame - 45) / 40));
      const points = ['01 零随机确定性渲染', '02 Zod 面板实时改文案', '03 一键批量产出多画幅'];
      return (
        <AbsoluteFill style={{ padding: '16% 8%', justifyContent: 'center', gap: 36 }}>
          <div style={{ fontSize: 64, fontWeight: 900, lineHeight: 1.15, color: '#FACC15', transform: `scale(${0.85 + hookP * 0.15})` }}>{title}</div>
          <LiquidGlassCard highlight>
            <div style={{ fontSize: 38, fontWeight: 800 }}>{points[cardIdx]}</div>
          </LiquidGlassCard>
          <SafeAreaOverlay showSafeGuides={false} platform="douyin" />
        </AbsoluteFill>
      );
    
};

export const DouyinHookKnowledge: React.FC<z.infer<typeof DouyinHookKnowledgeSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
