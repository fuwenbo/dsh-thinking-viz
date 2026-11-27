# pixel-myth — Journey to the West

An original eastern-myth pixel scene for the DSH thinking visualizer. A monkey pilgrim
with a long staff crosses a misty mountain path toward an old pagoda; the scene reacts to
real thinking and tool events, without inventing progress.

All art is drawn programmatically with Pillow (`make_assets.py`) — no official game art,
screenshots, logos or character assets are used, and no ink painting is shrunk into the
background. The palette is a 16-bit-style limited set with a 1px dark outline and contact
shadows.

## Scene

- Logical canvas 448×32, rendered 1:1 or 2:1 inside the 64px card body.
- Character at x=298, prop stele at 386, text always stays on the left.
- The left third is intentionally dark and low-contrast: it sits under the text scrim.

| # | Layer | Contents |
|---|-------|----------|
| 1 | background | night sky, moon, far range, mist bands, pagoda ridge, stone path |
| 2 | environment | drifting mist, birds, fireflies, lantern pulse |
| 3 | character | contact shadow + 24×32 monkey pilgrim |
| 4 | props | carved stele with a dull-gold rune |
| 5 | effects | gold spell ring, staff sparks, path beacons, scroll, red error burst |
| 6 | foreground | swaying grass, dark rock, vignette edges |

### Palette

| Role | Color |
|------|-------|
| night ink | `#070a0e` |
| sky / far range | `#1a3034` / `#23363b` |
| ink green | `#192a2c` |
| temple wall | `#43251f`, highlight `#5b3028` |
| roof | `#1d2628`, ridge `#5a665c` |
| stone | `#2c322c` |
| gold accent | `#c9a24a`, highlight `#f2dc9a` |
| warm lantern | `#c08a3c` |
| error red | `#c94a3c` |

### Character

`assets/char.png` is a 96×128 sheet: 4 columns × 4 rows of 24×32 cells, rows in clip
order `idle`, `action`, `success`, `error`.

- `idle`: breathing, a staff-tip glint, a blink and a tail sway.
- `action`: crouch wind-up, overhead rise, lunging strike, low follow-through — the staff
  moves across the body, not just up and down.
- `success`: staff raised two-handed, toes-off lift, planted-knee landing, calm stand.
- `error`: recoil with shock eyes, impacted arch, hunch over the planted staff, crouch.

The staff is drawn after the head and before the hands, so it stays continuous while the
grip remains on top. The 3×3 gold end caps and the circlet are the only permanent gold on
the character.

## Event mapping

The theme reuses the engine `PIXEL_CLIPS` and `PIXEL_EVENT_MAP`; the custom layers only
read the mapped `frame` state.

| Event | Visual |
|-------|--------|
| `thinking_start` | staff gem and three rising runes start pulsing |
| `thinking_update` | same focus state, motes drift; no fake progress |
| `step_change` | action clip; only the current path beacon lights |
| `tool_start` | action clip; spark at the real staff tip |
| `tool_update` | short gold trail while a call is still running |
| `tool_complete` | success clip; gold ring, stele rune, lantern flare |
| `tool_error` | error clip; red burst and gray dust, no gold |
| `answer_start` | action clip; parchment scroll starts opening |
| `answer_update` | scroll grows with real `answerChars` and adds text lines |
| `waiting` | idle; mist and fireflies calm down |
| `completed` | success convergence (short window, dock unmounts) |

Effects are confined to x≥250, so the real text and the header/activity rail are never
covered. Reduced motion freezes after one painted frame, as the engine does.

## Integration

1. Keep the folder `themes/pixel-myth/` together (`art.js` is generated, never hand-written).
2. `fragment.js` pushes `PIXEL_MYTH_THEME` into `PIXEL_THEMES`; it uses
   `definePixelTheme` and the shared clips/event map.
3. `mount.js` adds `STYLES['pixel-myth']`, `STYLE_KEYS.push('pixel-myth')` and
   `SKINS['pixel-myth']`; the skin wraps the shared `PixelSkin` with `themeId`.
4. Merge `locale.json` into the plugin dictionaries so Settings shows “Journey to the West”
   / “西游神话”.
5. The theme lab injects art → fragment before the registry and mount before the dock.
   No `client.js` change is part of this theme.

## Verification

```bash
node tools/theme-lab.mjs pixel-myth --states answer,tools --panels 920,680,520
node --test themes/pixel-myth/test.mjs
node --test test/smoke.mjs
node --check client.js
git status --short
```

- Lab: six shots in `shots/`, no page errors, `client.js restored`.
- Text clearance measured at 920/680/520: text inset 320/272/192px; the actor starts at
  CSS x=608/414/334; no overlap.
- Theme test: 7/7 passed; smoke suite: 93/93 passed; `node --check client.js`: OK.

## Known gaps

- At 680 and 520 the engine uses scale 1 and letterboxes the 448-wide scene; the side bars
  are the engine background, not theme art.
- The pagoda is compact at 1x; its roofs read best at 920.
- `answer` visuals require the phase to settle for 1.8s after reasoning stops, which is the
  shared `derivePhase` rule.
- Success/error clips are short (≈0.6s); the published shots cover `answer` and `tools`
  per the contract.
