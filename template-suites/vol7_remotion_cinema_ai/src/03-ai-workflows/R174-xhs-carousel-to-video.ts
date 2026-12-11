export interface XhsSlideSlot {
  imagePath: string;
  headline: string;
  circleCallout?: { x: number; y: number; label: string };
}

/** R174｜小红书静态轮播套图一键升级为动态视频 */
export function carouselToVideoTimeline(slides: XhsSlideSlot[], fps = 30, secPerSlide = 3.2) {
  const framesPerSlide = Math.round(secPerSlide * fps);
  return {
    width: 1080,
    height: 1440,
    fps,
    totalDurationInFrames: slides.length * framesPerSlide,
    scenes: slides.map((slide, idx) => ({
      ...slide,
      startFrame: idx * framesPerSlide,
      durationInFrames: framesPerSlide,
      transition: "page-flip" as const,
    })),
  };
}
