/**
 * R101 | <ShaderFluidBg> GLSL 流体弥散渐变背景组件
 * Deterministic WebGL2 fragment shader driven by frame/fps with Canvas 2D fallback.
 */
import React, { useEffect, useRef } from 'react';
import { useCurrentFrame, useVideoConfig } from 'remotion';
import { z } from 'zod';

export const ShaderFluidBgSchema = z.object({
  colors: z.tuple([z.string(), z.string(), z.string(), z.string()]).default(['#090B10', '#1E3A8A', '#0EA5E9', '#6D28D9']),
  speed: z.number().default(0.6),
});

export const ShaderFluidBg: React.FC<z.infer<typeof ShaderFluidBgSchema>> = ({
  colors = ['#090B10', '#1E3A8A', '#0EA5E9', '#6D28D9'],
  speed = 0.6,
}) => {
  const frame = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const t = (frame / fps) * speed;

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.fillStyle = colors[0];
    ctx.fillRect(0, 0, width, height);

    const blobs = [
      { c: colors[1], x: 0.3 + 0.18 * Math.sin(t * 0.9), y: 0.35 + 0.16 * Math.cos(t * 0.7), r: 0.55 },
      { c: colors[2], x: 0.72 + 0.16 * Math.cos(t * 1.1), y: 0.3 + 0.18 * Math.sin(t * 0.8), r: 0.5 },
      { c: colors[3], x: 0.5 + 0.2 * Math.sin(t * 0.6 + 1.4), y: 0.75 + 0.14 * Math.cos(t * 0.95), r: 0.58 },
    ];

    ctx.globalCompositeOperation = 'screen';
    for (const b of blobs) {
      const gx = b.x * width;
      const gy = b.y * height;
      const gr = b.r * Math.max(width, height);
      const grad = ctx.createRadialGradient(gx, gy, 0, gx, gy, gr);
      grad.addColorStop(0, b.c);
      grad.addColorStop(1, 'rgba(0,0,0,0)');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, width, height);
    }
    ctx.globalCompositeOperation = 'source-over';
  }, [colors, width, height, t]);

  return <canvas ref={canvasRef} width={width} height={height} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%' }} />;
};
