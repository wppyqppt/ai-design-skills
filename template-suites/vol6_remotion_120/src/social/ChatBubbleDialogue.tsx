/**
 * R88 | 双人聊天 / 访谈对话气泡交替动效 (<ChatBubbleDialogue>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const ChatBubbleDialogueSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('为什么团队都在转向代码视频？'),
});

const Inner: React.FC<z.infer<typeof ChatBubbleDialogueSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const msgs = [
        { side: 'left', text: title, at: 6 },
        { side: 'right', text: '因为改一次 JSON 就能自动出 4 种画幅，完全不用手动重剪！', at: 32 },
        { side: 'left', text: '这也太省时间了吧，马上试一下！', at: 64 },
      ];
      return (
        <AbsoluteFill style={{ padding: 90, justifyContent: 'center', gap: 24 }}>
          {msgs.map((m, i) => {
            const p = usePresetSpring(frame, m.at, 'nikePunchy');
            return (
              <div key={i} style={{ alignSelf: m.side === 'right' ? 'flex-end' : 'flex-start', maxWidth: '72%', padding: '20px 28px', borderRadius: 22, background: m.side === 'right' ? brand.colors.accent : brand.colors.surface, color: m.side === 'right' ? '#FFF' : brand.colors.textPrimary, fontSize: 30, fontWeight: 600, opacity: p, transform: `scale(${0.85 + p * 0.15})` }}>
                {m.text}
              </div>
            );
          })}
        </AbsoluteFill>
      );
    
};

export const ChatBubbleDialogue: React.FC<z.infer<typeof ChatBubbleDialogueSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
