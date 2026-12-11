/**
 * R69 | 合规地图航线飞线与区域点亮 (<GeoFlightMap>)
 */
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { ThreeDotGlobe } from '../components/fx/ThreeDotGlobe';
import { OdometerNumber } from '../components/fx/OdometerNumber';

export const GeoFlightMapSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('全球边缘渲染节点覆盖'),
  nodeCount: z.number().default(186),
});

const Inner: React.FC<z.infer<typeof GeoFlightMapSchema>> = ({ title, nodeCount }) => {
  const brand = useBrand();
  return (
    <AbsoluteFill>
      <ThreeDotGlobe rotationSpeed={0.5} radiusRatio={0.36} />
      <div style={{ position: 'absolute', left: 72, top: 64 }}>
        <div style={{ fontSize: 40, fontWeight: 800 }}>{title}</div>
        <div style={{ marginTop: 12 }}>
          <OdometerNumber value={nodeCount} suffix=" 个全球节点" fontSize={52} color={brand.colors.accent} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const GeoFlightMap: React.FC<z.infer<typeof GeoFlightMapSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
