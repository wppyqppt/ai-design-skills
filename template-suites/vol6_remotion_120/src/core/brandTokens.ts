/**
 * R01 | 标准化 Remotion + Brand Token + Zod 工程脚手架
 * Loads brands/*.json, verifies WCAG contrast, and injects CSS variables.
 */
import React from 'react';
import { z } from 'zod';
import appleDark from '../../brands/apple-dark.json';
import consultingLight from '../../brands/consulting-light.json';
import easternInk from '../../brands/eastern-ink.json';

export const BrandIdSchema = z.enum(['apple-dark', 'consulting-light', 'eastern-ink']);
export type BrandId = z.infer<typeof BrandIdSchema>;

export interface BrandToken {
  id: BrandId;
  name: string;
  mode: 'dark' | 'light';
  colors: {
    bg: string;
    surface: string;
    surfaceElevated: string;
    textPrimary: string;
    textSecondary: string;
    accent: string;
    accentSecondary: string;
    positive: string;
    negative: string;
    border: string;
  };
  typography: {
    display: string;
    body: string;
    mono: string;
    serif: string;
  };
  radii: {
    card: number;
    pill: number;
    sm: number;
  };
}

const BRAND_MAP: Record<BrandId, BrandToken> = {
  'apple-dark': appleDark as BrandToken,
  'consulting-light': consultingLight as BrandToken,
  'eastern-ink': easternInk as BrandToken,
};

export function loadBrandToken(brandId: BrandId = 'apple-dark'): BrandToken {
  return BRAND_MAP[brandId] ?? BRAND_MAP['apple-dark'];
}

function hexToRgb(hex: string): [number, number, number] {
  const clean = hex.replace('#', '');
  const full = clean.length === 3 ? clean.split('').map((c) => c + c).join('') : clean;
  const num = parseInt(full, 16);
  return [(num >> 16) & 255, (num >> 8) & 255, num & 255];
}

function relativeLuminance(hex: string): number {
  const [r, g, b] = hexToRgb(hex).map((v) => {
    const s = v / 255;
    return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function getContrastRatio(hexA: string, hexB: string): number {
  const l1 = relativeLuminance(hexA);
  const l2 = relativeLuminance(hexB);
  const lighter = Math.max(l1, l2);
  const darker = Math.min(l1, l2);
  return (lighter + 0.05) / (darker + 0.05);
}

export function ensureAccessibleText(bgHex: string, preferredHex: string): string {
  if (!bgHex.startsWith('#') || !preferredHex.startsWith('#')) return preferredHex;
  if (getContrastRatio(bgHex, preferredHex) >= 4.5) return preferredHex;
  return getContrastRatio(bgHex, '#FFFFFF') >= getContrastRatio(bgHex, '#111827')
    ? '#FFFFFF'
    : '#111827';
}

export const BrandContext = React.createContext<BrandToken>(loadBrandToken('apple-dark'));

export const BrandProvider: React.FC<{ brandId?: BrandId; children: React.ReactNode }> = ({
  brandId = 'apple-dark',
  children,
}) => {
  const token = loadBrandToken(brandId);
  const cssVars: React.CSSProperties = {
    ['--brand-bg' as string]: token.colors.bg,
    ['--brand-surface' as string]: token.colors.surface,
    ['--brand-text' as string]: ensureAccessibleText(token.colors.bg, token.colors.textPrimary),
    ['--brand-muted' as string]: token.colors.textSecondary,
    ['--brand-accent' as string]: token.colors.accent,
    ['--brand-accent-2' as string]: token.colors.accentSecondary,
    ['--brand-font-display' as string]: token.typography.display,
    ['--brand-font-body' as string]: token.typography.body,
    ['--brand-font-mono' as string]: token.typography.mono,
    width: '100%',
    height: '100%',
    backgroundColor: token.colors.bg,
    color: ensureAccessibleText(token.colors.bg, token.colors.textPrimary),
    fontFamily: token.typography.body,
  };
  return (
    <BrandContext.Provider value={token}>
      <div style={cssVars}>{children}</div>
    </BrandContext.Provider>
  );
};

export const useBrand = (): BrandToken => React.useContext(BrandContext);
