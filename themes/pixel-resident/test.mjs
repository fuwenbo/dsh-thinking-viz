import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const themeDir = path.dirname(fileURLToPath(import.meta.url));
const read = name => fs.readFileSync(path.join(themeDir, name), 'utf8');
const manifest = JSON.parse(read('manifest.json'));
const art = read('art.js');
const fragment = read('fragment.js');
const mount = read('mount.js');
const locale = JSON.parse(read('locale.json'));

const EXPECTED = {
  bg: [448, 32],
  char: [96, 128],
  prop: [16, 16],
  station: [96, 28]
};
const PNG_MAGIC = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function pngSize(buffer) {
  assert.equal(buffer.length > 24, true, 'PNG has a complete IHDR');
  assert.equal(buffer.subarray(0, 8).equals(PNG_MAGIC), true, 'PNG magic bytes');
  return [buffer.readUInt32BE(16), buffer.readUInt32BE(20)];
}

function artAsset(key) {
  const match = art.match(new RegExp('"' + key + '": "data:image/png;base64,([A-Za-z0-9+/=]+)"'));
  assert.ok(match, 'art.js embeds ' + key);
  return Buffer.from(match[1], 'base64');
}

test('manifest declares the theme prefix and the four PNG assets', () => {
  assert.match(manifest.prefix, /^[A-Z][A-Z0-9_]*$/);
  assert.equal(manifest.prefix, 'PIXEL_RESIDENT_ART');
  for (const key of Object.keys(EXPECTED)) {
    assert.equal(typeof manifest.assets[key], 'string', 'manifest.assets.' + key);
    assert.match(manifest.assets[key], /^assets\/[a-z]+\.png$/);
  }
});

test('art.js contains the prefix constant and decodes to the expected PNG sizes', () => {
  assert.match(art, new RegExp('const ' + manifest.prefix + ' = \\{'));
  for (const [key, size] of Object.entries(EXPECTED)) {
    const buffer = artAsset(key);
    assert.deepEqual(pngSize(buffer), size, key + ' dimensions');
  }
  assert.equal(fs.existsSync(path.join(themeDir, manifest.assets.bg)), true);
  assert.equal(fs.existsSync(path.join(themeDir, manifest.assets.char)), true);
  assert.equal(fs.existsSync(path.join(themeDir, manifest.assets.prop)), true);
  assert.equal(fs.existsSync(path.join(themeDir, manifest.assets.station)), true);
});

test('fragment defines the theme, keeps the engine clips and pushes it once', () => {
  assert.match(fragment, /definePixelTheme\(/);
  assert.match(fragment, /id: 'pixel-resident'/);
  assert.match(fragment, /name: 'Survival Protocol'/);
  assert.match(fragment, /PIXEL_THEMES\.push\(PIXEL_RESIDENT_THEME\)/);
  assert.equal((fragment.match(/PIXEL_THEMES\.push/g) || []).length, 1);
  assert.match(fragment, /theme\.scene\.characterX = 298/);
  for (const clip of ['idle', 'action', 'success', 'error']) {
    assert.ok(fragment.includes("'" + clip + "'"), 'fragment references the ' + clip + ' clip');
  }
  for (const key of ['bg', 'char', 'prop', 'station']) {
    assert.ok(fragment.includes('PIXEL_RESIDENT_ART.' + key), 'fragment uses the ' + key + ' art');
  }
  assert.equal(fragment.includes('base64'), false, 'fragment never inlines art');
  assert.equal(/const PIXEL_CLIPS\s*=/.test(fragment), false, 'clips stay in the engine');
  assert.equal(/eventMap\s*:/.test(fragment), false, 'event map stays in the engine');
});

test('mount registers exactly one style and one skin', () => {
  const count = (source, pattern) => (source.match(pattern) || []).length;
  assert.equal(count(mount, /STYLES\['pixel-resident'\]/g), 1);
  assert.equal(count(mount, /STYLE_KEYS\.push\('pixel-resident'\)/g), 1);
  assert.equal(count(mount, /SKINS\['pixel-resident'\]/g), 1);
  assert.match(mount, /themeId: 'pixel-resident'/);
  assert.match(mount, /labelKey: 'style\.pixel-resident'/);
  assert.match(mount, /hintKey: 'style\.pixel-resident\.hint'/);
});

test('locale has both languages for the settings card', () => {
  for (const lang of ['en', 'zh']) {
    assert.equal(typeof locale[lang], 'object', lang + ' dictionary');
    assert.ok(locale[lang]['style.pixel-resident'], lang + ' label');
    assert.ok(locale[lang]['style.pixel-resident.hint'], lang + ' hint');
  }
  assert.notEqual(locale.en['style.pixel-resident'], locale.zh['style.pixel-resident']);
});

test('theme files add no animation loop and no shared-bundle coupling', () => {
  const combined = fragment + '\n' + mount;
  assert.equal(/requestAnimationFrame|setInterval|setTimeout|useCanvasLoop/.test(combined), false);
  assert.equal(combined.includes('client.js'), false);
  assert.equal(/\balert\s*\(|\bconfirm\s*\(|\bprompt\s*\(/.test(combined), false);
});

test('layer draw paths cover clips, waiting and reduced motion', () => {
  const calls = [];
  const api = {
    rect(color, x, y, w, h) { calls.push({ color, x, y, w, h }); },
    sprite() {},
    image() {},
    view() {
      return { logicalWidth: 448, logicalHeight: 32, cssWidth: 896, cssHeight: 64, scale: 2, offsetX: 0, offsetY: 0 };
    }
  };
  let theme = null;
  const sandbox = {
    PIXEL_CLIPS: {},
    PIXEL_EVENT_MAP: {},
    PIXEL_RESIDENT_ART: { bg: 'x', char: 'x', prop: 'x', station: 'x' },
    PIXEL_THEMES: { push(value) { theme = value; } },
    definePixelTheme(config) {
      return Object.assign({}, config, {
        scene: { logicalWidth: 448, logicalHeight: 32, characterX: 0, layers: [] },
        layout: {}
      });
    },
    pixelBackgroundLayer() { return { id: 'bg', layer: 'background', order: 0, draw() {} }; },
    pixelActorLayer() { return { id: 'char', layer: 'character', order: 20, draw() {} }; }
  };
  vm.runInNewContext(fragment, sandbox);

  assert.ok(theme, 'fragment pushes a theme');
  const custom = theme.scene.layers.filter(layer => String(layer.id).startsWith('resident-'));
  assert.equal(custom.length, 4, 'four custom layers registered');
  const frame = (clip, extra) => ({
    clip,
    clipTime: 120,
    frame: 1,
    animation: clip,
    now: 1200,
    reduced: false,
    signals: Object.assign({
      phase: 'tools',
      step: 3,
      turn: 2,
      animCps: 18,
      activities: [{ status: 'running' }],
      lastDoneAt: 0,
      lastFailAt: 0
    }, extra)
  });

  for (const clip of ['idle', 'action', 'success', 'error']) {
    for (const layer of custom) layer.draw(api, frame(clip));
  }

  calls.length = 0;
  for (const layer of custom) layer.draw(api, frame('error'));
  assert.ok(calls.some(call => call.x === 436 && call.y === 4 && call.w === 4 && call.h === 2), 'beacon core lights on error');
  assert.ok(calls.some(call => String(call.color).startsWith('#ff4b47') || String(call.color).includes('255, 75, 71')), 'error draws alarm red');
  assert.ok(calls.some(call => call.x === 325 && call.y === 10 && String(call.color).includes('255, 75, 71')), 'screen border turns red');

  calls.length = 0;
  for (const layer of custom) layer.draw(api, frame('success'));
  assert.ok(calls.some(call => call.x === 347 && call.y === 17 && call.color === '#c9ffdd'), 'terminal shows the success check');

  calls.length = 0;
  for (const layer of custom) layer.draw(api, frame('idle', { phase: 'waiting' }));
  assert.ok(calls.some(call => call.x === 300 && call.w === 148), 'waiting dims the terminal side');

  calls.length = 0;
  for (const layer of custom) layer.draw(api, Object.assign(frame('error'), { reduced: true, now: 0, clipTime: 0 }));
  assert.ok(calls.some(call => call.x === 436 && call.y === 4), 'reduced motion still shows the alarm');
});
