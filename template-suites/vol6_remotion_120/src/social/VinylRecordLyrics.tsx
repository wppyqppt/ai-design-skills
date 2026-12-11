/**
 * R100 | 3D 黑胶唱片机旋转 + 滚动歌词视频 (<VinylRecordLyrics>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { AudioSpectrum } from '../components/fx/AudioSpectrum';

export const VinylRecordLyricsSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('夜色与节拍在黑胶纹路中流淌'),
});

const Inner: React.FC<z.infer<typeof VinylRecordLyricsSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const spin = frame * 2.4;
      return (
        <AbsoluteFill style={{ padding: 80, flexDirection: 'row', alignItems: 'center', justifyContent: 'space-around' }}>
          <div style={{ width: 420, height: 420, borderRadius: 999, background: 'repeating-radial-gradient(#111 0px, #111 4px, #1F2937 5px, #111 7px)', border: '8px solid #090B10', transform: `rotate(${spin}deg)`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ width: 132, height: 132, borderRadius: 999, background: brand.colors.accent, display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#FFF', fontWeight: 800 }}>SIDE A</div>
          </div>
          <div style={{ maxWidth: '44%', display: 'flex', flexDirection: 'column', gap: 28 }}>
            <div style={{ fontSize: 48, fontWeight: 800, lineHeight: 1.35 }}>{title}</div>
            <AudioSpectrum variant="wave" bpm={96} width={520} height={110} />
          </div>
        </AbsoluteFill>
      );
    
};

export const VinylRecordLyrics: React.FC<z.infer<typeof VinylRecordLyricsSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
