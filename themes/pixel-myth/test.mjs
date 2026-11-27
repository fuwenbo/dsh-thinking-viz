import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const read = (rel) => fs.readFileSync(path.join(DIR, rel), 'utf8');
const readBuf = (rel) => fs.readFileSync(path.join(DIR, rel));
const pngSize = (buf) => {
  assert.equal(buf.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', 'PNG signature');
  return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
};

test('manifest declares the three base assets with an upper-snake prefix', () => {
  const manifest = JSON.parse(read('manifest.json'));
  assert.equal(manifest.prefix, 'PIXEL_MYTH_ART');
  assert.deepEqual(Object.keys(manifest.assets).sort(), ['bg', 'char', 'prop']);
  for (const rel of Object.values(manifest.assets)) {
    assert.ok(fs.existsSync(path.join(DIR, rel)), rel + ' exists');
    assert.ok(fs.statSync(path.join(DIR, rel)).size < 400 * 1024, rel + ' < 400KB');
  }
});

test('generated art decodes to PNGs with the contract dimensions', () => {
  const manifest = JSON.parse(read('manifest.json'));
  const art = read('art.js');
  const found = {};
  const pattern = /"([a-z]+)":\s*"data:image\/png;base64,([^"]+)"/g;
  let match;
  while ((match = pattern.exec(art)) !== null) found[match[1]] = match[2];
  assert.deepEqual(Object.keys(found).sort(), ['bg', 'char', 'prop']);
  const expected = { bg: [448, 32], char: [96, 128], prop: [16, 16] };
  for (const key of Object.keys(found)) {
    const buf = Buffer.from(found[key], 'base64');
    assert.ok(buf.equals(readBuf(manifest.assets[key])), key + ' matches its PNG');
    const size = pngSize(buf);
    assert.deepEqual([size.width, size.height], expected[key], key + ' dimensions');
  }
});

test('fragment defines the theme, six ordered scene layers and all four clips', () => {
  const src = read('fragment.js');
  assert.match(src, /id:\s*'pixel-myth'/);
  assert.match(src, /definePixelTheme\(/);
  assert.match(src, /PIXEL_THEMES\.push\(PIXEL_MYTH_THEME\)/);
  for (const clip of ['idle', 'action', 'success', 'error']) {
    assert.match(src, new RegExp('\\b' + clip + '\\b'), clip + ' clip referenced');
  }
  assert.match(src, /pixelBackgroundLayer\('bg'/);
  for (const order of [10, 20, 30, 40, 50]) {
    assert.match(src, new RegExp('order:\\s*' + order + '\\b'), 'layer order ' + order);
  }
  assert.match(src, /theme\.scene\.characterX/);
  assert.match(src, /theme\.layout\s*=\s*\{\s*scene:\s*'wide',\s*textSide:\s*'left'\s*\}/);
});

test('fragment and mount stay dependency-free and own no animation loop', () => {
  for (const file of ['fragment.js', 'mount.js']) {
    const src = read(file);
    assert.ok(!src.includes('client.js'), file + ' does not reference client.js');
    assert.ok(!src.includes('requestAnimationFrame'), file + ' has no rAF loop');
    assert.ok(!src.includes('setInterval'), file + ' has no interval loop');
    assert.ok(!src.includes('data:image'), file + ' has no hand-written base64');
  }
});

test('mount registers exactly one style, key and skin for the slug', () => {
  const src = read('mount.js');
  assert.equal((src.match(/STYLES\['pixel-myth'\]/g) || []).length, 1);
  assert.equal((src.match(/STYLE_KEYS\.push\('pixel-myth'\)/g) || []).length, 1);
  assert.equal((src.match(/SKINS\['pixel-myth'\]/g) || []).length, 1);
  assert.match(src, /themeId:\s*'pixel-myth'/);
  assert.match(src, /PixelSkin/);
});

test('locale provides zh and en labels for the style card', () => {
  const locale = JSON.parse(read('locale.json'));
  for (const lang of ['en', 'zh']) {
    assert.ok(locale[lang], lang + ' locale');
    assert.equal(typeof locale[lang]['style.pixel-myth'], 'string');
    assert.equal(typeof locale[lang]['style.pixel-myth.hint'], 'string');
    assert.ok(locale[lang]['style.pixel-myth'].length > 0);
  }
});

test('README documents design, mapping, integration and gaps', () => {
  const src = read('README.md');
  assert.ok(src.length > 500, 'README has substance');
  for (const word of ['Event mapping', 'Integration', 'Known gaps', 'make_assets.py']) {
    assert.ok(src.includes(word), 'README mentions ' + word);
  }
});
