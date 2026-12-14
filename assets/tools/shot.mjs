// Screenshots a PUBLIC web page for the swarm dashboard, as a signed-out visitor.
// Usage: node <war-room>/tools/shot.mjs <https-url> <out.png> [--mobile] [--full]
// The output must be inside <war-room>/visuals/. Uses a fresh browser with no saved sign-ins.
import { createRequire } from "node:module";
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

const [url, out, ...flags] = process.argv.slice(2);
if (!url?.startsWith("https://") || !out) {
  console.error("usage: shot.mjs <https-url> <out.png> [--mobile] [--full]");
  process.exit(2);
}
const target = path.resolve(out);
if (!target.startsWith(path.join(swarm, "visuals") + path.sep)) {
  console.error("refused: output must be inside <war-room>/visuals/");
  process.exit(2);
}
const mobile = flags.includes("--mobile");
let browser;
try {
  browser = await chromium.launch({ channel: "chrome" });
} catch {
  browser = await chromium.launch();
}
const context = await browser.newContext(
  mobile
    ? { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }
    : { viewport: { width: 1280, height: 800 } },
);
// Block analytics so review screenshots never count as site visits.
await context.route(/google-analytics\.com|googletagmanager\.com|connect\.facebook\.net|facebook\.com\/tr/, (route) => route.abort());
const page = await context.newPage();
await page.goto(url, { waitUntil: "networkidle", timeout: 45000 }).catch(() => page.waitForTimeout(3000));
await page.waitForTimeout(1500);
await page.screenshot({ path: target, fullPage: flags.includes("--full") });
await browser.close();
console.log(`saved ${target}`);
