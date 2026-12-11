import React from "react";
import { AbsoluteFill } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export interface BrandComplianceWrapperProps {
  children: React.ReactNode;
  watermarkText?: string;
  copyrightOwner: string;
  year?: number;
  dataSourceNote?: string;
  disclaimer?: string;
}

/** R183｜品牌合规角标、水印与免责声明自动注入中间件 */
export const BrandComplianceWrapper: React.FC<BrandComplianceWrapperProps> = ({
  children,
  watermarkText,
  copyrightOwner,
  year = 2026,
  dataSourceNote,
  disclaimer,
}) => (
  <AbsoluteFill>
    {children}
    {watermarkText ? (
      <div
        style={{
          position: "absolute",
          top: 32,
          right: 40,
          fontFamily: FONT_STACKS.mono,
          fontSize: 16,
          color: "rgba(255,255,255,0.34)",
          letterSpacing: "0.08em",
          pointerEvents: "none",
        }}
      >
        {watermarkText}
      </div>
    ) : null}
    <div
      style={{
        position: "absolute",
        bottom: 18,
        left: 40,
        right: 40,
        display: "flex",
        justifyContent: "space-between",
        fontFamily: FONT_STACKS.sans,
        fontSize: 13,
        color: "rgba(255,255,255,0.48)",
        pointerEvents: "none",
      }}
    >
      <span>{dataSourceNote ?? ""}</span>
      <span>{disclaimer ? `${disclaimer} · ` : ""}© {year} {copyrightOwner}</span>
    </div>
  </AbsoluteFill>
);
