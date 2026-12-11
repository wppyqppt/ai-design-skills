export interface SkuItem {
  sku: string;
  title: string;
  category: "beauty" | "tech" | "food" | "fashion";
  imagePath: string;
  sellingPoints: string[];
  originalPrice: number;
  salePrice: number;
}

const CATEGORY_TOKENS: Record<SkuItem["category"], { accent: string; bg: string; bgm: string }> = {
  beauty: { accent: "#D97757", bg: "#FDF8F5", bgm: "audio/bgm_soft_lounge.mp3" },
  tech: { accent: "#22D3EE", bg: "#05070D", bgm: "audio/bgm_tech_pulse.mp3" },
  food: { accent: "#EA580C", bg: "#FFF7ED", bgm: "audio/bgm_upbeat_acoustic.mp3" },
  fashion: { accent: "#A855F7", bg: "#09090B", bgm: "audio/bgm_runway_beat.mp3" },
};

/** R173｜电商 SKU 表格批量生产 100 条带货短视频 */
export function buildSkuRenderQueue(items: SkuItem[]) {
  return items.map((item) => {
    const token = CATEGORY_TOKENS[item.category];
    const discountPct = item.originalPrice > 0
      ? Math.round(((item.originalPrice - item.salePrice) / item.originalPrice) * 100)
      : 0;
    return {
      outputPath: `out/sku_${item.sku}_9x16.mp4`,
      props: { ...item, discountPct, ...token },
    };
  });
}
