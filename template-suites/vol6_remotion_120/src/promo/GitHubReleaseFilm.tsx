/**
 * R50 | 开源项目 GitHub Release 30 秒发布片 (<GitHubReleaseFilm>)
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { OdometerNumber } from '../components/fx/OdometerNumber';

export const GitHubReleaseFilmSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  repo: z.string().default('org/remotion-vol6-120'),
  stars: z.number().default(14820),
  installCommand: z.string().default('npm i remotion-vol6-120'),
});

const Inner: React.FC<z.infer<typeof GitHubReleaseFilmSchema>> = ({ repo, stars, installCommand }) => {
  const brand = useBrand();
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', gap: 28 }}>
      <div style={{ fontFamily: brand.typography.mono, fontSize: 48, fontWeight: 800 }}>{repo}</div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, color: '#FACC15' }}>
        <span style={{ fontSize: 44 }}>★</span>
        <OdometerNumber value={stars} fontSize={56} color="#FACC15" />
      </div>
      <div style={{ padding: '16px 32px', borderRadius: 12, backgroundColor: '#111827', border: `1px solid ${brand.colors.border}`, fontFamily: brand.typography.mono, fontSize: 26, color: brand.colors.accentSecondary }}>
        $ {installCommand}
      </div>
    </AbsoluteFill>
  );
};

export const GitHubReleaseFilm: React.FC<z.infer<typeof GitHubReleaseFilmSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
