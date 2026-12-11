/**
 * R92 | 赛博机能 HUD 仪表启动序列片 (<CyberHUDStartup>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const CyberHUDStartupSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('HUD TELEMETRY ONLINE'),
});

const Inner: React.FC<z.infer<typeof CyberHUDStartupSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const scan = (frame * 5) % 360;
      return (
        <AbsoluteFill style={{ background: '#040911', color: '#38BDF8', alignItems: 'center', justifyContent: 'center', fontFamily: brand.typography.mono }}>
          <svg width={460} height={460} viewBox="0 0 200 200">
            <circle cx={100} cy={100} r={86} fill="none" stroke="#38BDF8" strokeWidth={1.5} strokeDasharray="8 6" />
            <circle cx={100} cy={100} r={54} fill="none" stroke="#38BDF8" strokeWidth={1} opacity={0.6} />
            <line x1={100} y1={100} x2={100 + Math.cos((scan * Math.PI) / 180) * 86} y2={100 + Math.sin((scan * Math.PI) / 180) * 86} stroke="#38BDF8" strokeWidth={2} />
          </svg>
          <div style={{ fontSize: 28, letterSpacing: '0.24em', marginTop: 20 }}>{title}</div>
        </AbsoluteFill>
      );
    
};

export const CyberHUDStartup: React.FC<z.infer<typeof CyberHUDStartupSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
