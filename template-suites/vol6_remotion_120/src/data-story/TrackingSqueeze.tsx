/**
 * R58 | 字距弹性挤压冲击 (<TrackingSqueeze>)
 */
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const TrackingSqueezeSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  text: z.string().default('REMOTION'),
});

const Inner: React.FC<z.infer<typeof TrackingSqueezeSchema>> = ({ text }) => {
  const frame = useCurrentFrame();
  const brand = useBrand();
  const p = usePresetSpring(frame, 4, 'nikePunchy');
  const tracking = interpolate(p, [0, 1], [0.45, -0.03]);

  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ fontSize: 124, fontWeight: 900, letterSpacing: `${tracking}em`, color: brand.colors.textPrimary, textAlign: 'center' }}>
        {text}
      </div>
    </AbsoluteFill>
  );
};

export const TrackingSqueeze: React.FC<z.infer<typeof TrackingSqueezeSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
