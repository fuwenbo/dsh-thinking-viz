import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/fuwenbo/.dsh/profiles/desktop/node_modules/playwright/index.mjs';

const outDir = fileURLToPath(new URL('./out/', import.meta.url));
const base = new URL('./harness.html', import.meta.url).href;

const shots = [
  { name: 'aurora-thinking', query: 'scene=thinking&skin=aurora&theme=light&wait=1600&panel=920&width=1000' },
  { name: 'aurora-920', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=920&width=1000' },
  { name: 'aurora-800', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=800&width=900' },
  { name: 'aurora-680', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=680&width=800' },
  { name: 'aurora-520', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600&panel=520&width=660' },
  { name: 'aurora-waiting', query: 'scene=waiting&skin=aurora&theme=light&wait=1800&panel=920&width=1000' },
  { name: 'aurora-dark', query: 'scene=thinking&skin=aurora&theme=dark&wait=1600' },
  { name: 'aurora-tools', query: 'scene=tools&skin=aurora&theme=light&wait=2600' },
  { name: 'matrix', query: 'scene=thinking&skin=matrix&theme=dark&wait=1600' },
  { name: 'matrix-920', query: 'scene=thinking&skin=matrix&theme=dark&wait=1600&panel=920&width=1000' },
  { name: 'matrix-680', query: 'scene=thinking&skin=matrix&theme=dark&wait=1600&panel=680&width=800' },
  { name: 'matrix-tools', query: 'scene=tools&skin=matrix&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'matrix-light', query: 'scene=thinking&skin=matrix&theme=light&wait=1600&panel=920&width=1000' },
  { name: 'matrix-520', query: 'scene=thinking&skin=matrix&theme=dark&wait=1600&panel=520&width=660' },
  { name: 'dino', query: 'scene=thinking&skin=dino&theme=light&wait=4200' },
  { name: 'gauge', query: 'scene=answer&skin=gauge&theme=dark' },
  { name: 'gauge-920', query: 'scene=answer&skin=gauge&theme=dark&wait=1200&panel=920&width=1000' },
  { name: 'gauge-680', query: 'scene=answer&skin=gauge&theme=dark&wait=1200&panel=680&width=800' },
  { name: 'gauge-tools', query: 'scene=tools&skin=gauge&theme=dark&wait=1400&panel=920&width=1000' },
  { name: 'gauge-waiting', query: 'scene=waiting&skin=gauge&theme=dark&wait=1400&panel=920&width=1000' },
  { name: 'gauge-light', query: 'scene=answer&skin=gauge&theme=light&wait=1200&panel=920&width=1000' },
  { name: 'gauge-520', query: 'scene=answer&skin=gauge&theme=light&wait=1200&panel=520&width=660' },
  { name: 'rail-many-920', query: 'scene=manytools&skin=aurora&theme=dark&wait=900&panel=920&width=1000' },
  { name: 'rail-many-680', query: 'scene=manytools&skin=aurora&theme=dark&wait=900&panel=680&width=800' },
  { name: 'factory', query: 'scene=tools&skin=factory&theme=light&wait=2600' },
  { name: 'factory-dark', query: 'scene=tools&skin=factory&theme=dark&wait=2600' },
  { name: 'deepsea', query: 'scene=thinking&skin=deepsea&theme=dark&wait=2000' },
  { name: 'deepsea-tools', query: 'scene=tools&skin=deepsea&theme=dark&wait=2600' },
  { name: 'pixel-lab', query: 'scene=thinking&skin=pixel-lab&theme=dark&wait=1600&panel=920&width=1000' },
  { name: 'pixel-lab-light', query: 'scene=thinking&skin=pixel-lab&theme=light&wait=1600&panel=920&width=1000' },
  { name: 'pixel-lab-tools', query: 'scene=tools&skin=pixel-lab&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-grove', query: 'scene=thinking&skin=pixel-grove&theme=dark&wait=1600&panel=920&width=1000' },
  { name: 'pixel-grove-tools', query: 'scene=tools&skin=pixel-grove&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-lab-680', query: 'scene=thinking&skin=pixel-lab&theme=dark&wait=1600&panel=680&width=800' },
  { name: 'settings', query: 'scene=thinking&skin=aurora&theme=light&settings=1' },
  { name: 'collapsed', query: 'scene=thinking&skin=aurora&theme=light&collapsed=1' },
  { name: 'aurora-narrow', query: 'scene=thinking&skin=aurora&theme=light&width=520' },
  { name: 'gauge-narrow', query: 'scene=answer&skin=gauge&theme=light&width=520' },
  { name: 'factory-narrow', query: 'scene=tools&skin=factory&theme=light&width=520&wait=2600' },
  { name: 'deepsea-narrow', query: 'scene=tools&skin=deepsea&theme=dark&width=520&wait=2600' },
  { name: 'detail-settings', query: 'scene=detail&theme=light' },
  { name: 'detail-settings-dark', query: 'scene=detail&theme=dark' },
  { name: 'pixel-elden-920', query: 'scene=answer&skin=pixel-elden&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-elden-680', query: 'scene=answer&skin=pixel-elden&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-elden-520', query: 'scene=answer&skin=pixel-elden&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-elden-tools', query: 'scene=tools&skin=pixel-elden&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-resident-920', query: 'scene=answer&skin=pixel-resident&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-resident-680', query: 'scene=answer&skin=pixel-resident&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-resident-520', query: 'scene=answer&skin=pixel-resident&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-resident-tools', query: 'scene=tools&skin=pixel-resident&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-neon-920', query: 'scene=answer&skin=pixel-neon&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-neon-680', query: 'scene=answer&skin=pixel-neon&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-neon-520', query: 'scene=answer&skin=pixel-neon&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-neon-tools', query: 'scene=tools&skin=pixel-neon&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-myth-920', query: 'scene=answer&skin=pixel-myth&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-myth-680', query: 'scene=answer&skin=pixel-myth&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-myth-520', query: 'scene=answer&skin=pixel-myth&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-myth-tools', query: 'scene=tools&skin=pixel-myth&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-wizard-920', query: 'scene=answer&skin=pixel-wizard&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-wizard-680', query: 'scene=answer&skin=pixel-wizard&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-wizard-520', query: 'scene=answer&skin=pixel-wizard&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-wizard-tools', query: 'scene=tools&skin=pixel-wizard&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'pixel-avengers-920', query: 'scene=answer&skin=pixel-avengers&theme=dark&wait=1500&panel=920&width=1000' },
  { name: 'pixel-avengers-680', query: 'scene=answer&skin=pixel-avengers&theme=dark&wait=1500&panel=680&width=800' },
  { name: 'pixel-avengers-520', query: 'scene=answer&skin=pixel-avengers&theme=dark&wait=1500&panel=520&width=660' },
  { name: 'pixel-avengers-tools', query: 'scene=tools&skin=pixel-avengers&theme=dark&wait=2400&panel=920&width=1000' },
  { name: 'settings-fourteen', query: 'scene=thinking&skin=aurora&theme=light&settings=1' }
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
