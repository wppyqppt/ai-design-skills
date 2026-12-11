export interface ExecSlideItem {
  template: "SlideCover" | "SlideMonumentalKPI" | "SlideConsultingChart" | "SlideSummary";
  heading: string;
  bullets?: string[];
  metricValue?: string;
}

/** R170｜Notion / 飞书文档一键转高管汇报视频 Deck */
export function outlineToExecDeck(docMarkdown: string): ExecSlideItem[] {
  const sections = docMarkdown.split(/^##\s+/m).filter(Boolean);
  return sections.map((sec, idx) => {
    const [firstLine, ...rest] = sec.trim().split(/\r?\n/);
    const bullets = rest.filter((l) => l.trim().startsWith("-")).map((l) => l.replace(/^\s*-\s*/, ""));
    const numberMatch = sec.match(/(\d+(?:\.\d+)?%?|\$[\d,.]+[KMB]?)/);
    if (idx === 0) return { template: "SlideCover", heading: firstLine.replace(/^#\s*/, ""), bullets };
    if (numberMatch && bullets.length <= 2) {
      return { template: "SlideMonumentalKPI", heading: firstLine, metricValue: numberMatch[1], bullets };
    }
    if (sec.includes("|")) return { template: "SlideConsultingChart", heading: firstLine, bullets };
    return { template: "SlideSummary", heading: firstLine, bullets };
  });
}
