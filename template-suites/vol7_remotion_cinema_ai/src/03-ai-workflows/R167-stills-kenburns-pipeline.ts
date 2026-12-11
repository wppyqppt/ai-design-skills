import fs from "node:fs";
import path from "node:path";

export type KenBurnsDirection = "push-in" | "pull-out" | "pan-left" | "pan-right";

export interface KenBurnsShot {
  index: number;
  imagePath: string;
  direction: KenBurnsDirection;
  durationInFrames: number;
  transition: "luma-wipe" | "crossfade";
}

const DIRECTIONS: KenBurnsDirection[] = ["push-in", "pan-right", "pull-out", "pan-left"];

/** R167｜AI 静图序列 → 自动 Ken Burns 电影故事片管线 */
export function buildKenBurnsTimeline(
  imageDir: string,
  fps = 30,
  secondsPerShot = 4.5,
): KenBurnsShot[] {
  const files = fs
    .readdirSync(imageDir)
    .filter((f) => /\.(png|jpe?g|webp)$/i.test(f))
    .sort();
  return files.map((file, index) => ({
    index,
    imagePath: path.join(imageDir, file),
    direction: DIRECTIONS[index % DIRECTIONS.length],
    durationInFrames: Math.round(secondsPerShot * fps),
    transition: index % 2 === 0 ? "luma-wipe" : "crossfade",
  }));
}
