/* pixel-elden — The Lands Between
   A knight rests at a site of grace on the ashen edge of a broken kingdom.
   Injected before the registry; uses only the PIXEL-01 engine helpers. */

const PIXEL_ELDEN_THEME = (function () {
  const colors = {
    bg: '#0b0a0d',
    accent: '#f5c76b',
    warm: '#b03a2e',
    dim: '#6c6250'
  };

  // The scene is 448x32 logical pixels. Layout left -> right:
  //   text zone (shared overlay, x < ~250) | ruins | knight 298 | headstones 324
  //   | campfire 344 | grave stele 362 | site of grace 388 | castle wall
  // characterX must stay 298 so the engine keeps the thinking text clear.
  const ACTOR_X = 298;
  const state = { step: -1, focusAt: 0 };

  // Soft pixel light. Alpha is quantised and dithered so it reads as 16-bit art.
  function glow(api, cx, cy, rx, ry, rgb, strength) {
    for (let y = Math.floor(cy - ry); y <= cy + ry; y += 1) {
      for (let x = Math.floor(cx - rx); x <= cx + rx; x += 1) {
        const dx = (x - cx) / rx;
        const dy = (y - cy) / ry;
        const d = dx * dx + dy * dy;
        if (d > 1) continue;
        let a = (1 - d) * strength;
        if (a < 0.02) continue;
        if (a < 0.07 && (x + y) % 2 === 0) continue;
        a = Math.round(a * 40) / 40;
        api.rect('rgba(' + rgb + ',' + a.toFixed(3) + ')', x, y, 1, 1);
      }
    }
  }

  function drawGraveMarkers(api, now, reduced) {
    // three leaning headstones where the road meets the wall
    const stones = [
      [325, 25, 3, 5, 0],
      [331, 26, 3, 4, 1],
      [336, 24, 3, 6, 0]
    ];
    for (const [x, top, w, h, lean] of stones) {
      api.rect('rgba(0,0,0,0.30)', x - 1, 29, w + 3, 2);
      api.rect('#1a151f', x + lean, top, w, h);
      api.rect('#302738', x + 1 + lean, top, w - 1, 1);
      api.rect('#3d3446', x + 1 + lean, top + 1, 1, h - 2);
      if (x === 331) {
        api.rect('rgba(201,158,78,0.55)', x + 1, top + 1, 1, 1);
      }
    }
    // a scatter of ash and one low tuft
    api.rect('rgba(160,140,120,0.18)', 322, 30, 16, 1);
    if (!reduced && Math.floor(now / 1100) % 2 === 0) {
      api.rect('rgba(206,192,176,0.35)', 323, 28, 1, 1);
    }
  }

  function drawFog(api, now, reduced) {
    const t = reduced ? 0 : now / 1000;
    for (let i = 0; i < 3; i += 1) {
      const y = 23 + i * 2;
      const x = 250 + ((i * 61 + t * (5 + i * 2)) % 190);
      const w = 44 - i * 8;
      api.rect('rgba(176,158,140,' + (0.045 - i * 0.012).toFixed(3) + ')', x - w, y, w, 1);
      api.rect('rgba(176,158,140,' + (0.030 - i * 0.008).toFixed(3) + ')', x - w + 6, y + 1, w - 10, 1);
    }
  }

  function drawAsh(api, now, reduced) {
    if (reduced) return;
    for (let i = 0; i < 10; i += 1) {
      const x = 300 + ((i * 43 + 11) % 138);
      const y = Math.round((now / 220 + i * 7) % 30);
      const c = i % 4 === 0 ? 'rgba(245,199,107,0.45)' : 'rgba(206,192,176,0.28)';
      api.rect(c, x, y, 1, 1);
    }
  }

  function drawCampfire(api, now, waiting) {
    const t = Math.floor(now / 160) % 3;
    api.sprite('fire', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 344, 15, 1);
    // tongue of flame above the logs, taller while the knight rests
    const h = waiting ? 4 : 2;
    api.rect('#c96a30', 351, 14 - h, 1, h);
    api.rect('#f0a04a', 352, 13 - h, 1, h);
    api.rect(t === 0 ? '#ffe0a0' : '#f5c76b', 352, 12 - h, 1, 1);
    glow(api, 351, 15, waiting ? 7 : 6, waiting ? 6 : 5, '240,140,60', waiting ? 0.07 : 0.05);
  }

  function drawGrace(api, now, reduced) {
    api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 388, 14, 1);
    const pulse = reduced ? 0.5 : 0.5 + 0.5 * Math.sin(now / 900);
    glow(api, 396, 11, 9, 8, '245,199,107', 0.07 + pulse * 0.045);
    // rising motes, close to the wisp
    for (let i = 0; i < 5; i += 1) {
      const rise = reduced ? i * 2 : Math.round((now / 55 + i * 4) % 12);
      const y = 12 - rise;
      if (y < 0) continue;
      const x = 395 + Math.round(Math.sin(now / 700 + i * 1.9) * 2);
      const a = 0.5 * (1 - rise / 12);
      api.rect('rgba(245,199,107,' + a.toFixed(2) + ')', x, y, 1, 1);
    }
  }

  return (function build() {
    const theme = definePixelTheme({
      id: 'pixel-elden',
      name: 'The Lands Between',
      kind: 'elden',
      colors: colors,
      assets: {
        bg: PIXEL_ELDEN_ART.bg,
        char: PIXEL_ELDEN_ART.char,
        prop: PIXEL_ELDEN_ART.prop,
        fire: PIXEL_ELDEN_ART.fire,
        stele: PIXEL_ELDEN_ART.stele
      }
    });

    theme.scene.characterX = ACTOR_X;
    theme.layout = { scene: 'wide', textSide: 'left' };

    theme.scene.layers = [
      pixelBackgroundLayer('bg', colors.bg),
      {
        id: 'elden-env',
        layer: 'environment',
        order: 10,
        draw: function (api, frame) {
          const now = frame.now;
          drawFog(api, now, frame.reduced);
          glow(api, 310, 17, 16, 12, '245,199,107', 0.075);
          drawGraveMarkers(api, now, frame.reduced);
          drawAsh(api, now, frame.reduced);
          // step_change: the grace sends a focus flare toward the knight
          const step = Number(frame.signals.step) || 0;
          if (step !== state.step) {
            state.step = step;
            state.focusAt = now;
          }
          const age = now - state.focusAt;
          if (!frame.reduced && age >= 0 && age < 900 && state.focusAt > 0) {
            const p = age / 900;
            const x = Math.round(396 - (396 - 312) * p);
            api.rect('rgba(245,199,107,0.13)', x - 7, 11, 14, 3);
            api.rect('rgba(245,199,107,' + (0.55 * (1 - p)).toFixed(2) + ')', x, 12, 1, 1);
            api.rect('rgba(255,232,176,' + (0.35 * (1 - p)).toFixed(2) + ')', x + 1, 13, 1, 1);
          }
        }
      },
      pixelActorLayer(),
      {
        id: 'elden-props',
        layer: 'props',
        order: 30,
        draw: function (api, frame) {
          const waiting = frame.signals.phase === 'waiting';
          drawCampfire(api, frame.now, waiting);
          api.sprite('stele', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 362, 15, 1);
          api.rect('rgba(0,0,0,0.28)', 363, 29, 14, 2);
          api.rect('rgba(0,0,0,0.28)', 345, 29, 14, 2);
          drawGrace(api, frame.now, frame.reduced);
        }
      },
      {
        id: 'elden-fx',
        layer: 'effects',
        order: 40,
        draw: function (api, frame) {
          const view = api.view();
          const now = frame.now;
          const waiting = frame.signals.phase === 'waiting';
          if (waiting) {
            glow(api, 350, 16, 10, 8, '240,140,60', 0.045 + (frame.reduced ? 0 : 0.025 * (0.5 + 0.5 * Math.sin(now / 420))));
            if (!frame.reduced) {
              for (let i = 0; i < 3; i += 1) {
                const y = 12 - Math.round((now / 90 + i * 6) % 12);
                if (y >= 0) api.rect('rgba(240,150,70,0.5)', 349 + i * 2, y, 1, 1);
              }
            }
          }
          if (frame.clip === 'action') {
            api.rect('rgba(150,132,108,0.16)', 294, 29, 32, 2);
            for (let i = 0; i < 4; i += 1) {
              const f = (frame.frame + i) % 4;
              api.rect(i % 2 ? '#f5c76b' : '#8a602a', 314 + f * 2, 6 + ((f * 3 + i) % 6), 1, 1);
            }
          }
          if (frame.clip === 'success') {
            const p = Math.min(1, frame.clipTime / 700);
            const cx = 310;
            const cy = 13;
            for (let i = 0; i < 12; i += 1) {
              const angle = (i / 12) * Math.PI * 2;
              const radius = 6 + p * 13;
              api.rect(i % 3 === 0 ? '#ffe8b0' : '#c99e4e',
                Math.round(cx + Math.cos(angle) * radius),
                Math.round(cy + Math.sin(angle) * radius * 0.7), 1, 1);
            }
            api.rect('rgba(245,199,107,' + (0.20 * (1 - p)).toFixed(3) + ')', 305, 0, 10, 13);
            api.rect('rgba(255,232,176,' + (0.30 * (1 - p)).toFixed(3) + ')', 308, 0, 4, 9);
          }
          if (frame.clip === 'idle' && !frame.reduced) {
            const t = Math.floor(now / 700) % 2;
            api.rect(t ? 'rgba(240,205,130,0.55)' : 'rgba(240,205,130,0.18)', 321, 26, 1, 1);
          }
          if (frame.clip === 'error') {
            const p = Math.min(1, frame.clipTime / 600);
            api.rect('rgba(160,40,34,' + (0.26 * (1 - p)).toFixed(3) + ')', 0, 0, view.logicalWidth, view.logicalHeight);
            api.rect('rgba(208,70,60,' + (0.55 * (1 - p)).toFixed(3) + ')', 296, 2, 26, 1);
            api.rect('rgba(208,70,60,' + (0.32 * (1 - p)).toFixed(3) + ')', 300, 28, 22, 2);
          }
        }
      },
      {
        id: 'elden-fore',
        layer: 'foreground',
        order: 50,
        draw: function (api) {
          const view = api.view();
          api.rect('#0c0a10', 300, 30, 1, 2);
          api.rect('#0c0a10', 302, 29, 1, 3);
          api.rect('#0c0a10', 305, 30, 1, 2);
          api.rect('#0c0a10', 424, 30, 1, 2);
          api.rect('#0c0a10', 426, 29, 1, 3);
          api.rect('#0c0a10', 429, 30, 1, 2);
          api.rect('rgba(0,0,0,0.10)', 0, 0, view.logicalWidth, 1);
          api.rect('rgba(0,0,0,0.10)', 0, view.logicalHeight - 2, view.logicalWidth, 2);
          api.rect('rgba(0,0,0,0.22)', 0, 0, 4, view.logicalHeight);
          api.rect('rgba(0,0,0,0.22)', view.logicalWidth - 4, 0, 4, view.logicalHeight);
        }
      }
    ];

    return theme;
  })();
})();

PIXEL_THEMES.push(PIXEL_ELDEN_THEME);

// Clip contract: idle / action / success / error all come from PIXEL_CLIPS.
