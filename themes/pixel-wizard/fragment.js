/* Pixel theme: Wizarding Academy (pixel-wizard).
 * Study library, apprentice, grimoire and a gothic window. All art is drawn by
 * make_assets.py (Pillow), embedded by tools/embed-art.mjs. The actor animation
 * still comes from PIXEL_CLIPS through the shared animator: this file only adds
 * scenery, props, effects and a foreground desk. */
const PIXEL_WIZARD_THEME = (function () {
  const theme = definePixelTheme({
    id: 'pixel-wizard',
    name: 'Wizarding Academy',
    kind: 'wizard',
    colors: {
      bg: '#0b0818',
      accent: '#8fe8e0',
      warm: '#f6d27a',
      dim: '#3a2f5c'
    },
    assets: {
      bg: PIXEL_WIZARD_ART.bg,
      char: PIXEL_WIZARD_ART.char,
      prop: PIXEL_WIZARD_ART.prop,
      desk: PIXEL_WIZARD_ART.desk
    }
  });

  const ACTOR_X = 298;
  const DESK_X = 330;
  const DESK_Y = 24;
  const GRIMOIRE = { x: 370, y: 19 };
  const QUILL = { x: 402, y: 22 };

  /* Wand tip per clip and frame, in scene pixels (actor sprite sits at 298, 0). */
  const WAND_TIPS = {
    idle: [[320, 6], [320, 6], [321, 5], [320, 6]],
    action: [[320, 7], [321, 2], [321, 8], [320, 5]],
    success: [[320, 5], [321, 1], [321, 1], [320, 3]],
    error: [[320, 20], [321, 23], [320, 24], [320, 10]]
  };

  function wandTip(frame) {
    const rows = WAND_TIPS[frame.clip] || WAND_TIPS.idle;
    const index = Math.max(0, Math.min(rows.length - 1, frame.frame || 0));
    return rows[index];
  }

  function rgba(r, g, b, a) {
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a.toFixed(3) + ')';
  }

  /* Environment: moon pool, two light shafts, sconce halo and drifting dust. */
  const academyEnv = {
    id: 'academy-env',
    layer: 'environment',
    order: 10,
    draw: function (api, frame) {
      const now = frame.reduced ? 0 : frame.now;
      const calm = frame.signals.phase === 'waiting';

      api.rect('rgba(112,150,224,0.055)', 350, 27, 64, 4);
      api.rect('rgba(112,150,224,0.035)', 356, 26, 52, 1);
      for (let shaft = 0; shaft < 2; shaft += 1) {
        const x0 = 362 + shaft * 34;
        for (let y = 12; y < 28; y += 1) {
          const x = x0 + Math.round((y - 12) * 0.32);
          api.rect('rgba(120,158,232,0.030)', x, y, 1 + Math.round((y - 12) * 0.10), 1);
        }
      }

      const flick = frame.reduced ? 0 : Math.sin(now / 240) * 0.035 + Math.sin(now / 97) * 0.015;
      api.rect(rgba(255, 190, 90, 0.10 + flick), 433, 7, 15, 11);
      api.rect(rgba(255, 190, 90, 0.05 + flick * 0.5), 430, 5, 21, 15);

      /* The reading-desk candle (foreground sprite) gets its halo here; the glow
         sits above the desk lip so the desk sprite never covers it. */
      const deskFlick = frame.reduced ? 0 : Math.sin(now / 190) * 0.022;
      api.rect(rgba(255, 188, 96, 0.09 + deskFlick), 334, 22, 8, 3);
      api.rect(rgba(255, 188, 96, 0.05 + deskFlick * 0.6), 332, 21, 12, 4);

      const motes = calm ? 4 : 7;
      for (let i = 0; i < motes; i += 1) {
        const drift = frame.reduced ? 0 : now / 210;
        const x = 176 + Math.round((i * 47 + drift) % 252);
        const y = 4 + ((i * 7 + Math.floor(now / 900)) % 22);
        if (i % 3 === 0) api.rect('rgba(246,210,124,0.32)', x, y, 1, 1);
        else api.rect('rgba(143,232,224,0.20)', x, y, 1, 1);
      }
    }
  };

  /* Props: the potion shelf stack on the far right, with a soft contact shadow. */
  const academyProps = {
    id: 'academy-props',
    layer: 'props',
    order: 30,
    draw: function (api) {
      api.rect('rgba(0,0,0,0.30)', 423, 30, 18, 2);
      api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 424, 16, 1);
    }
  };

  /* Effects: breathing wand glow, spell trail into the grimoire, success rune
     ring, error smoke, thinking motes and the answer quill. No progress bars. */
  const academyFx = {
    id: 'academy-fx',
    layer: 'effects',
    order: 40,
    draw: function (api, frame) {
      const now = frame.reduced ? 0 : frame.now;
      const clip = frame.clip;
      const phase = frame.signals.phase || '';
      const tip = wandTip(frame);
      const pulse = frame.reduced ? 0.5 : (Math.sin(now / 260) + 1) / 2;

      if (clip === 'error') {
        api.rect('rgba(255,120,96,0.75)', tip[0], tip[1], 1, 1);
        api.rect('rgba(255,120,96,0.16)', tip[0] - 1, tip[1] - 1, 3, 3);
        const p = Math.min(1, frame.clipTime / 900);
        for (let i = 0; i < 5; i += 1) {
          const t = Math.max(0, Math.min(1, p * 1.6 - i * 0.12));
          if (t <= 0) continue;
          const x = tip[0] + 1 + i * 3 + Math.round(Math.sin(i * 2.1) * 2 + t * 3);
          const y = tip[1] - 4 - Math.round(t * (7 + i * 2));
          api.rect(rgba(120, 104, 140, 0.34 * (1 - t)), x, y, 1 + (i % 2), 1);
        }
        api.rect('rgba(190,70,86,0.05)', 0, 0, 448, 32);
      } else {
        const gold = clip === 'success';
        const halo = gold ? rgba(246, 211, 124, 0.10 + pulse * 0.10) : rgba(143, 232, 224, 0.09 + pulse * 0.08);
        api.rect(halo, tip[0] - 1, tip[1] - 1, 3, 3);
        api.rect(gold ? 'rgba(246,211,124,0.95)' : 'rgba(143,232,224,0.90)', tip[0], tip[1], 1, 1);
        api.rect(gold ? 'rgba(246,211,124,0.55)' : 'rgba(143,232,224,0.55)', tip[0], tip[1] - 1, 1, 1);
        api.rect(gold ? 'rgba(246,211,124,0.40)' : 'rgba(143,232,224,0.40)', tip[0] + 1, tip[1], 1, 1);
      }

      if (clip === 'action' && phase !== 'answer') {
        const p = Math.min(1, frame.clipTime / 900);
        for (let i = 0; i < 4; i += 1) {
          const t = (now / 520 + i / 4) % 1;
          const x = tip[0] + (GRIMOIRE.x - tip[0]) * t;
          const y = tip[1] + (GRIMOIRE.y - tip[1]) * t - Math.sin(t * Math.PI) * 7;
          api.rect(i % 2 ? 'rgba(143,232,224,0.80)' : 'rgba(246,211,124,0.80)', Math.round(x), Math.round(y), 1, 1);
        }
        const r = 2 + Math.round(p * 2);
        api.rect('rgba(143,232,224,0.50)', GRIMOIRE.x - r, GRIMOIRE.y, 1, 1);
        api.rect('rgba(143,232,224,0.50)', GRIMOIRE.x + r, GRIMOIRE.y, 1, 1);
        api.rect('rgba(143,232,224,0.32)', GRIMOIRE.x, GRIMOIRE.y - r, 1, 1);
        api.rect('rgba(143,232,224,0.32)', GRIMOIRE.x, GRIMOIRE.y + r, 1, 1);
      }

      if (clip === 'success') {
        const p = Math.min(1, frame.clipTime / 800);
        for (let i = 0; i < 10; i += 1) {
          const angle = (i / 10) * Math.PI * 2;
          const radius = 7 + p * 15;
          const x = Math.round(310 + Math.cos(angle) * radius);
          const y = Math.round(14 + Math.sin(angle) * radius * 0.6);
          api.rect(i % 2 ? 'rgba(246,211,124,0.90)' : 'rgba(143,232,224,0.80)', x, y, 1, 1);
        }
        const lift = Math.round(p * 3);
        api.rect('rgba(246,211,124,0.70)', 340, 9 - lift, 1, 1);
        api.rect('rgba(246,211,124,0.50)', 344, 13 - lift, 1, 1);
      }

      if (phase === 'thinking' && clip === 'idle' && !frame.reduced) {
        for (let i = 0; i < 3; i += 1) {
          const t = (now / 1600 + i / 3) % 1;
          const x = 368 + Math.round(Math.sin(i * 2 + now / 900) * 5);
          const y = 23 - Math.round(t * 10);
          api.rect(rgba(246, 210, 124, (1 - t) * 0.45), x, y, 1, 1);
        }
      }

      /* Tools at work: a small rune sigil orbits over the grimoire, so the
         "spell is running" read survives between the short action clips.
         Purely ambient: it never implies how much work is done. */
      if (phase === 'tools' && clip !== 'success' && clip !== 'error') {
        const orbit = frame.reduced ? 0 : now / 900;
        api.rect('rgba(143,232,224,0.07)', 360, 19, 21, 6);
        for (let i = 0; i < 3; i += 1) {
          const angle = orbit + (i * Math.PI * 2) / 3;
          const cx = Math.round(GRIMOIRE.x + Math.cos(angle) * 7);
          const cy = Math.round(21 + Math.sin(angle) * 2.2);
          const fade = frame.reduced ? 0.8 : 0.55 + 0.35 * (0.5 + 0.5 * Math.cos(orbit + i * 2.1));
          api.rect(rgba(143, 232, 224, fade * 0.35), cx - 1, cy, 3, 1);
          api.rect(rgba(143, 232, 224, fade), cx, cy, 1, 1);
          api.rect(rgba(143, 232, 224, fade * 0.7), cx, cy - 1, 1, 1);
          api.rect(rgba(143, 232, 224, fade * 0.7), cx, cy + 1, 1, 1);
          api.rect(rgba(246, 211, 124, fade * 0.65), cx, cy, 1, 1);
        }
        if (!frame.reduced) {
          const t = (now % 1600) / 1600;
          api.rect(rgba(246, 211, 124, 0.55 * (1 - t)), GRIMOIRE.x + 3, 22 - Math.round(t * 7), 1, 1);
        }
      }

      if (phase === 'answer' && !frame.reduced) {
        const glow = 0.22 + Math.abs(Math.sin(now / 300)) * 0.30;
        api.rect(rgba(246, 211, 124, glow), QUILL.x, QUILL.y, 2, 1);
        api.rect('rgba(246,211,124,0.14)', QUILL.x - 2, QUILL.y - 1, 6, 2);
        const t = (now / 900) % 1;
        api.rect('rgba(143,232,224,0.45)', QUILL.x + Math.round(t * 4), QUILL.y - Math.round(t * 3), 1, 1);
      }
    }
  };

  /* Foreground: the reading desk sits in front of the scene, then scanlines and
     a soft vignette keep the shared left-hand text readable. */
  const academyForeground = {
    id: 'academy-fore',
    layer: 'foreground',
    order: 50,
    draw: function (api, frame) {
      const view = api.view();
      api.sprite('desk', { frameWidth: 78, frameHeight: 8, columns: 1, row: 0 }, 0, DESK_X, DESK_Y, 1);
      for (let y = 0; y < view.logicalHeight; y += 2) {
        api.rect('rgba(0,0,0,0.05)', 0, y, view.logicalWidth, 1);
      }
      api.rect('rgba(0,0,0,0.18)', 0, 0, 4, view.logicalHeight);
      api.rect('rgba(0,0,0,0.18)', view.logicalWidth - 4, 0, 4, view.logicalHeight);
      api.rect('rgba(0,0,0,0.16)', 0, 30, view.logicalWidth, 2);
    }
  };

  theme.scene.characterX = ACTOR_X;
  theme.scene.layers = [
    pixelBackgroundLayer('bg', theme.colors.bg),
    academyEnv,
    pixelActorLayer(),
    academyProps,
    academyFx,
    academyForeground
  ];
  theme.layout = { scene: 'wide', textSide: 'left' };
  return theme;
})();

PIXEL_THEMES.push(PIXEL_WIZARD_THEME);
