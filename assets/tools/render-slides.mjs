// Renders deck slides to PNG for design QA, via the local preview server (http://localhost:${process.env.WARROOM_PORT || 8765}).
// Usage: node <war-room>/tools/render-slides.mjs [slideId ...]   (no ids = every slide in deck.json order)
// Output: <war-room>/visuals/designer/slide-<id>.png at 1920x1080.
import { createRequire } from "node:module";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const swarm = path.resolve(here, "..");
// Playwright is resolved from WARROOM_PLAYWRIGHT_DIR (a folder whose node_modules has playwright),
// then this war room's own folder, then the current directory. Install with: npm i -D playwright && npx playwright install chromium
function loadPlaywright() {
  const bases = [process.env.WARROOM_PLAYWRIGHT_DIR, swarm, process.cwd()].filter(Boolean);
  for (const base of bases) {
    try { return createRequire(path.join(base, "noop.js"))("playwright"); } catch { /* try the next base */ }
  }
  console.error("playwright not found: set WARROOM_PLAYWRIGHT_DIR or run `npm i -D playwright` in the war-room folder");
  process.exit(2);
}
const { chromium } = loadPlaywright();

const deck = JSON.parse(fs.readFileSync(path.join(swarm, "deck/project/deck.json"), "utf8"));
const ids = process.argv.slice(2).length ? process.argv.slice(2) : deck.order || [];
const outDir = path.join(swarm, "visuals/designer");
fs.mkdirSync(outDir, { recursive: true });

let browser;
try { browser = await chromium.launch({ channel: "chrome" }); } catch { browser = await chromium.launch(); }
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
for (const id of ids) {
  if (!/^[A-Za-z0-9_-]{1,64}$/.test(id)) { console.error(`skip bad id ${id}`); continue; }
  await page.goto(`http://localhost:${process.env.WARROOM_PORT || 8765}/deck/preview.html?slide=${id}`, { waitUntil: "networkidle" });
  await page.waitForSelector("body[data-ready='1']", { timeout: 20000 }).catch(() => {});
  await page.waitForTimeout(800);
  const out = path.join(outDir, `slide-${id}.png`);
  await page.screenshot({ path: out, clip: { x: 0, y: 0, width: 1920, height: 1080 } });
  console.log(`saved ${out}`);
}
await browser.close();
