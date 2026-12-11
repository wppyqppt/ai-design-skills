import React, { useEffect, useRef } from 'react';
import { AbsoluteFill, continueRender, delayRender, useCurrentFrame, useVideoConfig } from 'remotion';

export interface HtmlMotionBridgeProps {
  htmlPath: string;
}

/**
 * Drives any Vol.2 offline HTML template deterministically inside Remotion
 * by invoking iframe.contentWindow.renderAt(frame / fps) on every frame.
 */
export const HtmlMotionBridge: React.FC<HtmlMotionBridgeProps> = ({ htmlPath }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const iframeRef = useRef<HTMLIFrameElement>(null);
  const [handle] = React.useState(() => delayRender('Loading deterministic HTML motion template'));
  const readyRef = useRef(false);

  const renderFrame = () => {
    const win = iframeRef.current?.contentWindow as (Window & { renderAt?: (t: number) => void }) | null;
    if (win && typeof win.renderAt === 'function') {
      win.renderAt(frame / fps);
    }
  };

  useEffect(() => {
    if (readyRef.current) {
      renderFrame();
    }
  }, [frame, fps]);

  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <iframe
        ref={iframeRef}
        src={`${htmlPath}?headless=1`}
        style={{ width: '100%', height: '100%', border: 'none' }}
        onLoad={() => {
          readyRef.current = true;
          renderFrame();
          continueRender(handle);
        }}
      />
    </AbsoluteFill>
  );
};
