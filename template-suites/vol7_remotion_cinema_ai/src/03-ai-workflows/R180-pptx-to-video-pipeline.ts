export interface ExtractedPptxSlide {
  slideNumber: number;
  title: string;
  bodyLines: string[];
  speakerNotes: string;
  imagePaths: string[];
}

/** R180｜PPTX 解析 → 自动加动效与旁白视频转换器 */
export function pptxSlidesToRemotionProps(slides: ExtractedPptxSlide[], fps = 30) {
  return slides.map((slide) => {
    const words = slide.speakerNotes.trim().split(/\s+/).filter(Boolean).length;
    const estSeconds = Math.max(4, Math.min(18, Math.ceil(words / 2.6)));
    return {
      ...slide,
      durationInFrames: estSeconds * fps,
      ttsScript: slide.speakerNotes || `${slide.title}。${slide.bodyLines.join("，")}`,
    };
  });
}
