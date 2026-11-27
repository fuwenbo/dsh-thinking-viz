/* VISUAL-04 integration checks.
 *
 * These run the real React components in headless Chromium against the preview
 * harness (mock session data). They lock the shared card frame, rail
 * truncation, theme redraw and reduced-motion behaviour. They are not a
 * substitute for the real DSH acceptance run.
 */
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { chromium } from '/Users/fuwenbo/.dsh/profiles/desktop/node_modules/playwright/index.mjs';

const HARNESS = 'file://' + fileURLToPath(new URL('../preview/harness.html', import.meta.url));
const CHROME = '/Users/fuwenbo/Library/Caches/ms-playwright/chromium_headless_shell-1208/chrome-headless-shell-mac-arm64/chrome-headless-shell';
const SKINS = ['aurora', 'matrix', 'gauge', 'pixel-lab', 'pixel-grove', 'pixel-elden', 'pixel-resident', 'pixel-neon', 'pixel-myth', 'pixel-wizard', 'pixel-avengers'];
const CANVAS = { aurora: '.tv-aurora-bg', matrix: '.tv-matrix canvas', gauge: '.tv-race-stage canvas', 'pixel-lab': '.tv-pixel canvas', 'pixel-grove': '.tv-pixel canvas', 'pixel-elden': '.tv-pixel canvas', 'pixel-resident': '.tv-pixel canvas', 'pixel-neon': '.tv-pixel canvas', 'pixel-myth': '.tv-pixel canvas', 'pixel-wizard': '.tv-pixel canvas', 'pixel-avengers': '.tv-pixel canvas' };

const browser = await chromium.launch({ headless: true, executablePath: CHROME, args: ['--no-sandbox'] });
let passed = 0;
const errors = [];

async function open(query, opts = {}) {
  const page = await browser.newPage({ viewport: { width: opts.width || 1000, height: 520 }, deviceScaleFactor: 1 });
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));
  await page.goto(HARNESS + '?' + query, { waitUntil: 'load', timeout: 20000 });
  await page.waitForTimeout(opts.wait || 900);
  return { page, pageErrors };
}

function check(name, fn) {
  try {
    fn();
    passed += 1;
    console.log('ok', name);
  } catch (error) {
    errors.push(name + ': ' + error.message);
    console.error('not ok', name, '-', error.message);
  }
}

function digest(buffer) {
  return crypto.createHash('sha1').update(buffer).digest('hex');
}

/* 1-5: shared frame at 920, 800, 680 and 520. */
for (const skin of SKINS) {
  for (const panel of [920, 800, 680, 520]) {
    const { page, pageErrors } = await open(`scene=thinking&skin=${skin}&theme=dark&panel=${panel}&width=${Math.max(600, panel + 80)}`);
    const r = await page.evaluate(() => {
      const box = s => {
        const el = document.querySelector(s);
        return el ? +el.getBoundingClientRect().height.toFixed(1) : null;
      };
      const root = document.querySelector('.tv-root');
      const visible = s => {
        const el = document.querySelector(s);
        return el ? getComputedStyle(el).display !== 'none' : false;
      };
      return {
        root: box('.tv-root'), head: box('.tv-head'), body: box('.tv-body'), rail: box('.tv-rail'),
        scrollW: root.scrollWidth, clientW: root.clientWidth,
        cps: visible('.tv-cps'), live: visible('.tv-live'), chip: visible('.tv-chip'),
        phase: document.querySelector('.tv-phase b') ? document.querySelector('.tv-phase b').textContent : ''
      };
    });
    check(`${skin} ${panel}px frame`, () => {
      assert.equal(r.root, 118, 'root height');
      assert.equal(r.head, 32, 'head height');
      assert.equal(r.body, 64, 'body height');
      assert.equal(r.rail, 22, 'rail height');
      assert.ok(r.scrollW <= r.clientW, 'no horizontal overflow');
      assert.ok(r.phase.length > 0, 'phase text present');
      if (panel >= 800) {
        assert.equal(r.cps, true, 'cps visible on wide');
        assert.equal(r.chip, true, 'turn chip visible');
      }
      if (panel <= 680) {
        assert.equal(r.cps, false, 'cps hidden on narrow');
        assert.equal(r.live, false, 'live dot hidden on narrow');
        assert.equal(r.chip, true, 'turn chip kept on narrow');
      }
    });
    check(`${skin} ${panel}px no pageerror`, () => assert.deepEqual(pageErrors, []));
    await page.close();
  }
}

/* 6-7: rail shows 3 wide / 2 narrow; +N is counted from the real total. */
for (const [panel, expectedActs, expectedMore] of [[920, 3, '+3'], [680, 2, '+4']]) {
  const { page } = await open(`scene=manytools&skin=aurora&theme=dark&panel=${panel}&width=${Math.max(600, panel + 80)}`, { wait: 1100 });
  const r = await page.evaluate(() => {
    const vis = el => el && getComputedStyle(el).display !== 'none';
    const acts = [...document.querySelectorAll('.tv-act')].filter(vis);
    const wide = document.querySelector('.tv-more-wide');
    const narrow = document.querySelector('.tv-more-narrow');
    return {
      acts: acts.length,
      more: vis(wide) ? wide.textContent : (vis(narrow) ? narrow.textContent : null),
      states: acts.map(a => a.getAttribute('data-state'))
    };
  });
  check(`rail ${panel}px count`, () => {
    assert.equal(r.acts, expectedActs);
    assert.equal(r.more, expectedMore);
    assert.ok(r.states.every(s => s === 'running' || s === 'done' || s === 'failed'));
  });
  await page.close();
}

/* 8-11: card tone follows the scene background, never a user theme. */
for (const pair of [['aurora', 'dark'], ['dino', 'light'], ['factory', 'light'], ['pixel-elden', 'dark']]) {
  const skin = pair[0];
  const tone = pair[1];
  const { page } = await open(`scene=thinking&skin=${skin}&panel=920&width=1000`, { wait: 900 });
  const info = await page.evaluate(() => {
    const root = document.querySelector('.tv-root');
    return {
      tone: root.getAttribute('data-theme'),
      height: Math.round(root.getBoundingClientRect().height)
    };
  });
  check(`${skin} card tone is ${tone}`, () => assert.equal(info.tone, tone));
  check(`${skin} keeps the 118px frame`, () => assert.equal(info.height, 118));
  await page.close();
}

/* 12: collapsing shrinks the card to the header row. */
{
  const { page } = await open('scene=thinking&skin=aurora&panel=920&width=1000', { wait: 900 });
  const before = await page.evaluate(() => Math.round(document.querySelector('.tv-root').getBoundingClientRect().height));
  await page.evaluate(() => {
    const button = [...document.querySelectorAll('.tv-iconbtn')].find(b => b.getAttribute('aria-expanded') === 'true');
    if (button) button.click();
  });
  await page.waitForTimeout(300);
  const after = await page.evaluate(() => Math.round(document.querySelector('.tv-root').getBoundingClientRect().height));
  check('collapse shrinks the card to 32px', () => {
    assert.equal(before, 118);
    assert.equal(after, 32);
  });
  await page.close();
}

/* 11-12: reduced motion keeps the canvas still on a waiting session. */
for (const skin of ['aurora', 'matrix']) {
  const context = await browser.newContext({ viewport: { width: 1000, height: 520 }, reducedMotion: 'reduce' });
  const page = await context.newPage();
  const pageErrors = [];
  page.on('pageerror', e => pageErrors.push(e.message));
  await page.goto(HARNESS + `?scene=waiting&skin=${skin}&theme=dark&panel=920&width=1000`, { waitUntil: 'load' });
  await page.waitForTimeout(1400);
  const canvas = page.locator(CANVAS[skin]).first();
  const a = digest(await canvas.screenshot());
  await page.waitForTimeout(600);
  const b = digest(await canvas.screenshot());
  check(`${skin} reduced-motion static`, () => {
    assert.deepEqual(pageErrors, []);
    assert.equal(a, b);
  });
  await context.close();
}

/* 13-14: cycling skins keeps one canvas and the shared frame. */
{
  const { page, pageErrors } = await open('scene=thinking&skin=aurora&theme=dark&panel=920&width=1000&cycle=1', { wait: 400 });
  let maxCanvas = 0;
  for (let i = 0; i < 26; i += 1) {
    await page.waitForTimeout(150);
    maxCanvas = Math.max(maxCanvas, await page.evaluate(() => document.querySelectorAll('.tv-body canvas').length));
  }
  const r = await page.evaluate(() => {
    const root = document.querySelector('.tv-root');
    return {
      root: +root.getBoundingClientRect().height.toFixed(1),
      canvases: document.querySelectorAll('.tv-body canvas').length,
      skins: document.querySelector('.tv-root').getAttribute('data-skin')
    };
  });
  check('skin cycle leaves one canvas', () => {
    assert.ok(maxCanvas <= 1, 'canvases during cycle: ' + maxCanvas);
    assert.equal(r.canvases, 1);
    assert.equal(r.root, 118);
    assert.deepEqual(pageErrors, []);
  });
  await page.close();
}

await browser.close();

console.log(`\n${passed} integration checks passed`);
if (errors.length) {
  console.error('\nFAILED:\n' + errors.join('\n'));
  process.exit(1);
}
