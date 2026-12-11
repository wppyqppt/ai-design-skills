/**
 * R55 | 生态集成连接拓扑宣传片 (<IntegrationsHubFilm>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';

export const IntegrationsHubFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  hubName: z.string().default('CORE HUB'),
  nodes: z.array(z.string()).default(['Figma', 'GitHub', 'Notion', 'Slack', 'Whisper', 'Three.js', 'Lottie', 'AWS']),
});

const Inner: React.FC<z.infer<typeof IntegrationsHubFilmSchema>> = ({ hubName, nodes }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const brand = useBrand();
  const cx = width / 2;
  const cy = height / 2;
  const radius = Math.min(width, height) * 0.34;
  const pulsePos = (frame % 45) / 45;

  return (
    <AbsoluteFill>
      <svg width={width} height={height}>
        {nodes.map((n, i) => {
          const ang = (i / nodes.length) * Math.PI * 2 - Math.PI / 2;
          const nx = cx + Math.cos(ang) * radius;
          const ny = cy + Math.sin(ang) * radius;
          const px = nx + (cx - nx) * pulsePos;
          const py = ny + (cy - ny) * pulsePos;
          return (
            <g key={n}>
              <line x1={nx} y1={ny} x2={cx} y2={cy} stroke={brand.colors.border} strokeWidth={2} />
              <circle cx={px} cy={py} r={5} fill={brand.colors.accent} />
              <circle cx={nx} cy={ny} r={44} fill={brand.colors.surface} stroke={brand.colors.border} strokeWidth={2} />
              <text x={nx} y={ny + 6} fill={brand.colors.textPrimary} fontSize={18} fontWeight={700} textAnchor="middle">{n}</text>
            </g>
          );
        })}
        <circle cx={cx} cy={cy} r={76} fill={brand.colors.accent} />
        <text x={cx} y={cy + 8} fill="#FFFFFF" fontSize={24} fontWeight={900} textAnchor="middle">{hubName}</text>
      </svg>
    </AbsoluteFill>
  );
};

export const IntegrationsHubFilm: React.FC<z.infer<typeof IntegrationsHubFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
