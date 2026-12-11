import { continueRender, delayRender, staticFile } from "remotion";

export interface FontDescriptor {
  family: string;
  src: string;
  weight?: string;
  style?: string;
}

/** R211｜离线中英文字体预加载与防闪烁守卫（font-loader） */
export async function loadOfflineFonts(fonts: FontDescriptor[]): Promise<void> {
  const handle = delayRender("Loading offline WOFF2 fonts");
  try {
    const loaders = fonts.map(async (f) => {
      const url = f.src.startsWith("http") || f.src.startsWith("/") ? f.src : staticFile(f.src);
      const face = new FontFace(f.family, `url(${url}) format("woff2")`, {
        weight: f.weight ?? "400",
        style: f.style ?? "normal",
      });
      const loaded = await face.load();
      document.fonts.add(loaded);
    });
    await Promise.all(loaders);
  } finally {
    continueRender(handle);
  }
}
