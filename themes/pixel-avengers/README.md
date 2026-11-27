# Avengers Command (`pixel-avengers`)

An original 16-bit command-center theme for DSH Thinking Viz. The commander watches a
holographic tactical map, a console desk, a floating task terminal and a breathing
energy core. One hero, one room, no roster.

All artwork is drawn procedurally by `make_assets.py`. No Marvel character, costume,
logo, film frame or UI is copied; the commander is a generic armored silhouette.

## Scene

The stage is the contract's `448 × 32` logical room, rendered as six layers.

| Layer | Contents | Key coordinates |
| --- | --- | --- |
| `background` | Ceiling beams, wall bays, window, door, server racks, floor grid; the full room plate. | `0..448` |
| `environment` | Reactor glow, wall diagnostic sweep, desk under-light, projector ring, beacon, standby radar. | core `414..446`, screen `304..412` |
| `character` | The commander sprite at `x=298`, plus a contact shadow. | `298..322` |
| `props` | Floating tactical map on its projector base. | `386,16` (16×16) |
| `effects` | Scan line, step pips, mission-node lights, data link, completion ripple, briefing stream, error alert. | map nodes `316/344/372/382` |
| `foreground` | Scanlines, top/bottom vignette, corner ticks. | full width |

The tactical wall is `304..412 × 4..13`. The console desk runs `318..390 × 20..30`.
The reactor occupies the right edge so it stays readable next to the text scrim.

Palette:

| Token | Hex | Use |
| --- | --- | --- |
| `bg` | `#040a12` | room shadow |
| `panel` | `#0a1a28` | wall panels |
| `line` | `#1d465f` | structure edges |
| `cyan` | `#5ce1ff` | holograms, data, live nodes |
| `soft` | `#2a8fb0` | secondary glow |
| `ice` | `#b9f3ff` | hot highlights and text accents |
| `amber` | `#ffb347` | console chips |
| `red` | `#ff4b47` | alarm accents; the beacon is amber on watch |
| `redSoft` | `#7d1f24` | alarm shadow |

## Character

`assets/char.png` is a `96 × 128` sheet: four columns of `24 × 32` frames, four rows.
Rows are fixed by the shared `PIXEL_CLIPS` contract:

| Row | Clip | Frames | Use |
| --- | --- | --- | --- |
| 0 | `idle` | 4 × 220 ms loop | breathing watch stance, cape settle |
| 1 | `action` | 4 × 130 ms once | raise an arm toward the wall / console |
| 2 | `success` | 4 × 150 ms once | hand raised, chest seam bright |
| 3 | `error` | 4 × 150 ms once | forearm across the chest, rear arm raised |

The commander is intentionally a dark silhouette with a cyan visor, a vertical chest
seam, a cape edge and two boot highlights. The wall behind him supplies the rim light;
the theme does not add a second animation loop, and `theme.scene.characterX` stays at
`298` so the engine's text inset and the actor agree.

## Event mapping

The theme inherits `PIXEL_EVENT_MAP`; the table is the visible response, not a new
mapping table.

| Signal | Clip | Scene response |
| --- | --- | --- |
| `thinking_start` | `idle` | map scan line starts, screen brackets appear |
| `thinking_update` | `idle` | scan continues; no extra prop |
| `step_change` | `action` | desk pips advance, the next mission node lights |
| `tool_start` | `action` | commander raises the arm; data link leaves the hand |
| `tool_update` | `action` | link keeps stepping, node ring pulses |
| `tool_complete` | `success` | node ripple + a short confirmation sweep on the wall |
| `tool_error` | `error` | red X on the failing node, full alarm state |
| `answer_start` | `action` | briefing light streams along the desk |
| `answer_update` | `action` | stream continues while the answer grows |
| `waiting` | `idle` | wall dims, standby radar ring idles over the map |
| `completed` | `success` | wall sweep if the frame is still mounted before unmount |

Alarm state: full intensity for 4.2 s, fade out by 5.8 s. It adds top/bottom red bars,
a red screen frame, red node corners, a core veil and a red beacon. The beacon is
amber on watch, so red dominates only when the alarm is latched. It is a single
5.8 s alarm per failure, not a permanent red theme.

## Files

| File | Role |
| --- | --- |
| `manifest.json` | `PIXEL_AVENGERS_ART` prefix, `bg` / `char` / `prop` paths |
| `assets/bg.png` | `448 × 32` room plate |
| `assets/char.png` | `96 × 128` four-pose sheet |
| `assets/prop.png` | `16 × 16` floating tactical map |
| `art.js` | generated base64 bundle (do not hand-edit) |
| `fragment.js` | theme definition, six custom layers, all scene effects |
| `mount.js` | `STYLES` / `STYLE_KEYS` / `SKINS` registration |
| `locale.json` | English and Chinese style label + hint |
| `make_assets.py` | reproducible Pillow asset generator |
| `test.mjs` | dependency-free contract test |
| `shots/` | lab captures and asset previews |

## Build assets

```bash
python3 themes/pixel-avengers/make_assets.py
node tools/embed-art.mjs pixel-avengers
```

The generator writes the three PNGs plus the `shots/asset-*.png` previews. Re-running it
produces byte-identical PNGs; current sizes are `bg 4442 B`, `char 4083 B`,
`prop 373 B`, all far below the 400 KB per-asset limit.

## Integration

The theme does not modify `client.js`; the host applies the contract's three insertion
points:

1. Copy `themes/pixel-avengers/` into the host checkout.
2. Run `node tools/embed-art.mjs pixel-avengers` to regenerate `art.js`.
3. Insert `art.js` then `fragment.js` immediately before
   `const PIXEL_REGISTRY = createPixelRegistry();`.
4. Insert `mount.js` immediately before `/* ==== dock ==== */`.
5. Merge the two `locale.json` keys into the host's `en` and `zh` dictionaries.
6. Rebuild the preview/plugin and restart DSH (host plugin changes require a restart).

## Verification

```bash
node --test themes/pixel-avengers/test.mjs   # 6/6
node --test test/smoke.mjs                   # 93/93
node --check client.js                       # syntax ok
node tools/theme-lab.mjs pixel-avengers --states answer,tools --panels 920,680,520
```

Latest results: theme tests `6 pass / 0 fail`; smoke `93 pass / 0 fail`; `client.js`
restored after each lab run and `git status --short` shows only `?? themes/`.

Layout checks: at 920 the 448 × 32 plate fills the 64 px canvas at 2×; at 680 and 520
the width-fit scale (1.518 / 1.161) is below the height fit, so the plate is centered
with a small vertical letterbox. Text stays inside the inset with no text/actor overlap in
the three lab captures.

## Screenshots

| File | State |
| --- | --- |
| `shots/lab-answer-920.png` | answer stream, 920 panel |
| `shots/lab-answer-680.png` | answer stream, 680 panel |
| `shots/lab-answer-520.png` | answer stream, 520 panel |
| `shots/lab-tools-920.png` | tool activity, 920 panel |
| `shots/lab-tools-680.png` | tool activity, 680 panel |
| `shots/lab-tools-520.png` | tool activity, 520 panel |
| `shots/lab-error-920.png` | alarm state, 920 panel |
| `shots/asset-scene-2x.png` | room + actor + prop preview |
| `shots/asset-stage-6x.png` | actor crop on the stage |
| `shots/asset-bg-3x.png` | room plate |
| `shots/asset-char-6x.png` | four-row character sheet |
| `shots/asset-prop-10x.png` | tactical map prop |

`lab-error-920.png` was captured with a temporary local preview-harness scene that
marks one tool call as failed. The harness itself is not part of the commit; the
committed lab command above covers the two shipped scenes.

## Known limits

- The stage is the shared `448 × 32` logical size, so 680/520 letterbox slightly. This is
  the engine's viewport behavior, not a per-theme crop.
- The commander is a silhouette by design; at 520 the room and map carry more of the
  identity than the face.
- Four step pips and four mission nodes are the visual budget. A step count above four
  lights all of them rather than inventing a fifth node.
- The wall art is abstract cartography, not fake telemetry text. The theme never invents
  team members, tool names or progress percentages.
- One alarm per failed call; the state clears after 5.8 s even if the failure remains in
  the activity trail, so the room does not stay red for the rest of the turn.

## Commit

`feat(theme): add pixel-avengers Command theme`
