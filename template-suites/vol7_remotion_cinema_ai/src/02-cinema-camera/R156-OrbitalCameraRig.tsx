import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export interface OrbitalCameraRigProps {
  radiusX?: number;
  radiusZ?: number;
  elevationY?: number;
  startAngleDeg?: number;
  sweepAngleDeg?: number;
  target?: [number, number, number];
  /** Render prop receiving computed camera position and lookAt target for @remotion/three <ThreeCanvas> */
  children: (cameraState: {
    position: [number, number, number];
    lookAt: [number, number, number];
    angleDeg: number;
  }) => React.ReactNode;
}

/** R156｜360° 虚拟轨道环绕镜头（<OrbitalCameraRig>） */
export const OrbitalCameraRig: React.FC<OrbitalCameraRigProps> = ({
  radiusX = 6,
  radiusZ = 5,
  elevationY = 2.2,
  startAngleDeg = 0,
  sweepAngleDeg = 360,
  target = [0, 0, 0],
  children,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const progress = interpolate(frame, [0, Math.max(1, durationInFrames - 1)], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.sin),
  });

  const angleDeg = startAngleDeg + sweepAngleDeg * progress;
  const rad = (angleDeg * Math.PI) / 180;
  const position: [number, number, number] = [
    target[0] + Math.cos(rad) * radiusX,
    target[1] + elevationY,
    target[2] + Math.sin(rad) * radiusZ,
  ];

  return <>{children({ position, lookAt: target, angleDeg })}</>;
};
