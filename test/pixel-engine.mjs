/* PIXEL-01 demo checks in real Chromium against the preview harness.
 * The harness uses mock session data; these checks lock the engine wiring,
 * not the real DSH acceptance run.
 */
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/fuwenbo/.dsh/profiles/desktop/node_modules/playwright/index.mjs';

const HARNESS = 'file://' + fileURLToPath(new URL('../preview/harness.html', import.meta.url));
const CHROME = '/Users/fuwenbo/Library/Caches/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const canvasOf = page => page.locator('.tv-pixel canvas').first();
const canvasBits = page => page.evaluate(() => document.querySelector('.tv-pixel canvas').toDataURL());
const digest = buffer => crypto.createHash('sha1').update(buffer).digest('hex');

const browser = await chromium.launch({ headless: true, executablePath: CHROME, args: ['--no-sandbox'] });
let passed = 0;
const failures = [];

async function open(panel, theme, skin = 'pixel-lab', reducedMotion = false) {
  const page = await browser.newPage({ viewport: { width: Math.max(640, panel + 80), height: 520 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.emulateMedia({ reducedMotion: reducedMotion ? 'reduce' : 'no-preference' });
  await page.goto(HARNESS + `?scene=thinking&skin=${skin}&theme=${theme}&panel=${panel}&width=${Math.max(640, panel + 80)}`, { waitUntil: 'load', timeout: 20000 });
  await page.waitForTimeout(1200);
  return { page, errors };
}

async function check(name, fn) {
  try {
    await fn();
    passed += 1;
    console.log('ok', name);
  } catch (error) {
    failures.push(name + ': ' + error.message);
    console.error('not ok', name, '-', error.message);
  }
}

for (const skin of ['pixel-lab', 'pixel-grove']) {
  const { page, errors } = await open(920, 'dark', skin);
  await check(`${skin} renders without pageerror`, () => assert.deepEqual(errors, []));
  await check(`${skin} canvas is alive`, async () => {
    const stats = await page.evaluate(() => {
      const canvas = document.querySelector('.tv-pixel canvas');
      const ctx = canvas.getContext('2d');
      const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
      const colors = new Set();
      for (let i = 0; i < data.length; i += 16) colors.add(data[i] + ',' + data[i + 1] + ',' + data[i + 2]);
      return { width: canvas.width, height: canvas.height, colors: colors.size };
    });
    assert.ok(stats.width >= 400 && stats.height >= 32, 'canvas sized');
    assert.ok(stats.colors > 8, 'scene has multiple colours, got ' + stats.colors);
  });

  const before = digest(Buffer.from(await canvasBits(page)));
  await page.waitForTimeout(700);
  const after = digest(Buffer.from(await canvasBits(page)));
  await check(`${skin} idle animation advances`, () => assert.notEqual(before, after));
  await page.close();
}

const narrow = await open(680, 'dark');
await check('680px frame stays 118 and text is present', async () => {
  const r = await narrow.page.evaluate(() => {
    const root = document.querySelector('.tv-root');
    const text = document.querySelector('.tv-pixel-line');
    return {
      root: Math.round(root.getBoundingClientRect().height),
      body: Math.round(document.querySelector('.tv-body').getBoundingClientRect().height),
      overflow: root.scrollWidth - root.clientWidth,
      text: text ? text.textContent.length : 0,
      tag: document.querySelector('.tv-pixel-tag') ? document.querySelector('.tv-pixel-tag').textContent : ''
    };
  });
  assert.equal(r.root, 118);
  assert.equal(r.body, 64);
  assert.ok(r.overflow <= 0, 'no horizontal overflow');
  assert.ok(r.text > 10, 'real-ish text shown');
  assert.equal(r.tag, '像素实况');
});
await narrow.page.close();

for (const panel of [760, 920]) {
  const framed = await open(panel, 'dark');
  await check(`${panel}px text clears the actor`, async () => {
    const r = await framed.page.evaluate(() => {
      const root = document.querySelector('.tv-pixel');
      const text = document.querySelector('.tv-pixel-text');
      const box = root.getBoundingClientRect();
      const width = Math.round(box.width);
      const fit = Math.min(width / 448, 64 / 32);
      const scale = fit >= 1 ? Math.floor(fit * 2) / 2 : fit;
      const offset = Math.floor((width - 448 * scale) / 2);
      const actorX = box.left + offset + 298 * scale;
      const right = text.getBoundingClientRect().right;
      return { width, scale, gap: actorX - right };
    });
    assert.equal(r.scale, panel === 760 ? 1.5 : 2);
    assert.ok(r.gap >= 4, `actor overlap ${(-r.gap).toFixed(1)}px`);
  });
  await framed.page.close();
}

const light = await open(920, 'light');
await check('pixel-lab keeps its dark card and a legible scene', async () => {
  const colors = await light.page.evaluate(() => {
    const canvas = document.querySelector('.tv-pixel canvas');
    const data = canvas.getContext('2d').getImageData(0, 0, canvas.width, canvas.height).data;
    const set = new Set();
    for (let i = 0; i < data.length; i += 16) set.add(data[i] + ',' + data[i + 1] + ',' + data[i + 2]);
    return set.size;
  });
  const tone = await light.page.evaluate(() => document.querySelector('.tv-root').getAttribute('data-theme'));
  assert.equal(tone, 'dark');
  assert.ok(colors > 8, 'dark card keeps the pixel scene');
});
await light.page.close();

const reduced = await open(920, 'dark', 'pixel-lab', true);
const reducedA = digest(Buffer.from(await canvasBits(reduced.page)));
await reduced.page.waitForTimeout(700);
const reducedB = digest(Buffer.from(await canvasBits(reduced.page)));
await check('reduced-motion keeps a static frame', () => assert.equal(reducedA, reducedB));
await reduced.page.close();

const settings = await open(920, 'dark');
await settings.page.evaluate(() => {
  const button = [...document.querySelectorAll('.tv-iconbtn')].find(b => b.getAttribute('aria-expanded') === 'false');
  if (button) button.click();
});
await settings.page.waitForTimeout(400);
await check('settings offers fourteen appearances', async () => {
  const count = await settings.page.evaluate(() => document.querySelectorAll('.tv-pop-grid .tv-choice').length);
  assert.equal(count, 14);
});
await settings.page.close();

await browser.close();
console.log(`\n${passed} passed, ${failures.length} failed`);
if (failures.length > 0) {
  console.error(failures.join('\n'));
  process.exit(1);
}
