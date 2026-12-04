// Entrypoint: copy the built front page to the output directory.
// The output directory itself is never deleted or recreated.
import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.OUTPUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

if (!existsSync(outDir)) {
  mkdirSync(outDir, { recursive: true });
}
copyFileSync(src, dst);
console.log(`wrote ${dst}`);
