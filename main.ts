// News-image-daily entry for 3 December 2026 (Node 22, standard library
// only). The picture lives beside this file as entry.png — drawn by
// generate.py in this repository, a dense one-page newspaper summary of the
// world's news of Thursday 3 December 2026: Warren Buffett dies at 96,
// Russian strikes kill 25 in Kyiv, Rubio warns the Ukraine war could spread,
// the Epstein files bill passes the Senate, Kim Jong Un and Xi Jinping pledge
// closer ties, Nvidia's chief faces Congress, the Pope condemns attacks on
// West Bank churches, plus a schematic world map with numbered pins and a
// ticker of four more stories. This program writes that picture out.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const picture = readFileSync(new URL('./entry.png', import.meta.url));
writeFileSync(join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png'), picture);
