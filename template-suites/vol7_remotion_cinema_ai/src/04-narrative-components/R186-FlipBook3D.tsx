import React from "react";
import { Easing, interpolate, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface FlipBookPage {
  title: string;
  body: string;
  pageNumber?: string;
  accent?: string;
}

export interface FlipBook3DProps {
  pages: FlipBookPage[];
  framesPerFlip?: number;
  width?: number;
  height?: number;
}

/** R186｜<FlipBook3D> 3D 翻页书本 / 画册组件 */
export const FlipBook3D: React.FC<FlipBook3DProps> = ({
  pages,
  framesPerFlip = 45,
  width = 960,
  height = 600,
}) => {
  const frame = useCurrentFrame();
  const activeIdx = Math.min(Math.max(0, pages.length - 2), Math.floor(frame / framesPerFlip));
  const localFrame = frame - activeIdx * framesPerFlip;
  const flipProgress = interpolate(localFrame, [10, framesPerFlip - 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.cubic),
  });

  const leftPage = pages[activeIdx] ?? { title: "Cover", body: "" };
  const rightPage = pages[activeIdx + 1] ?? leftPage;
  const nextPage = pages[activeIdx + 2] ?? rightPage;
  const angle = -180 * flipProgress;

  return (
    <div style={{ width, height, perspective: 1800, position: "relative", display: "flex" }}>
      <div
        style={{
          width: "50%",
          height: "100%",
          background: "#FAF8F5",
          borderRadius: "14px 0 0 14px",
          padding: 40,
          boxShadow: "inset -18px 0 28px rgba(0,0,0,0.08)",
          border: "1px solid rgba(0,0,0,0.08)",
          fontFamily: FONT_STACKS.serif,
          color: "#1C1917",
        }}
      >
        <div style={{ fontSize: 16, opacity: 0.5 }}>{leftPage.pageNumber ?? `0${activeIdx + 1}`}</div>
        <h3 style={{ fontSize: 34, marginTop: 18 }}>{leftPage.title}</h3>
        <p style={{ fontFamily: FONT_STACKS.sans, fontSize: 20, lineHeight: 1.6, marginTop: 16, color: "#44403C" }}>
          {leftPage.body}
        </p>
      </div>
      <div
        style={{
          width: "50%",
          height: "100%",
          position: "relative",
          transformStyle: "preserve-3d",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: "#F5F2EB",
            borderRadius: "0 14px 14px 0",
            padding: 40,
            boxShadow: "inset 18px 0 28px rgba(0,0,0,0.08)",
            border: "1px solid rgba(0,0,0,0.08)",
          }}
        >
          <div style={{ fontSize: 16, opacity: 0.5 }}>{nextPage.pageNumber ?? `0${activeIdx + 3}`}</div>
          <h3 style={{ fontFamily: FONT_STACKS.serif, fontSize: 34, marginTop: 18, color: "#1C1917" }}>{nextPage.title}</h3>
          <p style={{ fontFamily: FONT_STACKS.sans, fontSize: 20, lineHeight: 1.6, marginTop: 16, color: "#44403C" }}>
            {nextPage.body}
          </p>
        </div>
        <div
          style={{
            position: "absolute",
            inset: 0,
            transformOrigin: "left center",
            transform: `rotateY(${angle}deg)`,
            backfaceVisibility: "hidden",
            background: "#FFFDF9",
            borderRadius: "0 14px 14px 0",
            padding: 40,
            boxShadow: `inset 20px 0 32px rgba(0,0,0,${(0.06 + Math.sin(flipProgress * Math.PI) * 0.18).toFixed(3)})`,
            border: "1px solid rgba(0,0,0,0.08)",
          }}
        >
          <div style={{ fontSize: 16, opacity: 0.5 }}>{rightPage.pageNumber ?? `0${activeIdx + 2}`}</div>
          <h3 style={{ fontFamily: FONT_STACKS.serif, fontSize: 34, marginTop: 18, color: "#1C1917" }}>{rightPage.title}</h3>
          <p style={{ fontFamily: FONT_STACKS.sans, fontSize: 20, lineHeight: 1.6, marginTop: 16, color: "#44403C" }}>
            {rightPage.body}
          </p>
        </div>
      </div>
    </div>
  );
};
