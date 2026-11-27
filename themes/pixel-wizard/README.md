# Wizarding Academy — `pixel-wizard`

An original pixel-art theme for the thinking dock: a candle-lit study in an old
academy. A small apprentice stands in front of a tall gothic window, a wand in
hand, a grimoire open on the reading desk and a sleepy portrait on the wall.
The scene answers the real agent stream — it never shows fake characters or
progress.

No official characters, crests, logos or screenshots are used; every pixel is
drawn procedurally by `make_assets.py` with Pillow.

## Scene composition

The logical scene is 448×32, scaled up by the engine. The left 168 px sits under
the shared text scrim, so all key art lives on the right.

| Layer | order | Contents |
| --- | --- | --- |
| `background` | 0 | 448×32 library: bookshelf, stone wall, tapestry, portrait, twin-lancet window with moon and distant spires |
| `environment` | 10 | moon pool + light shafts under the window, candle halos, drifting dust motes |
| `character` | 20 | actor sprite at x=298 through `pixelActorLayer()` (shared animator) |
| `props` | 30 | potion shelf on the far right, contact shadow |
| `effects` | 40 | wand-tip glow, casting trail into the grimoire, success rune ring, error smoke, thinking page motes, tools rune orbit, answer quill glint |
| `foreground` | 50 | reading desk (open book, candle, quill, inkpot), scanlines and a soft vignette |

Palette: deep blue-violet night (`#0b0818`, `#1b1531`, `#2b2450`) with candle gold
(`#d9a84e`, `#f6d27a`) and one magic cyan accent (`#8fe8e0`). Tapestry and
portrait frames are deliberately muted so the character and window stay the
focus.

## Assets

| key | size | notes |
| --- | --- | --- |
| `bg` | 448×32 | library wall, window, tapestry, portrait; stars/moon on the glass |
| `char` | 96×128 | 4×4 grid of 24×32 cells: rows `idle / action / success / error`, 4 frames each |
| `prop` | 16×16 | book stack + green potion + candle |
| `desk` | 78×8 | desk top, open grimoire, red bookmark, candle, papers, quill + inkpot |

`char` frames: idle = soft breathing and wand sway; action = arms raised,
wand whipping; success = both arms up, wand overhead; error = arms down, wand
dropped, shoulders slumped. The wand tip coordinates per frame live in
`fragment.js` (`WAND_TIPS`) and drive the effect layer.

## Event mapping

`definePixelTheme` keeps the shared `PIXEL_CLIPS` and `PIXEL_EVENT_MAP`; the
theme only changes scenery and effects.

| Event | Clip | Scene / fx |
| --- | --- | --- |
| `thinking_start` | idle | wand breathes, gold motes rise from the open grimoire |
| `thinking_update` | idle | same, motes keep drifting |
| `step_change` | action | page-flip beat: wand lifts, casting trail starts |
| `tool_start` | action | wand whips, a 4-spark trail arcs into the grimoire |
| `tool_update` | action | trail replays; the rune sigil keeps orbiting while `phase === 'tools'` |
| `tool_complete` | success | gold rune ring expands around the apprentice, wand overhead |
| `tool_error` | error | red wand spark, grey smoke drifts up, scene dims slightly |
| `answer_start` | action (forced by skin) | writing pose; quill glints on the desk |
| `answer_update` | action | quill glint keeps pulsing |
| `waiting` | idle | calmer idle: fewer motes, softer candle flicker |
| `completed` | success | closing rune ring; book and portrait rest |

No progress bars and no invented text: the card text always comes from the real
run. `reduced` motion freezes all effects (no timers of its own — effects read
`frame.now`, which the engine pins to 0).

## Engine API used

- `definePixelTheme({ id, name, kind, colors, assets })`
- `pixelBackgroundLayer(key, bg)`, `pixelActorLayer()`
- custom layers with `{ id, layer, order, draw(api, frame) }`
- `api.rect(color, x, y, w, h)`, `api.sprite(key, animation, frame, x, y, scale)`, `api.view()`
- `frame.clip`, `frame.frame`, `frame.clipTime`, `frame.now`, `frame.reduced`,
  `frame.signals.phase` / `signals.activities`

The actor itself is drawn by `pixelActorLayer()` — the theme does not create a
renderer, animator or event mapper.

## Reproduce

```bash
cd themes/pixel-wizard
python3 make_assets.py                 # writes assets/*.png and /tmp/wizard-art-board.png
cd ../..
node tools/embed-art.mjs pixel-wizard # regenerates art.js from the PNGs
node tools/theme-lab.mjs pixel-wizard --states thinking,answer,tools,manytools,waiting --panels 920,680,520
```

The lab injects `art.js` + `fragment.js` before the registry and `mount.js`
before the dock, rebuilds the preview, writes `shots/`, then restores
`client.js`.

## Tests

```bash
node --test themes/pixel-wizard/test.mjs   # contract tests, no dependencies
node --test test/smoke.mjs                 # repo smoke, run after the lab
node --check client.js                     # proves the lab restored the file
```

Contract tests check: manifest and PNG dimensions, `art.js` data URLs match the
committed PNG bytes, fragment id + `PIXEL_THEMES.push` + the four clips, one
`STYLES`/`SKINS` registration, zh + en locale entries, and that neither
fragment nor mount references `client.js` or starts a second animation loop.

## Shots

`shots/` contains lab renders at 920, 680 and 520 px for the `thinking`,
`answer`, `tools`, `manytools` and `waiting` scenes. Check the 920 and 680
renders for text/actor clearance; 520 is included as the narrow fallback.

## Integration

The integration owner should:

1. Copy `themes/pixel-wizard/` into the target tree.
2. Insert `art.js` and then `fragment.js` immediately before
   `const PIXEL_REGISTRY = createPixelRegistry();`.
3. Insert `mount.js` immediately before `/* ==== dock ==== */`.
4. Merge the `en` / `zh` entries from `locale.json` into the app locale files.
5. Run the three test commands above; `client.js` must stay untouched.

## Known gaps

- The desk book's text lines are sub-pixel at 2× device scale; they read as page
  texture rather than legible runes on purpose.
- The `tools` lab scene completes a call at ~1.2 s, so the screenshot lands on
  the success clip; `manytools` is the shot that shows the resting rune orbit.
- No sound, no reduced-motion alternative sprite; reduced motion freezes the
  existing frame instead.
