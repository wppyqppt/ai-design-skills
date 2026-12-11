/**
 * R72 | 金融 K 线回放与突破标注 (<CandlestickReplay>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const CandlestickReplaySchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('标的价格 K 线回放'),
});

const Inner: React.FC<z.infer<typeof CandlestickReplaySchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  void frame;

      const candles = [
        { o: 120, c: 138, h: 145, l: 115 }, { o: 138, c: 130, h: 142, l: 124 },
        { o: 130, c: 152, h: 160, l: 128 }, { o: 152, c: 174, h: 180, l: 148 },
        { o: 174, c: 168, h: 182, l: 162 }, { o: 168, c: 196, h: 204, l: 166 },
      ];
      const visible = Math.min(candles.length, Math.floor(frame / 14) + 1);
      return (
        <AbsoluteFill style={{ padding: 72, gap: 24 }}>
          <h2 style={{ margin: 0, fontSize: 44, fontWeight: 800 }}>{title}</h2>
          <svg viewBox="0 0 1000 460" style={{ width: '100%', flex: 1 }}>
            <line x1={60} y1={140} x2={940} y2={140} stroke={brand.colors.accent} strokeDasharray="8 6" />
            {candles.slice(0, visible).map((k, i) => {
              const x = 140 + i * 130;
              const up = k.c >= k.o;
              const col = up ? brand.colors.positive : brand.colors.negative;
              const yTop = 420 - Math.max(k.o, k.c) * 1.8;
              const h = Math.max(10, Math.abs(k.c - k.o) * 1.8);
              return (
                <g key={i}>
                  <line x1={x} y1={420 - k.h * 1.8} x2={x} y2={420 - k.l * 1.8} stroke={col} strokeWidth={4} />
                  <rect x={x - 22} y={yTop} width={44} height={h} rx={4} fill={col} />
                </g>
              );
            })}
          </svg>
        </AbsoluteFill>
      );
    
};

export const CandlestickReplay: React.FC<z.infer<typeof CandlestickReplaySchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
