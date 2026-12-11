export interface ShortsScriptBeat {
  type: "hook" | "point" | "code" | "outro";
  title: string;
  body: string;
  durationInFrames: number;
}

/** R168｜Markdown / 公众号长文一键转 60s 讲解短视频 */
export function markdownToShortsStoryboard(markdown: string, fps = 30): ShortsScriptBeat[] {
  const lines = markdown.split(/\r?\n/);
  const beats: ShortsScriptBeat[] = [];
  let inCode = false;
  let codeBuf: string[] = [];

  for (const line of lines) {
    if (line.trim().startsWith("```")) {
      if (inCode) {
        beats.push({ type: "code", title: "Code Demo", body: codeBuf.join("\n"), durationInFrames: 6 * fps });
        codeBuf = [];
      }
      inCode = !inCode;
      continue;
    }
    if (inCode) {
      codeBuf.push(line);
      continue;
    }
    if (line.startsWith("# ")) {
      beats.push({ type: "hook", title: line.slice(2).trim(), body: "", durationInFrames: 4 * fps });
    } else if (line.startsWith("## ")) {
      beats.push({ type: "point", title: line.slice(3).trim(), body: "", durationInFrames: 5 * fps });
    } else if (line.trim().startsWith("- ") && beats.length > 0) {
      beats[beats.length - 1].body += (beats[beats.length - 1].body ? "\n" : "") + line.trim().slice(2);
    }
  }
  beats.push({ type: "outro", title: "关注获取完整源码与教程", body: "", durationInFrames: 4 * fps });
  return beats;
}
