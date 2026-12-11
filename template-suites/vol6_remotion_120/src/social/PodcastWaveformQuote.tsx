/**
 * R82 | 1:1 播客音频波形 + 逐词高亮金句卡 (<PodcastWaveformQuote>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { AudioSpectrum } from '../components/fx/AudioSpectrum';

export const PodcastWaveformQuoteSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('设计工程化正在重塑视频制作'),
});

const Inner: React.FC<z.infer<typeof PodcastWaveformQuoteSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      return (
        <AbsoluteFill style={{ padding: 72, justifyContent: 'space-between', alignItems: 'center', textAlign: 'center' }}>
          <div style={{ fontSize: 22, letterSpacing: '0.2em', color: brand.colors.accent, fontFamily: brand.typography.mono }}>PODCAST CLIP · EP.42</div>
          <div style={{ fontSize: 48, fontWeight: 800, lineHeight: 1.35, maxWidth: '88%' }}>“{title}”</div>
          <AudioSpectrum variant="bars" bpm={108} barCount={36} width={780} height={140} />
        </AbsoluteFill>
      );
    
};

export const PodcastWaveformQuote: React.FC<z.infer<typeof PodcastWaveformQuoteSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
