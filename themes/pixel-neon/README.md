# Vice City Nights — `pixel-neon`

An original neon-noir boulevard for the PIXEL live strip. A rear-view task car waits
at the curb of a wet bayfront road: palms, a motel blade sign, layered skyline, GPS
stage meter. The car is the task vehicle — it pulls away when a real tool starts,
rolls while the tool runs, brakes when it lands and throws hazards on failure.

All artwork is generated procedurally by `make_assets.py` (Pillow only). Nothing here
copies a game map, vehicle livery, character, logo or screenshot; the theme only borrows
the *mood* of a neon coastal night.

![answer at 920](shots/lab-answer-920.png)
![tools at 920](shots/lab-tools-920.png)
![tools at 680](shots/lab-tools-680.png)
![tools at 520](shots/lab-tools-520.png)

## Palette

| Role | Hex | Notes |
| --- | --- | --- |
| ink / card bg | `#07060f` | theme `colors.bg`, matches the art's night ink |
| accent (cyan) | `#4fe6ff` | GPS, rim light, radar pip |
| warm (pink) | `#ff4fa3` | neon roofline, taillight bloom, route |
| dim | `#2a2140` | unlit structures |
| amber | `#ffd166` | hazards, signs, lit windows |
| green | `#6fffb0` | successful arrival |
| red | `#ff2f5f` | hard stop / route anomaly |
| car body | `#16324f`…`#2f6f96` | teal-blue, lit roof edge |
| glass | `#07101a` | near-black with a cyan reflection |

## Scene

Logical canvas 448×32 (engine `scene.logical`), integer-scaled by the engine. Text sits
on the left scrim, so the actor sits at **x=310** (`theme.scene.characterX`) and the
text inset is computed by `pixelTextInset` — measured text right edges: 624 px at 920,
420 px at 680, 340 px at 520, always a few px left of the car.

| Band | y | Content |
| --- | --- | --- |
| sky | 0–7 | indigo→magenta gradient, stars, thin crescent, haze rows 8–11 |
| skyline | 2–11 | two parallax rows, lit windows, vertical neon signs |
| bay | 12–14 | dark water with wobbling reflection dashes |
| promenade | 15–16 | seawall + pink neon rail line |
| road | 17–31 | wet asphalt, dashed center line, puddles, curb |

Fixed anchors: palms 44/232/330/420, streetlights 100/190/286/340, motel 360–447
(roofline y7, windows 364/376/388/400/412/424/436, blade sign 438–447), car 310–357,
driver 358–381, neon signpost 385–400, GPS 403–444.

## Layers

`theme.scene.layers` (order drawn bottom-up; `layer` is the engine slot):

| id | order | engine layer | draws |
| --- | --- | --- | --- |
| `bg` | 0 | background | `pixelBackgroundLayer('bg')` — sky/skyline/bay/road |
| `neon-city` | 10 | environment | `env` sprite, water shimmer, motel roof pulse, window blink, blade-sign flicker, skyline spill streaks |
| `neon-driver` | 20 | character | driver sprite via `api.sprite('char', frame.animation, frame.frame, 358, 0, 1)` + contact shadows |
| `neon-car` | 30 | props | signpost, GPS panel + route, car sprite (rear view) + extra shadow |
| `neon-light` | 40 | effects | underglow, tail bloom, speed streaks, success sparkles, error wash/hazards, puddle glints, curb line |
| foreground | 50 | foreground | `pixelForeground()` scanlines + edge bars |

Only the sprite row (car) and small time-based flourishes are theme code; the character
animation frames come from the engine animator (`frame.animation` / `frame.frame`). No
`requestAnimationFrame`, no timers, no second canvas or renderer.

## Car states

`pixelNeonCarRow` maps the engine clip to a sheet row, then keeps the car rolling while a
tool is genuinely running (the engine's `action` clip is a one-shot):

| engine clip / signal | row | look |
| --- | --- | --- |
| `idle` | 0 | parked, taillights breathe, engine off |
| `action`, or any running tool, or `phase === 'answer'` | 1 | lit lens, cyan exhaust puffs, speed streaks |
| `success` | 2 | brake flare + sparkle ring (arrival) |
| `error` | 3 | amber hazards blinking, smoke box, dim lens |

## Event mapping

Engine mapping (`PIXEL_EVENT_MAP`) plus what this theme adds on top:

| event | clip | car row | stage |
| --- | --- | --- | --- |
| `thinking_start` | idle | 0 | GPS radar sweep, cyan pip |
| `thinking_update` | idle | 0 | water shimmer / radar |
| `step_change` | action | 1 | car pulls away, route advances one node |
| `tool_start` | action | 1 | exhaust burst, GPS node blinks |
| `tool_update` | action | 1 (kept by `running`) | streaks continue, never implies % |
| `tool_complete` | success | 2 | brake flare, route segment turns green |
| `tool_error` | error | 3 | red wash, red route, amber hazards |
| `answer_start` | action | 1 | rolls while text streams |
| `answer_update` | action | 1 | same |
| `waiting` | idle | 0 | parked, radar sweep |
| `completed` | success | 2 | sparkle ring, green destination pulse |

The GPS is a stage meter, not telemetry: the line length equals completed tool calls
(+1 while one runs), capped at the six route nodes. It never shows a percentage, a
location, or progress the engine did not report.

## Assets

| file | px | bytes | content |
| --- | --- | --- | --- |
| `assets/bg.png` | 448×32 | 2835 | sky, stars, skyline, bay, road |
| `assets/env.png` | 448×32 | 1155 | palms, lights, motel, blade sign (transparent) |
| `assets/car.png` | 192×96 | 2368 | 4×4 sheet of 48×24 rear-view car cells |
| `assets/char.png` | 96×128 | 2189 | 4×4 sheet of 24×32 driver cells (engine clip rows) |
| `assets/gps.png` | 42×13 | 374 | HUD panel + baked streets (route drawn at runtime) |
| `assets/prop.png` | 16×16 | 292 | neon palm signpost |

Every file is far below the 400 KB budget; the whole pack is ~9 KB raw.

## Build and verify

Run from the repo root (`neon/`):

```bash
cd themes/pixel-neon && python3 make_assets.py     # redraw + previews
cd ../.. && node tools/embed-art.mjs pixel-neon     # base64 → art.js
node tools/theme-lab.mjs pixel-neon --states answer,tools --panels 920,680,520
node --test themes/pixel-neon/test.mjs
node --test test/smoke.mjs
node --check client.js
```

`make_assets.py` is deterministic and re-runnable; it rewrites `assets/*.png` and the
3× previews in `shots/art-*.png`.

## Integration

1. Copy `themes/pixel-neon/` into the target checkout (assets, art.js, fragment.js,
   mount.js, locale.json, tests).
2. `node tools/embed-art.mjs pixel-neon` regenerates `art.js` from `manifest.json`.
3. Paste `fragment.js` before `const PIXEL_REGISTRY = createPixelRegistry();`.
4. Paste `mount.js` before the `/* ==== dock ==== */` anchor — it registers exactly one
   `STYLES['pixel-neon']`, one `SKINS['pixel-neon']` and one `STYLE_KEYS` entry.
5. Merge `locale.json` keys (`style.pixel-neon`, `style.pixel-neon.hint`) into the zh
   and en `DICTS`.
6. `client.js` needs no edits; nothing outside `themes/pixel-neon/` changes.

## Limits

- Integer scaling letterboxes the 448-wide stage at narrow widths (118 px scene at 520 →
  stage is 448 px wide, centered); the text and car stay separated because the inset is
  computed from `characterX`, but the outer edges show card background.
- The car sheet has four rows only; per-tool icons or labels would need new rows.
- The GPS route caps at six nodes — beyond that the meter stays full (still honest:
  it is a stage metaphor, not a completion bar).
