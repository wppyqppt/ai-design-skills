/**
 * R111 | <CodeSpotlightWindow> 语法高亮 + 行聚焦代码窗组件
 */
import React from 'react';
import { useBrand } from '../../core/brandTokens';

export const CodeSpotlightWindow: React.FC<{
  title?: string;
  lines: string[];
  focusLines?: number[];
  fontSize?: number;
}> = ({ title = 'index.tsx', lines, focusLines = [], fontSize = 20 }) => {
  const brand = useBrand();
  const hasFocus = focusLines.length > 0;

  return (
    <div
      style={{
        borderRadius: 16,
        overflow: 'hidden',
        backgroundColor: '#0D1117',
        border: '1px solid rgba(255,255,255,0.12)',
        boxShadow: '0 24px 64px rgba(0,0,0,0.45)',
        fontFamily: brand.typography.mono,
      }}
    >
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '12px 18px', borderBottom: '1px solid rgba(255,255,255,0.08)', background: '#161B22' }}>
        <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FF5F56' }} />
        <span style={{ width: 12, height: 12, borderRadius: 99, background: '#FFBD2E' }} />
        <span style={{ width: 12, height: 12, borderRadius: 99, background: '#27C93F' }} />
        <span style={{ marginLeft: 12, color: '#8B949E', fontSize: 14 }}>{title}</span>
      </div>
      <div style={{ padding: '18px 0' }}>
        {lines.map((line, i) => {
          const lineNo = i + 1;
          const isFocused = !hasFocus || focusLines.includes(lineNo);
          return (
            <div
              key={lineNo}
              style={{
                display: 'flex',
                padding: '4px 20px',
                borderLeft: `4px solid ${isFocused && hasFocus ? brand.colors.accent : 'transparent'}`,
                backgroundColor: isFocused && hasFocus ? 'rgba(59,130,246,0.12)' : 'transparent',
                opacity: isFocused ? 1 : 0.32,
                filter: isFocused ? undefined : 'blur(0.6px)',
                fontSize,
                lineHeight: 1.55,
                color: '#E6EDF3',
              }}
            >
              <span style={{ width: 42, color: '#6E7681', userSelect: 'none' }}>{lineNo}</span>
              <span style={{ whiteSpace: 'pre' }}>{line}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
