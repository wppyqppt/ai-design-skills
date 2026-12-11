/**
 * R103 | <ThreeDotGlobe> 3D 点阵地球仪与飞线组件
 * Orthographic 3D dot-matrix sphere with deterministic frame-locked rotation & arc flights.
 */
import React, { useMemo } from 'react';
import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { useBrand } from '../../core/brandTokens';

export const ThreeDotGlobeSchema = z.object({
  rotationSpeed: z.number().default(0.8),
  radiusRatio: z.number().default(0.32),
  accentColor: z.string().optional(),
});

export const ThreeDotGlobe: React.FC<z.infer<typeof ThreeDotGlobeSchema>> = ({
  rotationSpeed = 0.8,
  radiusRatio = 0.32,
  accentColor,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const brand = useBrand();
  const accent = accentColor ?? brand.colors.accent;
  const cx = width / 2;
  const cy = height / 2;
  const R = Math.min(width, height) * radiusRatio;
  const yaw = (frame / fps) * rotationSpeed;

  const dots = useMemo(() => {
    const res: { lat: number; lon: number }[] = [];
    const rings = 18;
    for (let i = 1; i < rings; i++) {
      const lat = -Math.PI / 2 + (i / rings) * Math.PI;
      const count = Math.max(8, Math.round(Math.cos(lat) * 36));
      for (let j = 0; j < count; j++) {
        res.push({ lat, lon: (j / count) * Math.PI * 2 });
      }
    }
    return res;
  }, []);

  const arcProgress = interpolate(frame % 90, [0, 90], [0, 1]);

  return (
    <svg width={width} height={height} style={{ position: 'absolute', inset: 0 }}>
      <circle cx={cx} cy={cy} r={R} fill="none" stroke={brand.colors.border} strokeWidth={1.5} />
      {dots.map((d, i) => {
        const lon = d.lon + yaw;
        const x3 = Math.cos(d.lat) * Math.sin(lon);
        const y3 = Math.sin(d.lat);
        const z3 = Math.cos(d.lat) * Math.cos(lon);
        if (z3 < -0.15) return null;
        const px = cx + x3 * R;
        const py = cy + y3 * R;
        const op = Math.max(0.12, (z3 + 0.15) / 1.15);
        return <circle key={i} cx={px} cy={py} r={1.6 + op * 1.8} fill={i % 7 === 0 ? accent : brand.colors.textSecondary} opacity={op} />;
      })}
      {/* Sample animated flight arc */}
      <path
        d={`M ${cx - R * 0.48} ${cy - R * 0.22} Q ${cx} ${cy - R * 0.92} ${cx + R * 0.52} ${cy - R * 0.12}`}
        fill="none"
        stroke={accent}
        strokeWidth={3}
        strokeDasharray="600"
        strokeDashoffset={600 * (1 - arcProgress)}
        strokeLinecap="round"
      />
    </svg>
  );
};
