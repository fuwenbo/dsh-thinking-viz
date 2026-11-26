import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/fuwenbo/.dsh/profiles/desktop/node_modules/playwright/index.mjs';

const outDir = fileURLToPath(new URL('./out/', import.meta.url));
const base = new URL('./harness.html', import.meta.url).href;

const shots = [
  { name: 'aurora-thinking', query: 'scene=thinking&skin=aurora&theme=light&wait=1600&panel=920&width=1000' },
  { name: 'aurora-920', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=920&width=1000' },
  { name: 'aurora-800', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=800&width=900' },
  { name: 'aurora-680', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=680&width=800' },
  { name: 'aurora-waiting', query: 'scene=waiting&skin=aurora&theme=light&wait=1800&panel=920&width=1000' },
  { name: 'aurora-dark', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600' },
  { name: 'aurora-tools', query: 'scene=tools&skin=aurora&theme=light&wait=2600' },
  { name: 'matrix', query: 'scene=thinking&skin=matrix&theme=dark&wait=1600' },
  { name: 'dino', query: 'scene=thinking&skin=dino&theme=light&wait=4200' },
  { name: 'gauge', query: 'scene=answer&skin=gauge&theme=dark' },
  { name: 'factory', query: 'scene=tools&skin=factory&theme=light&wait=2600' },
  { name: 'factory-dark', query: 'scene=tools&skin=factory&theme=dark&wait=2600' },
  { name: 'deepsea', query: 'scene=thinking&skin=deepsea&theme=dark&wait=2000' },
  { name: 'deepsea-tools', query: 'scene=tools&skin=deepsea&theme=dark&wait=2600' },
  { name: 'settings', query: 'scene=thinking&skin=aurora&theme=light&settings=1' },
  { name: 'collapsed', query: 'scene=thinking&skin=aurora&theme=light&collapsed=1' },
  { name: 'aurora-narrow', query: 'scene=thinking&skin=aurora&theme=light&width=520' },
  { name: 'gauge-narrow', query: 'scene=answer&skin=gauge&theme=light&width=520' },
  { name: 'factory-narrow', query: 'scene=tools&skin=factory&theme=light&width=520&wait=2600' },
  { name: 'deepsea-narrow', query: 'scene=tools&skin=deepsea&theme=dark&width=520&wait=2600' },
  { name: 'detail-settings', query: 'scene=detail&theme=light' },
  { name: 'detail-settings-dark', query: 'scene=detail&theme=dark' }
];

const only = process.argv[2];
const browser = await chromium.launch({
  headless: true,
  executablePath: '/Users/fuwenbo/Library/Caches/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-mac-arm64/chrome-headless-shell',
  args: ['--no-sandbox']
});
for (const shot of shots) {
  if (only && shot.name !== only) continue;
  const widthParam = Number(new URLSearchParams(shot.query).get('width') || 900);
  const context = await browser.newContext({ viewport: { width: widthParam, height: 520 }, deviceScaleFactor: 2 });
  const page = await context.newPage();
  page.on('pageerror', error => console.error('[pageerror]', shot.name, error.message));
  page.on('console', message => {
    if (message.type() === 'error' || message.type() === 'warning') console.error('[console]', shot.name, message.type(), message.text());
  });
  await page.goto(base + '?' + shot.query, { waitUntil: 'load' });
  const wait = Number(new URLSearchParams(shot.query).get('wait') || 4200);
  await page.waitForTimeout(wait);
  await page.screenshot({ path: outDir + shot.name + '.png', fullPage: true });
  console.log('shot', shot.name);
  await context.close();
}
await browser.close();
