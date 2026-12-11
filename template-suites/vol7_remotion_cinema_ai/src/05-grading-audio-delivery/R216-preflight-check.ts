import fs from "node:fs";
import path from "node:path";

export interface PreflightReport {
  ok: boolean;
  checkedAssets: number;
  missingAssets: string[];
  unsupportedExtensions: string[];
}

const SUPPORTED_EXTS = new Set([".png", ".jpg", ".jpeg", ".webp", ".svg", ".mp4", ".webm", ".wav", ".mp3", ".woff2"]);

function collectPaths(obj: unknown, acc: string[]): void {
  if (typeof obj === "string") {
    if (/\.(png|jpe?g|webp|svg|mp4|webm|mov|wav|mp3|woff2)$/i.test(obj) && !/^https?:\/\//i.test(obj)) {
      acc.push(obj);
    }
  } else if (Array.isArray(obj)) {
    obj.forEach((item) => collectPaths(item, acc));
  } else if (obj && typeof obj === "object") {
    Object.values(obj).forEach((v) => collectPaths(v, acc));
  }
}

/** R216｜本地资产离线化与路径校验守卫（preflight-check） */
export function runPreflightCheck(propsJsonPath: string, assetRootDir = process.cwd()): PreflightReport {
  const raw = JSON.parse(fs.readFileSync(propsJsonPath, "utf-8"));
  const assetPaths: string[] = [];
  collectPaths(raw, assetPaths);

  const missingAssets: string[] = [];
  const unsupportedExtensions: string[] = [];

  for (const rel of assetPaths) {
    const resolved = path.isAbsolute(rel) ? rel : path.join(assetRootDir, rel);
    if (!fs.existsSync(resolved)) missingAssets.push(rel);
    const ext = path.extname(rel).toLowerCase();
    if (!SUPPORTED_EXTS.has(ext)) unsupportedExtensions.push(rel);
  }

  return {
    ok: missingAssets.length === 0 && unsupportedExtensions.length === 0,
    checkedAssets: assetPaths.length,
    missingAssets,
    unsupportedExtensions,
  };
}
