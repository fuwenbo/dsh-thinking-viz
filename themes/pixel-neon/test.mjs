// pixel-neon — contract tests (dependency-free, run with: node --test themes/pixel-neon/test.mjs)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const DIR = path.dirname(fileURLToPath(import.meta.url));
const SLUG = 'pixel-neon';
const read = (f) => fs.readFileSync(path.join(DIR, f), 'utf8');
const manifest = JSON.parse(read('manifest.json'));

const EXPECTED = {
  bg: [448, 32],
  env: [448, 32],
  car: [192, 96],
  char: [96, 128],
  gps: [42, 13],
  prop: [16, 16],
};

const pngSize = (buf) => {
  assert.equal(buf.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', 'png signature');
  return [buf.readUInt32BE(16), buf.readUInt32BE(20)];
};

test('manifest declares the pixel-neon art pack', () => {
  assert.equal(manifest.prefix, 'PIXEL_NEON_ART');
  assert.deepEqual(Object.keys(manifest.assets).sort(), Object.keys(EXPECTED).sort());
  for (const [key, rel] of Object.entries(manifest.assets)) {
    assert.equal(rel, `assets/${key}.png`);
  }
});

test('every asset is a small png with the contracted pixel size', () => {
  for (const [key, [w, h]] of Object.entries(EXPECTED)) {
    const file = path.join(DIR, manifest.assets[key]);
    assert.ok(fs.existsSync(file), `${key} missing`);
    const buf = fs.readFileSync(file);
    assert.ok(buf.length < 400 * 1024, `${key} over 400KB`);
    assert.deepEqual(pngSize(buf), [w, h], `${key} size`);
  }
});

test('art.js embeds exactly the asset bytes', () => {
  const art = read('art.js');
  assert.match(art, /const PIXEL_NEON_ART = \{/);
  for (const [key, rel] of Object.entries(manifest.assets)) {
    const m = art.match(new RegExp(`["']?${key}["']?\\s*:\\s*["'](data:image/png;base64,[^"']+)["']`));
    assert.ok(m, `${key} not embedded`);
    const decoded = Buffer.from(m[1].split(',')[1], 'base64');
    assert.ok(decoded.equals(fs.readFileSync(path.join(DIR, rel))), `${key} bytes drifted`);
  }
});

test('fragment registers the theme through the engine only', () => {
  const frag = read('fragment.js');
  assert.match(frag, /definePixelTheme\(\{/);
  assert.match(frag, /id: 'pixel-neon'/);
  assert.match(frag, /name: 'Vice City Nights'/);
  assert.match(frag, /PIXEL_THEMES\.push\(PIXEL_NEON_THEME\)/);
  assert.match(frag, /PIXEL_NEON_THEME\.scene\.characterX = 310/);
  assert.match(frag, /PIXEL_NEON_THEME\.scene\.layers = PIXEL_NEON_LAYERS/);
  // composition is layered: background -> city -> driver -> car/gps -> light -> foreground
  assert.match(frag, /pixelBackgroundLayer\('bg',/);
  assert.match(frag, /pixelForeground\(\)/);
  assert.doesNotMatch(frag, /requestAnimationFrame|setInterval|setTimeout/);
  assert.doesNotMatch(frag, /createElement\('canvas'\)|getContext\(/);
  assert.doesNotMatch(frag, /base64/);
  assert.doesNotMatch(frag, /client\.js/);
});

test('fragment keys all frame data off the shared clips and event map', () => {
  const frag = read('fragment.js');
  assert.doesNotMatch(frag, /frameDuration\s*:/);
  assert.doesNotMatch(frag, /eventMap\s*:/);
  assert.doesNotMatch(frag, /PIXEL_CLIPS\s*=/);
  // character animation must come from the engine animator, not a theme loop
  assert.match(frag, /api\.sprite\('char', frame\.animation, frame\.frame/);
  assert.doesNotMatch(frag, /animator\.play|\.playAction\(/);
  assert.doesNotMatch(frag, /frameDuration\s*:/);
  assert.match(frag, /function pixelNeonCarRow\(/);
  assert.match(frag, /frame\.clip === 'action'/);
  assert.match(frag, /frame\.clip === 'success'/);
  assert.match(frag, /frame\.clip === 'error'/);
});

test('mount registers one style and one skin for the slug', () => {
  const mount = read('mount.js');
  assert.equal((mount.match(/STYLES\[slug\]\s*=/g) || []).length, 1);
  assert.equal((mount.match(/SKINS\[slug\]\s*=/g) || []).length, 1);
  assert.match(mount, /const slug = 'pixel-neon'/);
  assert.match(mount, /STYLE_KEYS\.push\(slug\)/);
  assert.match(mount, /themeId: slug/);
  assert.doesNotMatch(mount, /client\.js/);
  // only the slug is registered; no other style ids leak in
  const ids = [...mount.matchAll(/STYLES\['([^']+)'\]/g)].map((m) => m[1]);
  assert.deepEqual(ids, [], 'no hard-coded style ids outside the slug');
});

test('locale covers zh and en style labels', () => {
  const locale = JSON.parse(read('locale.json'));
  for (const lang of ['zh', 'en']) {
    assert.equal(typeof locale[lang]['style.pixel-neon'], 'string');
    assert.ok(locale[lang]['style.pixel-neon'].length > 0);
    assert.equal(typeof locale[lang]['style.pixel-neon.hint'], 'string');
    assert.ok(locale[lang]['style.pixel-neon.hint'].length > 0);
  }
  assert.equal(locale.zh['style.pixel-neon'], '罪恶都市夜');
  assert.equal(locale.en['style.pixel-neon'], 'Vice City Nights');
});

test('theme directory ships the contracted deliverables', () => {
  for (const f of ['manifest.json', 'art.js', 'fragment.js', 'mount.js', 'locale.json', 'make_assets.py', 'README.md', 'test.mjs']) {
    assert.ok(fs.existsSync(path.join(DIR, f)), `${f} missing`);
  }
  assert.ok(fs.statSync(path.join(DIR, 'shots')).isDirectory());
});
