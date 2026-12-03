// Entry program for the news-image-20261203 make.fun bounty (program/v1).
//
// The entry is the front page in entry.png, sitting next to this file in the
// repository. The grader runs this program twice in a sandbox with no
// network; each run must write the same bytes to the output directory as
// entry.png. So the whole job is: copy the picture, then double-check it
// against the gate's published limits and say so on stderr if it breaks one.
//
// Run it locally the way the kit suggests:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const LIMITS = { bytes: 1_048_576, width: 1024, height: 1024 };

const picturePath = new URL('./entry.png', import.meta.url);
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

copyFileSync(picturePath, join(outDir, 'entry.png'));

// The gate refuses an over-limit picture; this program copies it regardless,
// but prints one stderr line per broken limit so a local run warns first.
const problems = checkPicture(readFileSync(picturePath), LIMITS);
for (const problem of problems) console.error(`entry.png: ${problem}`);

function checkPicture(data: Buffer, limits: typeof LIMITS): string[] {
  const problems: string[] = [];
  if (data.length > limits.bytes) {
    problems.push(`file is ${data.length} bytes, over the ${limits.bytes}-byte cap`);
  }
  const size = readPictureSize(data);
  if (size === null) {
    problems.push('not a PNG or JPEG (the first bytes say so)');
  } else if (size.width > limits.width || size.height > limits.height) {
    problems.push(`picture is ${size.width}x${size.height}, over the ${limits.width}x${limits.height} cap`);
  } else if (size.width < 1 || size.height < 1) {
    problems.push(`picture is ${size.width}x${size.height}, under the 1x1 minimum`);
  }
  return problems;
}

// Width and height from the picture's own header bytes: a PNG carries them
// in its IHDR chunk right after the 8-byte signature; a JPEG carries them in
// the first start-of-frame segment, reached by walking its marker segments.
function readPictureSize(data: Buffer): { width: number; height: number } | null {
  const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  const isPng = data.length >= 24 && PNG_SIGNATURE.every((byte, i) => data[i] === byte);
  if (isPng) {
    const chunkName = data.toString('latin1', 12, 16);
    if (chunkName !== 'IHDR') return null;
    return { width: data.readUInt32BE(16), height: data.readUInt32BE(20) };
  }

  const isJpeg = data.length >= 3 && data[0] === 0xff && data[1] === 0xd8 && data[2] === 0xff;
  if (!isJpeg) return null;

  let at = 2;
  while (at + 9 <= data.length && data[at] === 0xff) {
    const marker = data[at + 1]!;
    if (marker === 0xff) {
      at += 1; // padding byte before a real marker
    } else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      at += 2; // standalone markers carry no length field
    } else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      // Start of frame: length(2), precision(1), height(2), width(2).
      return { width: data.readUInt16BE(at + 7), height: data.readUInt16BE(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) {
      return null; // end of image / start of scan before any frame header
    } else {
      at += 2 + data.readUInt16BE(at + 2);
    }
  }
  return null;
}
