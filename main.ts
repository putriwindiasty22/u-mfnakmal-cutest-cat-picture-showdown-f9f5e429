// Cutest Cat Picture Showdown — entrypoint.
//
// Copies the pre-rendered picture (entry.png, produced by gen.py) into
// OUTPUT_DIR/entry.png, as required by the bounty gate. Validates that the
// file is a whole PNG before finishing.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const OUTPUT_DIR = process.env.OUTPUT_DIR ?? "/output";
const SOURCE = new URL("./entry.png", import.meta.url).pathname;

if (!existsSync(SOURCE)) {
  throw new Error(`entry.png not found next to main.ts (looked at ${SOURCE}); run gen.py first`);
}

const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const MAX_BYTES = 1_048_576; // 1 MiB, the bounty gate
const MAX_DIM = 1024;

function checkPng(bytes: Buffer, label: string): { width: number; height: number } {
  if (bytes.length < 8 || !bytes.subarray(0, 8).equals(PNG_SIGNATURE)) {
    throw new Error(`${label} is not a valid PNG (bad signature)`);
  }
  if (bytes.length < 33 || bytes.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error(`${label} is not a valid PNG (missing IHDR chunk)`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > MAX_DIM || height > MAX_DIM) {
    throw new Error(`${label} is ${width}x${height}, over the ${MAX_DIM}x${MAX_DIM} gate`);
  }
  if (bytes.length > MAX_BYTES) {
    throw new Error(`${label} is ${bytes.length} bytes, over the 1 MiB gate`);
  }
  return { width, height };
}

const bytes = readFileSync(SOURCE);
const { width, height } = checkPng(bytes, "entry.png");

mkdirSync(OUTPUT_DIR, { recursive: true });
const dest = join(OUTPUT_DIR, "entry.png");
copyFileSync(SOURCE, dest);

// Verify the copy, not just the source: same bytes, still a valid PNG.
const copied = readFileSync(dest);
if (!copied.equals(bytes)) {
  throw new Error(`copy mismatch: ${dest} differs from ${SOURCE}`);
}
checkPng(copied, dest);

const size = statSync(dest).size;
console.log(`wrote ${dest} (${width}x${height}, ${size} bytes)`);
