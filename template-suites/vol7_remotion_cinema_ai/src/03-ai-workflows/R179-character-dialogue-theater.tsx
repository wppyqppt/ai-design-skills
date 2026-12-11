import React from "react";
import { AbsoluteFill, Img, useCurrentFrame } from "remotion";
import { FONT_STACKS } from "../shared/tokens";

export type CharacterMood = "calm" | "happy" | "surprised";

export interface DialogueLine {
  speaker: string;
  text: string;
  mood: CharacterMood;
  startFrame: number;
  endFrame: number;
}

export interface CharacterDialogueTheaterProps {
  sprites: Record<CharacterMood, string>;
  lines: DialogueLine[];
  accentColor?: string;
}

/** R179｜AI 角色立绘微动 + 对话剧场生成器 */
export const CharacterDialogueTheater: React.FC<CharacterDialogueTheaterProps> = ({
  sprites,
  lines,
  accentColor = "#22D3EE",
}) => {
  const frame = useCurrentFrame();
  const active = lines.find((l) => frame >= l.startFrame && frame < l.endFrame) ?? lines[0];
  const breatheY = Math.sin(frame * 0.14) * 5;
  const talkBounce = active ? Math.abs(Math.sin(frame * 0.45)) * 4 : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: "#0B1120", justifyContent: "flex-end", alignItems: "center", padding: 64 }}>
      {active && sprites[active.mood] ? (
        <Img
          src={sprites[active.mood]}
          style={{
            height: 520,
            objectFit: "contain",
            transform: `translateY(${breatheY - talkBounce}px)`,
            marginBottom: -20,
          }}
        />
      ) : null}
      <div
        style={{
          width: "100%",
          maxWidth: 1180,
          background: "rgba(15, 23, 42, 0.84)",
          border: `1px solid ${accentColor}`,
          backdropFilter: "blur(18px)",
          borderRadius: 24,
          padding: "28px 36px",
          fontFamily: FONT_STACKS.sans,
        }}
      >
        <div style={{ fontSize: 20, fontWeight: 700, color: accentColor, marginBottom: 8 }}>{active?.speaker ?? "Host"}</div>
        <div style={{ fontSize: 30, color: "#F8FAFC", lineHeight: 1.5 }}>{active?.text ?? ""}</div>
      </div>
    </AbsoluteFill>
  );
};
