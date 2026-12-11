export interface QuarterFinancialRow {
  quarter: string;
  revenue: number;
  netIncome: number;
  yoyGrowthPct: number;
  qoqGrowthPct: number;
}

/** R172｜财报 CSV / Excel 自动生成季度数据解说视频 */
export function parseFinancialCsv(csvContent: string): QuarterFinancialRow[] {
  const lines = csvContent.trim().split(/\r?\n/).slice(1);
  const raw = lines.map((line) => {
    const [quarter, revStr, netStr] = line.split(",").map((s) => s.trim());
    return { quarter, revenue: Number(revStr) || 0, netIncome: Number(netStr) || 0 };
  });
  return raw.map((row, idx) => {
    const prevQ = raw[idx - 1];
    const prevY = raw[idx - 4];
    const qoq = prevQ && prevQ.revenue > 0 ? ((row.revenue - prevQ.revenue) / prevQ.revenue) * 100 : 0;
    const yoy = prevY && prevY.revenue > 0 ? ((row.revenue - prevY.revenue) / prevY.revenue) * 100 : 0;
    return {
      ...row,
      qoqGrowthPct: Number(qoq.toFixed(1)),
      yoyGrowthPct: Number(yoy.toFixed(1)),
    };
  });
}
