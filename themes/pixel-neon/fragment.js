/* PIXEL-04 · Vice City Nights (pixel-neon)
 *
 * An original neon-noir boulevard at night: layered skyline, wet bay, motel
 * neon, palms and a rear-view task car parked at the curb. The car is the
 * task vehicle — it idles, pulls away when a tool starts, keeps rolling while
 * the tool runs, brakes when it lands and throws hazards on failure. The GPS
 * panel on the right is a compact stage meter, never a real position.
 *
 * All animation still runs through the PIXEL engine animator: this fragment
 * only picks the sprite row that matches the real signals and paints the
 * weather/neon layers around it.
 */
const PIXEL_NEON_NODES = [[5, 10], [5, 6], [14, 6], [14, 9], [24, 9], [24, 6], [33, 6]];
const PIXEL_NEON_GPS = { x: 403, y: 18, w: 42, h: 13 };
const PIXEL_NEON_PINK = '255,79,163';
const PIXEL_NEON_CYAN = '79,230,255';
const PIXEL_NEON_AMBER = '255,209,102';
const PIXEL_NEON_RED = '255,47,95';
const PIXEL_NEON_GREEN = '111,255,176';

function pixelNeonLine(api, color, x1, y1, x2, y2) {
  if (x1 === x2) {
    api.rect(color, x1, Math.min(y1, y2), 1, Math.abs(y2 - y1) + 1);
  } else if (y1 === y2) {
    api.rect(color, Math.min(x1, x2), y1, Math.abs(x2 - x1) + 1, 1);
  }
}

function pixelNeonClock(frame) {
  /* honour reduced motion: keep the neon static and honest */
  return frame.reduced ? 1600 : Number(frame.now) || 0;
}

function pixelNeonFlags(frame) {
  const signals = frame.signals || {};
  const activities = Array.isArray(signals.activities) ? signals.activities : [];
  const now = pixelNeonClock(frame);
  let running = false;
  let done = 0;
  let failed = false;
  for (let i = 0; i < activities.length; i += 1) {
    const item = activities[i];
    if (!item) continue;
    if (item.status === 'running') running = true;
    else if (item.status === 'completed') done += 1;
    else if (item.status === 'failed') failed = true;
  }
  const lastDone = Number(signals.lastDoneAt) || 0;
  const lastFail = Number(signals.lastFailAt) || 0;
  const doneHot = lastDone > 0 && now - lastDone < 1600;
  const failHot = (failed && !running) || (lastFail > 0 && now - lastFail < 2200);
  return {
    now: now,
    running: running,
    done: done,
    failed: failed,
    doneHot: doneHot,
    failHot: failHot,
    phase: typeof signals.phase === 'string' ? signals.phase : ''
  };
}

/* The engine plays `action` as a one-shot, so the car would park again a
 * half second into a long tool call. Keep the car rolling while a real tool
 * is still running (or the answer is streaming); everything else is the
 * engine clip row. The frame index still comes from the animator. */
function pixelNeonCarRow(frame, flags) {
  if (frame.clip === 'error') return 3;
  if (frame.clip === 'success') return 2;
  if (frame.clip === 'action') return 1;
  if (flags.running || flags.phase === 'answer') return 1;
  return 0;
}

function pixelNeonGps(api, frame, flags) {
  const gx = PIXEL_NEON_GPS.x;
  const gy = PIXEL_NEON_GPS.y;
  const nodes = PIXEL_NEON_NODES;
  const stage = Math.max(0, Math.min(nodes.length - 1, flags.done + (flags.running ? 1 : 0)));
  const routeTint = flags.failHot ? PIXEL_NEON_RED : (flags.doneHot ? PIXEL_NEON_GREEN : PIXEL_NEON_PINK);
  let i;
  for (i = 0; i < nodes.length - 1; i += 1) {
    pixelNeonLine(api, 'rgba(' + PIXEL_NEON_CYAN + ',0.20)', gx + nodes[i][0], gy + nodes[i][1], gx + nodes[i + 1][0], gy + nodes[i + 1][1]);
  }
  for (i = 0; i < stage; i += 1) {
    pixelNeonLine(api, 'rgba(' + routeTint + ',0.92)', gx + nodes[i][0], gy + nodes[i][1], gx + nodes[i + 1][0], gy + nodes[i + 1][1]);
  }
  for (i = 0; i < nodes.length; i += 1) {
    const nx = gx + nodes[i][0];
    const ny = gy + nodes[i][1];
    if (i > stage) {
      api.rect('rgba(' + PIXEL_NEON_CYAN + ',0.32)', nx, ny, 1, 1);
      continue;
    }
    if (i === nodes.length - 1) {
      const pulse = flags.doneHot ? (Math.floor(flags.now / 220) % 2 ? 0 : 1) : 0;
      api.rect('rgba(' + routeTint + ',0.95)', nx - 1, ny - 1, 3, 3);
      api.rect('rgba(7,6,15,1)', nx, ny, 1, 1);
      api.rect('rgba(255,236,170,0.95)', nx, ny, 1, 1 + pulse);
    } else if (i === stage) {
      const blink = flags.running ? (Math.floor(flags.now / 260) % 2) : 1;
      api.rect('rgba(' + routeTint + ',' + (blink ? '0.95' : '0.35') + ')', nx - 1, ny - 1, 3, 3);
      api.rect('rgba(255,236,214,1)', nx, ny, 1, 1);
    } else {
      api.rect('rgba(255,196,220,0.78)', nx, ny, 1, 1);
    }
  }
  /* thinking: a slow radar sweep that never implies progress */
  if (flags.phase === 'thinking' && !flags.running) {
    const sweep = 3 + Math.floor((flags.now / 90) % 34);
    api.rect('rgba(' + PIXEL_NEON_CYAN + ',0.16)', gx + sweep, gy + 5, 1, 6);
  }
  /* header status pip */
  const pip = flags.failHot
    ? 'rgba(' + PIXEL_NEON_AMBER + ',1)'
    : flags.doneHot
      ? 'rgba(' + PIXEL_NEON_GREEN + ',1)'
      : flags.running
        ? 'rgba(' + PIXEL_NEON_CYAN + ',' + (Math.floor(flags.now / 300) % 2 ? '0.45' : '1') + ')'
        : 'rgba(' + PIXEL_NEON_CYAN + ',0.55)';
  api.rect(pip, gx + 4, gy + 2, 2, 1);
}

const PIXEL_NEON_LAYERS = [
  pixelBackgroundLayer('bg', '#07060f'),
  {
    id: 'neon-city',
    layer: 'environment',
    order: 10,
    draw: function (api, frame) {
      const flags = pixelNeonFlags(frame);
      const now = flags.now;
      const sources = [14, 62, 108, 156, 205, 250, 298, 342, 392];
      const tints = [PIXEL_NEON_PINK, PIXEL_NEON_AMBER, PIXEL_NEON_CYAN, PIXEL_NEON_PINK, PIXEL_NEON_AMBER, PIXEL_NEON_PINK, PIXEL_NEON_CYAN, PIXEL_NEON_AMBER, PIXEL_NEON_PINK];
      for (let i = 0; i < sources.length; i += 1) {
        const wob = Math.sin(now / 900 + i * 1.7);
        const x = Math.round(sources[i] + wob);
        const w = 2 + (i % 3);
        api.rect('rgba(' + tints[i] + ',0.20)', x, 12, w, 1);
        api.rect('rgba(' + tints[i] + ',0.13)', x + 1, 13, w + 1, 1);
        api.rect('rgba(' + tints[i] + ',0.08)', x, 14, w + 2, 1);
      }
      api.rect('rgba(' + PIXEL_NEON_PINK + ',0.10)', 0, 12, 448, 1);
      api.sprite('env', { frameWidth: 448, frameHeight: 32, columns: 1, row: 0 }, 0, 0, 0, 1);
      /* skyline spill crawling down the wet road, left of the car */
      const spill = [14, 62, 108, 156, 205, 250, 298, 342];
      for (let i = 0; i < spill.length; i += 1) {
        const wob = Math.round(Math.sin(now / 1100 + i * 2.1));
        const tint = i % 2 ? PIXEL_NEON_CYAN : PIXEL_NEON_PINK;
        api.rect('rgba(' + tint + ',0.07)', spill[i] + wob, 17, 1, 7 + (i % 3));
        api.rect('rgba(' + tint + ',0.04)', spill[i] + wob + 1, 24, 1, 3);
      }
      /* motel blade + roofline neon breathe */
      const flick = now % 5200;
      if (flick > 260 && flick < 360) api.rect('rgba(190,250,255,0.90)', 441, 12, 1, 1);
      if (flick > 1500 && flick < 1540) api.rect('rgba(255,196,220,0.90)', 444, 14, 1, 1);
      api.rect('rgba(' + PIXEL_NEON_PINK + ',' + (0.08 + (Math.sin(now / 700) + 1) * 0.03).toFixed(3) + ')', 361, 7, 86, 1);
      const cycle = now % 11000;
      if (cycle > 6400) api.rect('rgba(12,9,22,1)', 401, 10, 2, 2);
      if (cycle > 8800) api.rect('rgba(255,206,130,0.85)', 425, 10, 1, 1);
    }
  },
  {
    id: 'neon-driver',
    layer: 'character',
    order: 20,
    draw: function (api, frame) {
      api.rect('rgba(0,0,0,0.34)', 357, 30, 25, 1);
      api.rect('rgba(0,0,0,0.18)', 360, 31, 19, 1);
      api.sprite('char', frame.animation, frame.frame, 358, 0, 1);
    }
  },
  {
    id: 'neon-car',
    layer: 'props',
    order: 30,
    draw: function (api, frame) {
      const flags = pixelNeonFlags(frame);
      const row = pixelNeonCarRow(frame, flags);
      api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 385, 16, 1);
      api.sprite('gps', { frameWidth: 42, frameHeight: 13, columns: 1, row: 0 }, 0, PIXEL_NEON_GPS.x, PIXEL_NEON_GPS.y, 1);
      pixelNeonGps(api, frame, flags);
      api.rect('rgba(0,0,0,0.34)', 312, 29, 44, 1);
      api.rect('rgba(0,0,0,0.20)', 316, 30, 36, 1);
      if (row === 1) {
        api.rect('rgba(0,0,0,0.14)', 308, 30, 52, 1);
      }
      api.sprite('car', { frameWidth: 48, frameHeight: 24, columns: 4, row: row }, frame.frame, 310, 6, 1);
    }
  },
  {
    id: 'neon-light',
    layer: 'effects',
    order: 40,
    draw: function (api, frame) {
      const flags = pixelNeonFlags(frame);
      const now = flags.now;
      const carRow = pixelNeonCarRow(frame, flags);
      const driving = carRow === 1;
      /* wet asphalt underglow */
      api.rect('rgba(' + PIXEL_NEON_PINK + ',' + (driving ? '0.30' : '0.14') + ')', 314, 30, 40, 1);
      api.rect('rgba(' + PIXEL_NEON_CYAN + ',' + (driving ? '0.22' : '0.10') + ')', 318, 31, 32, 1);
      /* tail light bloom */
      const bloom = carRow === 2 ? 0.34 : (carRow === 3 ? 0.30 : (driving ? 0.24 : 0.14));
      const tint = carRow === 3 ? PIXEL_NEON_AMBER : PIXEL_NEON_RED;
      api.rect('rgba(' + tint + ',' + bloom + ')', 315, 22, 11, 1);
      api.rect('rgba(' + tint + ',' + bloom + ')', 343, 22, 11, 1);
      api.rect('rgba(' + tint + ',' + (bloom * 0.5) + ')', 319, 23, 6, 1);
      api.rect('rgba(' + tint + ',' + (bloom * 0.5) + ')', 345, 23, 6, 1);
      /* rolling: speed streaks low on the road, ahead of the car */
      if (driving) {
        for (let i = 0; i < 5; i += 1) {
          const t = ((now / 90 + i * 46) % 110) / 110;
          const x = Math.round(306 - t * 46);
          const y = 24 + (i * 2) % 6;
          const len = 4 + (i % 3) * 3;
          api.rect(i % 2 ? 'rgba(' + PIXEL_NEON_CYAN + ',0.34)' : 'rgba(' + PIXEL_NEON_PINK + ',0.30)', x, y, len, 1);
        }
        api.rect('rgba(' + PIXEL_NEON_CYAN + ',0.20)', 300, 27, 7, 1);
      }
      /* success: arrival sparkle ring around the car + driver */
      if (carRow === 2) {
        const spots = [[305, 9], [308, 26], [357, 7], [363, 12], [371, 25], [383, 6], [352, 3]];
        for (let i = 0; i < spots.length; i += 1) {
          if (Math.floor(now / 160 + i) % 3 === 0) continue;
          api.rect('rgba(255,236,170,0.85)', spots[i][0], spots[i][1], 1, 1);
          api.rect('rgba(' + PIXEL_NEON_CYAN + ',0.45)', spots[i][0] + 1, spots[i][1], 1, 1);
        }
        api.rect('rgba(' + PIXEL_NEON_GREEN + ',0.10)', 308, 6, 78, 1);
      }
      /* error: hard stop — red wash + hazard border on the stage meter */
      if (flags.failHot) {
        const beat = Math.floor(now / 260) % 2;
        api.rect('rgba(' + PIXEL_NEON_RED + ',' + (beat ? '0.16' : '0.08') + ')', 306, 6, 88, 26);
        api.rect('rgba(' + PIXEL_NEON_RED + ',' + (beat ? '0.9' : '0.35') + ')', PIXEL_NEON_GPS.x, PIXEL_NEON_GPS.y, PIXEL_NEON_GPS.w, 1);
        api.rect('rgba(' + PIXEL_NEON_RED + ',' + (beat ? '0.9' : '0.35') + ')', PIXEL_NEON_GPS.x, PIXEL_NEON_GPS.y + PIXEL_NEON_GPS.h - 1, PIXEL_NEON_GPS.w, 1);
        api.rect('rgba(' + PIXEL_NEON_AMBER + ',0.9)', 302, 12, 3, 1);
        api.rect('rgba(' + PIXEL_NEON_AMBER + ',0.9)', 302, 14, 3, 1);
      }
      /* puddle glints on the left lane */
      const glint = Math.floor(now / 520) % 4;
      if (glint !== 2) api.rect('rgba(' + PIXEL_NEON_CYAN + ',0.55)', 121, 27, 1, 1);
      if (glint !== 0) api.rect('rgba(' + PIXEL_NEON_PINK + ',0.45)', 131, 28, 2, 1);
      if (glint === 1) api.rect('rgba(255,236,170,0.35)', 124, 29, 1, 1);
      /* stray neon on the near curb */
      api.rect('rgba(' + PIXEL_NEON_PINK + ',0.10)', 363, 31, 36, 1);
    }
  },
  pixelForeground()
];

const PIXEL_NEON_THEME = definePixelTheme({
  id: 'pixel-neon',
  name: 'Vice City Nights',
  kind: 'neon',
  colors: { bg: '#07060f', accent: '#4fe6ff', warm: '#ff4fa3', dim: '#2a2140' },
  assets: {
    bg: PIXEL_NEON_ART.bg,
    env: PIXEL_NEON_ART.env,
    car: PIXEL_NEON_ART.car,
    char: PIXEL_NEON_ART.char,
    gps: PIXEL_NEON_ART.gps,
    prop: PIXEL_NEON_ART.prop
  }
});
PIXEL_NEON_THEME.scene.characterX = 310;
PIXEL_NEON_THEME.scene.layers = PIXEL_NEON_LAYERS;
PIXEL_THEMES.push(PIXEL_NEON_THEME);
