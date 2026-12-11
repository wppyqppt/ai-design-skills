/**
 * R33 | 动态 PPT 18：演讲者画中画口播联动母版 (<SlideWithPresenterPiP>)
 */
import React from 'react';
import { AbsoluteFill, OffthreadVideo, staticFile } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { SlideCover } from './SlideCover';

export const SlideWithPresenterPiPSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  presenterVideoSrc: z.string().default(''),
  pipShape: z.enum(['circle', 'rounded']).default('rounded'),
  pipPosition: z.enum(['bottom-right', 'bottom-left']).default('bottom-right'),
  presenterLabel: z.string().default('主讲人实时画面'),
});

export const SlideWithPresenterPiP: React.FC<z.infer<typeof SlideWithPresenterPiPSchema> & { children?: React.ReactNode }> = ({
  brandId,
  presenterVideoSrc,
  pipShape = 'rounded',
  pipPosition = 'bottom-right',
  presenterLabel = '主讲人实时画面',
  children,
}) => {
  return (
    <BrandProvider brandId={brandId}>
      <AbsoluteFill>
        {children ?? <SlideCover brandId={brandId} badge="RECORDED KEYNOTE" title="演讲者画中画母版" subtitle="自动避让主视觉图表区域" presenter="Presenter PiP" date="2026.12" bgAssetPath="" />}
        <div
          style={{
            position: 'absolute',
            bottom: 36,
            right: pipPosition === 'bottom-right' ? 36 : undefined,
            left: pipPosition === 'bottom-left' ? 36 : undefined,
            width: pipShape === 'circle' ? 240 : 320,
            height: pipShape === 'circle' ? 240 : 200,
            borderRadius: pipShape === 'circle' ? 999 : 20,
            overflow: 'hidden',
            border: '2px solid rgba(255,255,255,0.28)',
            boxShadow: '0 20px 50px rgba(0,0,0,0.5)',
            background: 'linear-gradient(135deg, #1E293B, #0F172A)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            color: '#94A3B8',
            fontSize: 18,
            zIndex: 50,
          }}
        >
          {presenterVideoSrc ? (
            <OffthreadVideo src={staticFile(presenterVideoSrc)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          ) : (
            <span>{presenterLabel}</span>
          )}
        </div>
      </AbsoluteFill>
    </BrandProvider>
  );
};
