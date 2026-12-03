// A working news-image-daily entry (Node 22, standard library only): its image is the entry.png beside this file, and
// the program copies it to /output/entry.png. The image was drawn by generate.py in this repository:
// a dense one-page newspaper summary of the world's news of Thursday 3 December 2026 (Warren Buffett dies at 96,
// Russian strikes kill 25 in Kyiv, Rubio warns the Ukraine war could spread, the Epstein files bill passes the
// Senate, Kim Jong Un and Xi Jinping pledge closer ties, Nvidia's chief faces Congress, the Pope condemns attacks
// on West Bank churches, plus a schematic world map with numbered pins and a ticker of four more stories).
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync } from 'node:fs';
import { join } from 'node:path';

copyFileSync(new URL('./entry.png', import.meta.url), join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'));
