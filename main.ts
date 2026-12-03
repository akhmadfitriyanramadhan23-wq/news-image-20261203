// THE WORLD TODAY — Thursday 3 December 2026 (make.fun news-image-20261203).
// main.ts copies the newspaper image beside it to /output/entry.png.
// Node 22 stdlib only; deterministic; no network. The image itself was drawn
// by make-image.py in this repository (35 verified stories, one day).
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const DEST = join(OUT_DIR, "entry.png");

// Gate limits for this bounty: PNG or JPEG, at most 1 MiB, at most 1024x1024.
const MAX_BYTES = 1048576;
const MAX_SIDE = 1024;

const bytes = readFileSync(SRC);
if (bytes.length > MAX_BYTES) {
  throw new Error(`entry.png is ${bytes.length} bytes (max ${MAX_BYTES})`);
}
const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
if (!pngSig.every((v, i) => bytes[i] === v)) {
  throw new Error("entry.png is not a PNG");
}
const width = bytes.readUInt32BE(16);
const height = bytes.readUInt32BE(20);
if (width > MAX_SIDE || height > MAX_SIDE) {
  throw new Error(`entry.png is ${width}x${height} (max ${MAX_SIDE}x${MAX_SIDE})`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);
const written = statSync(DEST).size;
if (written !== bytes.length) {
  throw new Error(`copied ${written} bytes, expected ${bytes.length}`);
}
// The two runs must write the same bytes: prove the copy is exact.
const digest = (b: Buffer) => createHash("sha256").update(b).digest("hex");
if (digest(readFileSync(DEST)) !== digest(bytes)) {
  throw new Error("copy differs from entry.png");
}
console.log(`wrote ${DEST} (${bytes.length} bytes, ${width}x${height})`);
