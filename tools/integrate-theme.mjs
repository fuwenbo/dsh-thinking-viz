#!/usr/bin/env node
/* Integrate one completed pixel theme into client.js, inline DICTS and locale files.
 *
 * Usage:
 *   node tools/integrate-theme.mjs pixel-elden
 *
 * The theme worktree owns themes/<slug>/:
 *   art.js       base64 asset constants (generated)
 *   fragment.js  definePixelTheme(...) + PIXEL_THEMES.push(...)
 *   mount.js     STYLES / STYLE_KEYS / SKINS registration
 *   locale.json  { "en": { "style.pixel-elden": ... }, "zh": { ... } }
 *
 * This tool refuses to run twice for the same theme.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const slug = process.argv[2];

if (!slug || !/^pixel-[a-z0-9-]+$/.test(slug)) {
  console.error('usage: node tools/integrate-theme.mjs pixel-<slug>');
  process.exit(2);
}

const themeDir = path.join(ROOT, 'themes', slug);
const read = (name) => {
  const file = path.join(themeDir, name);
  if (!fs.existsSync(file)) throw new Error(`missing ${file}`);
  return fs.readFileSync(file, 'utf8');
};

const REGISTRY_ANCHOR = 'const PIXEL_REGISTRY = createPixelRegistry();';
const DOCK_ANCHOR = '/* ==== dock ==== */';
const DICTS_ANCHOR = '\n    const CSS = `';
const clientPath = path.join(ROOT, 'client.js');
const original = fs.readFileSync(clientPath, 'utf8');

const art = read('art.js').trimEnd();
const fragment = read('fragment.js').trimEnd();
const mount = read('mount.js').trimEnd();
const locale = JSON.parse(read('locale.json'));

if (original.includes(`id: '${slug}'`)) {
  throw new Error(`${slug} already appears in client.js; refusing double integration`);
}
if (original.split(REGISTRY_ANCHOR).length !== 2) throw new Error('registry anchor must appear exactly once');
if (original.split(DOCK_ANCHOR).length !== 2) throw new Error('dock anchor must appear exactly once');
if (original.split(DICTS_ANCHOR).length !== 2) throw new Error('DICTS anchor must appear exactly once');
if (!/PIXEL_THEMES\.push\(/.test(fragment)) throw new Error('fragment.js does not push into PIXEL_THEMES');
if (!/SKINS\[/.test(mount)) throw new Error('mount.js does not register SKINS');

const withTheme = original
  .replace(REGISTRY_ANCHOR, `/* ==== ${slug} ==== */\n${art}\n\n${fragment}\n\n${REGISTRY_ANCHOR}`)
  .replace(DOCK_ANCHOR, `/* ==== ${slug} mount ==== */\n${mount}\n\n${DOCK_ANCHOR}`);

const en = { ...(locale.en || {}) };
const zh = { ...(locale.zh || {}) };
for (const key of Object.keys(en)) if (typeof en[key] !== 'string') delete en[key];
for (const key of Object.keys(zh)) if (typeof zh[key] !== 'string') delete zh[key];
if (!Object.keys(en).length || !Object.keys(zh).length) throw new Error('locale.json needs en + zh strings');

const dictBlock =
  `\n` +
  `    Object.assign(DICTS.en, ${JSON.stringify(en)});\n` +
  `    Object.assign(DICTS.zh, ${JSON.stringify(zh)});\n\n` +
  '    const CSS = `';
const withDict = withTheme.replace(DICTS_ANCHOR, dictBlock);

// Locale files stay in sync for host metadata / future use.
for (const lang of ['en', 'zh']) {
  const file = path.join(ROOT, 'locale', `${lang}.json`);
  const dict = JSON.parse(fs.readFileSync(file, 'utf8'));
  for (const [key, value] of Object.entries(locale[lang] || {})) {
    if (typeof value === 'string') dict[key] = value;
  }
  fs.writeFileSync(file, `${JSON.stringify(dict, null, 2)}\n`);
}

fs.writeFileSync(clientPath, withDict);
console.log(`integrated ${slug}`);
console.log(`  client.js ${original.length} -> ${withDict.length} bytes (+${withDict.length - original.length})`);
for (const key of Object.keys(en)) console.log(`  en.${key} = ${JSON.stringify(en[key])}`);
console.log('next: node --check client.js && node --test test/smoke.mjs');
