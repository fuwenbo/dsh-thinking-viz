/* Contract tests for the pixel-elden theme. Run with:
 *   node --test themes/pixel-elden/test.mjs
 * No dependencies, no browser: checks the files the integration step copies.
 */
import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = path.dirname(fileURLToPath(import.meta.url));
const read = (name) => fs.readFileSync(path.join(dir, name), 'utf8');
const manifest = JSON.parse(read('manifest.json'));

function pngSize(buf) {
  assert.equal(buf.toString('hex', 0, 8), '89504e470d0a1a0a', 'PNG signature');
  assert.equal(buf.toString('ascii', 12, 16), 'IHDR', 'IHDR chunk');
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

test('manifest declares the theme and its assets', () => {
  assert.equal(manifest.slug, 'pixel-elden');
  assert.equal(manifest.prefix, 'PIXEL_ELDEN_ART');
  assert.deepEqual(Object.keys(manifest.assets).sort(), ['bg', 'char', 'fire', 'prop', 'stele']);
});

test('asset files exist and are PNG', () => {
  for (const [key, rel] of Object.entries(manifest.assets)) {
    const file = path.join(dir, rel);
    assert.ok(fs.existsSync(file), `${key} missing`);
    pngSize(fs.readFileSync(file));
  }
});

test('art.js embeds every asset with the right geometry', () => {
  const art = read('art.js');
  for (const [key, rel] of Object.entries(manifest.assets)) {
    const match = art.match(new RegExp('"' + key + '":\\s*"(data:image/png;base64,[^"]+)"'));
    assert.ok(match, `${key} not embedded in art.js`);
    const buf = Buffer.from(match[1].split(',')[1], 'base64');
    assert.ok(buf.length < 400 * 1024, `${key} over 400KB`);
    const dims = pngSize(buf);
    const raw = pngSize(fs.readFileSync(path.join(dir, rel)));
    assert.deepEqual(dims, raw, `${key} dims differ from source png`);
  }
  const bg = pngSize(Buffer.from(art.match(/"bg":\s*"(data:image\/png;base64,[^"]+)"/)[1].split(',')[1], 'base64'));
  assert.deepEqual(bg, { width: 448, height: 32 });
  const char = pngSize(Buffer.from(art.match(/"char":\s*"(data:image\/png;base64,[^"]+)"/)[1].split(',')[1], 'base64'));
  assert.deepEqual(char, { width: 96, height: 128 });
});

test('fragment builds the theme and pushes it into the registry list', () => {
  const src = read('fragment.js');
  assert.match(src, /definePixelTheme\(\{/);
  assert.match(src, /id: 'pixel-elden'/);
  assert.match(src, /PIXEL_THEMES\.push\(PIXEL_ELDEN_THEME\)/);
  assert.match(src, /pixelActorLayer\(\)/);
  assert.match(src, /PIXEL_ELDEN_ART\.bg/);
  for (const clip of ['idle', 'action', 'success', 'error']) {
    assert.ok(src.includes("'" + clip + "'"), `fragment does not react to clip ${clip}`);
  }
  assert.ok(!src.includes('base64'), 'no hand-written base64 in fragment');
  assert.ok(!/requestAnimationFrame|setInterval/.test(src), 'no second animation loop');
  assert.ok(!src.includes('PIXEL_REGISTRY ='), 'does not re-create the registry');
});

test('mount adds exactly one dock entry', () => {
  const src = read('mount.js');
  assert.equal(src.split("STYLES['pixel-elden']").length - 1, 1);
  assert.equal(src.split("STYLE_KEYS.push('pixel-elden')").length - 1, 1);
  assert.equal(src.split("SKINS['pixel-elden']").length - 1, 1);
  assert.match(src, /themeId: 'pixel-elden'/);
  assert.ok(!/requestAnimationFrame|setInterval/.test(src));
});

test('locale ships both languages', () => {
  const loc = JSON.parse(read('locale.json'));
  for (const lang of ['zh', 'en']) {
    assert.ok(loc[lang], `${lang} block missing`);
    assert.ok(loc[lang]['style.pixel-elden'].length > 0);
    assert.ok(loc[lang]['style.pixel-elden.hint'].length > 0);
  }
});
