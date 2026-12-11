export interface ReleaseVideoProps {
  version: string;
  features: string[];
  fixes: string[];
  perf: string[];
  contributors: string[];
}

/** R169｜GitHub Release / PR 自动生成每周发版视频 */
export function parseReleaseNotesToProps(version: string, rawNotes: string): ReleaseVideoProps {
  const features: string[] = [];
  const fixes: string[] = [];
  const perf: string[] = [];
  const contributors = new Set<string>();

  for (const line of rawNotes.split(/\r?\n/)) {
    const trimmed = line.trim().replace(/^[-*]\s*/, "");
    const mention = trimmed.match(/@([a-zA-Z0-9_-]+)/g);
    mention?.forEach((m) => contributors.add(m));
    if (/^feat[:(]/i.test(trimmed)) features.push(trimmed);
    else if (/^fix[:(]/i.test(trimmed)) fixes.push(trimmed);
    else if (/^perf[:(]/i.test(trimmed)) perf.push(trimmed);
  }
  return { version, features, fixes, perf, contributors: [...contributors] };
}
