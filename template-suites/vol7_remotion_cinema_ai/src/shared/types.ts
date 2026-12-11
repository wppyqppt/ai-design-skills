export type AspectVariant = "16:9" | "9:16" | "1:1" | "3:4";

export type ThemeMode = "dark" | "light";

export interface FocalPoint {
  /** Normalized horizontal focus [0, 1] */
  x: number;
  /** Normalized vertical focus [0, 1] */
  y: number;
}

export interface KpiMetric {
  label: string;
  value: number;
  unit?: string;
  prefix?: string;
  suffix?: string;
  delta?: string;
  decimals?: number;
}

export interface WordTimestamp {
  word: string;
  startSec: number;
  endSec: number;
  highlight?: boolean;
}

export interface SubtitleCue {
  id: number;
  startSec: number;
  endSec: number;
  text: string;
  speaker?: string;
}

export interface BrandIdentity {
  brandName: string;
  tagline?: string;
  website?: string;
  logoPath?: string;
  accentColor: string;
  secondaryColor?: string;
  backgroundColor?: string;
  ctaText?: string;
}

export interface BaseFilmProps {
  brand: BrandIdentity;
  variant?: AspectVariant;
  bgmPath?: string;
  voiceoverPath?: string;
  subtitles?: SubtitleCue[];
  showDebugHud?: boolean;
}

export interface SceneDescriptor {
  id: string;
  title: string;
  startFrame: number;
  durationInFrames: number;
  focalPoint?: FocalPoint;
}
