import React from "react";
import { AbsoluteFill, useVideoConfig } from "remotion";
import type { FocalPoint } from "../shared/types";

export interface SmartReframeProps {
  children: React.ReactNode;
  focalPoint?: FocalPoint;
  sourceWidth?: number;
  sourceHeight?: number;
}

/** R217｜横屏 16:9 自动智能裁切竖屏 9:16 管线（<SmartReframe>） */
export const SmartReframe: React.FC<SmartReframeProps> = ({
  children,
  focalPoint = { x: 0.5, y: 0.5 },
  sourceWidth = 1920,
  sourceHeight = 1080,
}) => {
  const { width, height } = useVideoConfig();
  const isVertical = height > width;
  if (!isVertical) return <AbsoluteFill>{children}</AbsoluteFill>;

  const scale = Math.max(width / sourceWidth, height / sourceHeight);
  const scaledW = sourceWidth * scale;
  const scaledH = sourceHeight * scale;
  const maxOffsetX = Math.max(0, scaledW - width);
  const maxOffsetY = Math.max(0, scaledH - height);
  const offsetX = -maxOffsetX * Math.max(0, Math.min(1, focalPoint.x));
  const offsetY = -maxOffsetY * Math.max(0, Math.min(1, focalPoint.y));

  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <div
        style={{
          width: sourceWidth,
          height: sourceHeight,
          transformOrigin: "top left",
          transform: `translate(${offsetX}px, ${offsetY}px) scale(${scale})`,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
