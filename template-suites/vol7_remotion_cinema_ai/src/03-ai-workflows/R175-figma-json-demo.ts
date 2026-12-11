export interface FigmaLayerNode {
  id: string;
  name: string;
  x: number;
  y: number;
  width: number;
  height: number;
  zIndex: number;
  clickable?: boolean;
}

/** R175｜Figma 设计稿节点 JSON 自动转产品演示片 */
export function figmaNodesToAnimationPlan(nodes: FigmaLayerNode[], fps = 30) {
  const sorted = [...nodes].sort((a, b) => a.zIndex - b.zIndex);
  return sorted.map((node, i) => ({
    ...node,
    enterFrame: i * 6,
    parallaxDepth: 1 + node.zIndex * 0.08,
    cursorTargetFrame: node.clickable ? Math.round(fps * 1.5 + i * 18) : null,
  }));
}
