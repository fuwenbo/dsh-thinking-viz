import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const theme = (name) => join(here, name);
const read = (name) => readFileSync(theme(name), 'utf8');

function pngSize(buffer) {
  assert.equal(buffer.subarray(0, 8).toString('hex'), '89504e470d0a1a0a', 'png signature');
  assert.equal(buffer.subarray(12, 16).toString('ascii'), 'IHDR', 'IHDR chunk');
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

test('manifest declares the avengers art prefix and three assets', () => {
  const manifest = JSON.parse(read('manifest.json'));
  assert.equal(manifest.prefix, 'PIXEL_AVENGERS_ART');
  assert.deepEqual(Object.keys(manifest.assets).sort(), ['bg', 'char', 'prop']);
  for (const file of Object.values(manifest.assets)) {
    assert.ok(existsSync(theme(file)), file + ' exists');
  }
});

test('art.js embeds three pngs at the contract dimensions', () => {
  const art = read('art.js');
  assert.match(art, /const PIXEL_AVENGERS_ART = \{/);
  const expected = { bg: [448, 32], char: [96, 128], prop: [16, 16] };
  for (const [key, [width, height]] of Object.entries(expected)) {
    const re = new RegExp('"' + key + '": "data:image/png;base64,([A-Za-z0-9+/=]+)"');
    const hit = art.match(re);
    assert.ok(hit, key + ' data uri');
    const buffer = Buffer.from(hit[1], 'base64');
    const size = pngSize(buffer);
    assert.equal(size.width, width, key + ' width');
    assert.equal(size.height, height, key + ' height');
    assert.ok(buffer.length < 400 * 1024, key + ' under 400KB');
  }
});

test('fragment registers one theme with the shared clips and six layers', () => {
  const fragment = read('fragment.js');
  assert.match(fragment, /id: 'pixel-avengers'/);
  assert.match(fragment, /name: 'Avengers Command'/);
  assert.match(fragment, /theme\.scene\.characterX = 298/);
  assert.match(fragment, /PIXEL_THEMES\.push\(PIXEL_AVENGERS_THEME\)/);
  for (const clip of ['idle', 'action', 'success', 'error']) {
    assert.ok(fragment.includes("'" + clip + "'"), 'clip ' + clip + ' referenced');
  }
  for (const layer of ['background', 'environment', 'character', 'props', 'effects', 'foreground']) {
    assert.ok(fragment.includes("layer: '" + layer + "'"), 'layer ' + layer);
  }
  assert.doesNotMatch(fragment, /requestAnimationFrame|setInterval|setTimeout/);
  assert.doesNotMatch(fragment, /data:image|client\.js/);
});

test('mount registers exactly one STYLES / STYLE_KEYS / SKINS entry', () => {
  const mount = read('mount.js');
  assert.equal((mount.match(/STYLES\['pixel-avengers'\]/g) || []).length, 1);
  assert.equal((mount.match(/STYLE_KEYS\.push\('pixel-avengers'\)/g) || []).length, 1);
  assert.equal((mount.match(/SKINS\['pixel-avengers'\]/g) || []).length, 1);
  assert.match(mount, /themeId: 'pixel-avengers'/);
});

test('locale covers english and chinese labels', () => {
  const locale = JSON.parse(read('locale.json'));
  for (const lang of ['en', 'zh']) {
    assert.ok(locale[lang], lang + ' present');
    assert.ok(locale[lang]['style.pixel-avengers'], lang + ' label');
    assert.ok(locale[lang]['style.pixel-avengers.hint'], lang + ' hint');
  }
});

test('theme does not depend on client internals or a second animation loop', () => {
  for (const file of ['fragment.js', 'mount.js']) {
    const text = read(file);
    assert.doesNotMatch(text, /client\.js/, file + ' must not reference client.js');
    assert.doesNotMatch(text, /requestAnimationFrame|setInterval/, file + ' must not animate itself');
  }

});
