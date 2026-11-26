import { fileURLToPath } from 'node:url';
import { mkdirSync, rmSync } from 'node:fs';
import { chromium } from '/Users/fuwenbo/.dsh/profiles/desktop/node_modules/playwright/index.mjs';

const frames = '/tmp/race-frames';
rmSync(frames, { recursive: true, force: true });
mkdirSync(frames, { recursive: true });
const base = new URL('./harness.html', import.meta.url).href;
const browser = await chromium.launch({
  headless: true,
  executablePath: '/Users/fuwenbo/Library/Caches/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-mac-arm64/chrome-headless-shell',
  args: ['--no-sandbox']
});
const context = await browser.newContext({ viewport: { width: 900, height: 520 }, deviceScaleFactor: 2 });
const page = await context.newPage();
await page.goto(base + '?scene=race&skin=gauge&theme=dark', { waitUntil: 'load' });
await page.waitForTimeout(2500);
const el = await page.$('.tv-race');
for (let i = 0; i < 36; i += 1) {
  await el.screenshot({ path: `${frames}/f${String(i).padStart(2, '0')}.png` });
  await page.waitForTimeout(90);
}
await browser.close();
console.log('frames', frames);
