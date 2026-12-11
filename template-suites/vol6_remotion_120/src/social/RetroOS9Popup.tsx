/**
 * R91 | Mac OS 9 / Win95 复古桌面弹窗连环动画 (<RetroOS9Popup>)
 */
import React from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';
import { BrandIdSchema, BrandProvider, useBrand } from '../core/brandTokens';
import { usePresetSpring } from '../core/motionPresets';

export const RetroOS9PopupSchema = z.object({
  brandId: BrandIdSchema.default('apple-dark'),
  title: z.string().default('SYSTEM READY · VOL6.EXE'),
});

const Inner: React.FC<z.infer<typeof RetroOS9PopupSchema>> = ({ title }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const brand = useBrand();
  void frame;
  void fps;
  void brand;

      const p = usePresetSpring(frame, 8, 'swissCrisp', 16);
      const pct = Math.min(100, Math.round((frame / 80) * 100));
      return (
        <AbsoluteFill style={{ background: '#008080', alignItems: 'center', justifyContent: 'center', fontFamily: 'monospace' }}>
          <div style={{ width: 620, background: '#C0C0C0', border: '3px outset #FFFFFF', boxShadow: '8px 8px 0 #000', transform: `scale(${p})` }}>
            <div style={{ background: '#000080', color: '#FFF', padding: '8px 14px', fontWeight: 700, fontSize: 20 }}>{title}</div>
            <div style={{ padding: 28, color: '#000' }}>
              <div style={{ fontSize: 22, marginBottom: 18 }}>Loading 120 Remotion Modules... {pct}%</div>
              <div style={{ width: '100%', height: 28, background: '#FFF', border: '2px inset #808080' }}>
                <div style={{ width: `${pct}%`, height: '100%', background: '#000080' }} />
              </div>
            </div>
          </div>
        </AbsoluteFill>
      );
    
};

export const RetroOS9Popup: React.FC<z.infer<typeof RetroOS9PopupSchema>> = (props) => (
  <BrandProvider brandId={props.brandId}><Inner {...props} /></BrandProvider>
);
