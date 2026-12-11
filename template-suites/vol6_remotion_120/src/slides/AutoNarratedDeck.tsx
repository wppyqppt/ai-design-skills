/**
 * R34 | 动态 PPT 19：全自动配音自运行视频 Deck 编排器 (<AutoNarratedDeck>)
 */
import React from 'react';
import { Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider } from '../core/brandTokens';
import { SlideCover } from './SlideCover';
import { SlideMonumentalKPI } from './SlideMonumentalKPI';
import { SlideClosing } from './SlideClosing';

export const DeckSlideItemSchema = z.object({
  slideType: z.enum(['cover', 'kpi', 'closing']),
  durationSec: z.number().min(1).default(4),
  audioSrc: z.string().optional(),
  title: z.string().optional(),
});

export const AutoNarratedDeckSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  slides: z.array(DeckSlideItemSchema).default([
    { slideType: 'cover', durationSec: 4, title: '全自动配音演示 Deck' },
    { slideType: 'kpi', durationSec: 4, title: '核心经营指标突破' },
    { slideType: 'closing', durationSec: 4, title: '感谢观看' },
  ]),
});

export const AutoNarratedDeck: React.FC<z.infer<typeof AutoNarratedDeckSchema>> = ({ brandId, slides }) => {
  const { fps } = useVideoConfig();
  let offset = 0;

  return (
    <BrandProvider brandId={brandId}>
      {slides.map((slide, idx) => {
        const durFrames = Math.round(slide.durationSec * fps);
        const from = offset;
        offset += durFrames;
        return (
          <Sequence key={idx} from={from} durationInFrames={durFrames}>
            {slide.audioSrc && <Audio src={staticFile(slide.audioSrc)} />}
            {slide.slideType === 'cover' && (
              <SlideCover brandId={brandId} badge="AUTO DECK" title={slide.title ?? '封面页'} subtitle="JSON 剧本驱动自动计算时间轴" presenter="Remotion" date="2026.12" bgAssetPath="" />
            )}
            {slide.slideType === 'kpi' && (
              <SlideMonumentalKPI
                brandId={brandId}
                headline={slide.title ?? '核心指标'}
                conclusion="改文案与配音即可全自动重渲染整部视频。"
                items={[
                  { label: '自动化率', value: 98, decimals: 0, suffix: '%', delta: '+45pt' },
                  { label: '交付提速', value: 12, decimals: 0, suffix: '×', delta: '全流程' },
                ]}
              />
            )}
            {slide.slideType === 'closing' && (
              <SlideClosing brandId={brandId} headline={slide.title ?? '感谢聆听'} website="https://example.com" email="hello@example.com" />
            )}
          </Sequence>
        );
      })}
    </BrandProvider>
  );
};
