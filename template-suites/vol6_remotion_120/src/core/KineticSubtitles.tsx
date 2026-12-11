/**
 * R08 | 词级时间戳自动字幕引擎 (<KineticSubtitles>)
 * Paginates Whisper word timestamps into 4 master styles with smooth active-word highlight.
 */
import React from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { useBrand } from './brandTokens';

export const WordTimestampSchema = z.object({
  word: z.string(),
  start: z.number(),
  end: z.number(),
});
export type WordTimestamp = z.infer<typeof WordTimestampSchema>;

export const SubtitleStyleSchema = z.enum(['cinema', 'apple-pill', 'douyin-pop', 'economist-bar']);
export type SubtitleStyle = z.infer<typeof SubtitleStyleSchema>;

export const KineticSubtitles: React.FC<{
  words: WordTimestamp[];
  maxCharsPerLine?: number;
  styleVariant?: SubtitleStyle;
  secondaryLine?: string;
}> = ({ words, maxCharsPerLine = 16, styleVariant = 'apple-pill', secondaryLine }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  const timeSec = frame / fps;

  // Deterministic pagination by maxCharsPerLine
  const pages: WordTimestamp[][] = [];
  let current: WordTimestamp[] = [];
  let charCount = 0;
  for (const w of words) {
    if (charCount + w.word.length > maxCharsPerLine && current.length > 0) {
      pages.push(current);
      current = [];
      charCount = 0;
    }
    current.push(w);
    charCount += w.word.length;
  }
  if (current.length > 0) pages.push(current);

  const activePage =
    pages.find((p) => timeSec >= p[0].start && timeSec <= p[p.length - 1].end + 0.4) ?? pages[0] ?? [];

  const wrapperStyles: Record<SubtitleStyle, React.CSSProperties> = {
    cinema: {
      background: 'transparent',
      textShadow: '0 2px 12px rgba(0,0,0,0.85)',
      padding: '10px 24px',
    },
    'apple-pill': {
      background: 'rgba(18, 22, 30, 0.76)',
      backdropFilter: 'blur(18px)',
      border: '1px solid rgba(255,255,255,0.14)',
      borderRadius: 999,
      padding: '14px 32px',
    },
    'douyin-pop': {
      background: 'transparent',
      padding: '8px 20px',
    },
    'economist-bar': {
      background: brand.colors.surface,
      borderLeft: `6px solid ${brand.colors.accent}`,
      padding: '14px 28px',
      borderRadius: 4,
    },
  };

  return (
    <div
      style={{
        position: 'absolute',
        left: '6%',
        right: '6%',
        bottom: '10%',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        gap: 8,
      }}
    >
      <div style={{ ...wrapperStyles[styleVariant], display: 'flex', flexWrap: 'wrap', gap: 10, justifyContent: 'center' }}>
        {activePage.map((item, idx) => {
          const isActive = timeSec >= item.start && timeSec <= item.end;
          return (
            <span
              key={`${item.word}-${idx}`}
              style={{
                fontSize: styleVariant === 'douyin-pop' ? 46 : 36,
                fontWeight: isActive ? 800 : 500,
                color:
                  isActive
                    ? styleVariant === 'douyin-pop'
                      ? '#FACC15'
                      : brand.colors.accent
                    : styleVariant === 'economist-bar'
                    ? brand.colors.textPrimary
                    : '#FFFFFF',
                transform: isActive && styleVariant === 'douyin-pop' ? 'scale(1.12)' : 'scale(1)',
                display: 'inline-block',
                padding: isActive && styleVariant === 'apple-pill' ? '0 8px' : 0,
                borderRadius: 8,
                backgroundColor:
                  isActive && styleVariant === 'apple-pill' ? 'rgba(59,130,246,0.22)' : 'transparent',
              }}
            >
              {item.word}
            </span>
          );
        })}
      </div>
      {secondaryLine && (
        <div style={{ fontSize: 22, color: 'rgba(255,255,255,0.82)', letterSpacing: '0.02em' }}>
          {secondaryLine}
        </div>
      )}
    </div>
  );
};
