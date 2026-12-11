/**
 * R38 | AI Agent 多模态「输入→思考→生成」演示片 (<AIAgentDemoFilm>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';
import { LiquidGlassCard } from '../components/fx/LiquidGlassCard';
import { ShaderFluidBg } from '../components/fx/ShaderFluidBg';

export const AIAgentDemoFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  promptText: z.string().default('生成一套 Q4 产品发布动态演示与多画幅宣传片'),
  outputs: z.array(z.string()).default(['16:9 发布会主片', '9:16 社媒竖屏版', '数据图表与双语字幕']),
});

const Inner: React.FC<z.infer<typeof AIAgentDemoFilmSchema>> = ({ promptText, outputs }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const typedLen = Math.min(promptText.length, Math.floor(frame * 0.85));
  const isThinking = frame >= 45 && frame < 95;
  const resultP = usePresetSpring(frame, 95, 'appleKeynote');

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', padding: 80 }}>
      <ShaderFluidBg />
      <div style={{ position: 'relative', zIndex: 2, width: '82%', display: 'flex', flexDirection: 'column', gap: 28 }}>
        <LiquidGlassCard highlight={isThinking}>
          <div style={{ fontSize: 18, color: brand.colors.accent, fontFamily: brand.typography.mono, marginBottom: 10 }}>
            {isThinking ? '● AI AGENT THINKING...' : 'PROMPT INPUT'}
          </div>
          <div style={{ fontSize: 34, fontWeight: 600 }}>
            {promptText.slice(0, typedLen)}
            <span style={{ opacity: frame % 16 < 8 ? 1 : 0, color: brand.colors.accent }}>|</span>
          </div>
        </LiquidGlassCard>
        {frame >= 95 && (
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 20, opacity: resultP, transform: `translateY(${(1 - resultP) * 36}px)` }}>
            {outputs.map((o) => (
              <LiquidGlassCard key={o} style={{ textAlign: 'center', padding: 28 }}>
                <div style={{ fontSize: 26, fontWeight: 700 }}>{o}</div>
                <div style={{ fontSize: 16, color: brand.colors.positive, marginTop: 10 }}>✓ READY</div>
              </LiquidGlassCard>
            ))}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

export const AIAgentDemoFilm: React.FC<z.infer<typeof AIAgentDemoFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
