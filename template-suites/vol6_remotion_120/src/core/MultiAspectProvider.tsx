/**
 * R06 | 一稿四画幅自适应画布系统 (Multi-Aspect Composition)
 * Adapts layout orientation, padding, and type scale across 16:9, 9:16, 1:1, and 4:5.
 */
import { useVideoConfig } from 'remotion';

export type AspectCategory = '16:9' | '9:16' | '1:1' | '4:5';

export interface AspectLayout {
  category: AspectCategory;
  isVertical: boolean;
  isSquare: boolean;
  scale: number;
  padX: number;
  padY: number;
  h1Size: number;
  h2Size: number;
  bodySize: number;
  gridCols: number;
}

export function useAspectLayout(): AspectLayout {
  const { width, height } = useVideoConfig();
  const ratio = width / height;

  if (ratio > 1.35) {
    return {
      category: '16:9',
      isVertical: false,
      isSquare: false,
      scale: width / 1920,
      padX: Math.round(width * 0.065),
      padY: Math.round(height * 0.075),
      h1Size: Math.round(width * 0.042),
      h2Size: Math.round(width * 0.025),
      bodySize: Math.round(width * 0.0145),
      gridCols: 3,
    };
  }
  if (ratio < 0.7) {
    return {
      category: '9:16',
      isVertical: true,
      isSquare: false,
      scale: width / 1080,
      padX: Math.round(width * 0.075),
      padY: Math.round(height * 0.11),
      h1Size: Math.round(width * 0.068),
      h2Size: Math.round(width * 0.042),
      bodySize: Math.round(width * 0.028),
      gridCols: 1,
    };
  }
  if (ratio < 0.92) {
    return {
      category: '4:5',
      isVertical: true,
      isSquare: false,
      scale: width / 1080,
      padX: Math.round(width * 0.07),
      padY: Math.round(height * 0.08),
      h1Size: Math.round(width * 0.06),
      h2Size: Math.round(width * 0.036),
      bodySize: Math.round(width * 0.024),
      gridCols: 2,
    };
  }
  return {
    category: '1:1',
    isVertical: false,
    isSquare: true,
    scale: width / 1080,
    padX: Math.round(width * 0.07),
    padY: Math.round(height * 0.07),
    h1Size: Math.round(width * 0.056),
    h2Size: Math.round(width * 0.034),
    bodySize: Math.round(width * 0.023),
    gridCols: 2,
  };
}
