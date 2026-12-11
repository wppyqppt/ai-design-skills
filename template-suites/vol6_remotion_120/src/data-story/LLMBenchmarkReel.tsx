/**
 * R76 | AI 模型跑分榜 Top 10 竞速 (<LLMBenchmarkReel>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const LLMBenchmarkReelSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('Frontier Benchmark Arena'),
});

const Inner: React.FC<z.infer<typeof LLMBenchmarkReelSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const models = [
        { name: 'Model-V4 Pro', score: 94.8, top: true },
        { name: 'Model-Alpha', score: 90.0, top: false },
        { name: 'Model-Beta', score: 87.2, top: false },
        { name: 'Model-Open', score: 84.5, top: false },
      ];
      return (
        <AbsoluteFill style={{ padding: 72, justifyContent: 'center', gap: 24 }}>
          <h2 style={{ margin: 0, fontSize: 46, fontWeight: 800 }}>{title}</h2>
          {models.map((m, i) => {
            const p = usePresetSpring(frame, i * 8, 'swissCrisp', 28);
            return (
              <div key={m.name} style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
                <div style={{ width: 260, fontSize: 26, fontWeight: 700 }}>{m.name}</div>
                <div style={{ flex: 1, height: 48, borderRadius: 8, background: brand.colors.surface }}>
                  <div style={{ width: `${m.score * p}%`, height: '100%', borderRadius: 8, background: m.top ? brand.colors.accent : brand.colors.textSecondary }} />
                </div>
                <div style={{ width: 96, fontSize: 28, fontWeight: 800, color: m.top ? brand.colors.accent : brand.colors.textPrimary }}>{(m.score * p).toFixed(1)}</div>
              </div>
            );
          })}
        </AbsoluteFill>
      );
    
};

export const LLMBenchmarkReel: React.FC<z.infer<typeof LLMBenchmarkReelSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
