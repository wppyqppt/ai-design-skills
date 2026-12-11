import React from "react";
import { Audio, Sequence, interpolate } from "remotion";

export const SFX_REGISTRY = {
  whoosh: "audio/sfx/whoosh.wav",
  whoosh_fast: "audio/sfx/whoosh_fast.wav",
  whoosh_deep: "audio/sfx/whoosh_deep.wav",
  pop: "audio/sfx/pop.wav",
  notification_pop: "audio/sfx/notification_pop.wav",
  click: "audio/sfx/click.wav",
  click_mechanical: "audio/sfx/click_mechanical.wav",
  shutter: "audio/sfx/shutter.wav",
  impact_sub: "audio/sfx/impact_sub.wav",
  stamp: "audio/sfx/stamp.wav",
  riser: "audio/sfx/riser.wav",
  chime_success: "audio/sfx/chime_success.wav",
  tick: "audio/sfx/tick.wav",
  page_flip: "audio/sfx/page_flip.wav",
  rewind: "audio/sfx/rewind.wav",
  glitch_short: "audio/sfx/glitch_short.wav",
} as const;

export type SfxType = keyof typeof SFX_REGISTRY;

export interface SFXProps {
  triggerFrame: number;
  type: SfxType;
  volume?: number;
  durationInFrames?: number;
  basePath?: string;
}

/** R208｜转场与微交互音效自动映射表（sfx-mapper） */
export const SFX: React.FC<SFXProps> = ({
  triggerFrame,
  type,
  volume = 0.6,
  durationInFrames = 30,
  basePath = "",
}) => {
  const src = basePath ? `${basePath.replace(/\/$/, "")}/${SFX_REGISTRY[type]}` : SFX_REGISTRY[type];
  return (
    <Sequence from={triggerFrame} durationInFrames={durationInFrames}>
      <Audio
        src={src}
        volume={(f) => {
          const fadeIn = interpolate(f, [0, 2], [0, 1], { extrapolateRight: "clamp" });
          const fadeOut = interpolate(f, [durationInFrames - 4, durationInFrames], [1, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          });
          return volume * fadeIn * fadeOut;
        }}
      />
    </Sequence>
  );
};
