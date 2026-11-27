/* pixel-myth — Journey to the West, original eastern-myth pixel scene.
   Character sheet rows follow the shared PIXEL_CLIPS: 'idle', 'action', 'success', 'error'. */
const PIXEL_MYTH_THEME = (function () {
  const ACTOR_X = 298;
  const GOLD = '#d8b25e';
  const GOLD_HI = '#f2dc9a';
  const JADE = '#a9c8a0';
  const RED = '#c94a3c';
  const NODES = [[270, 30], [338, 29], [378, 28], [416, 29]];
  const TIPS = [[300, 2], [321, 2], [323, 11], [322, 28]];

  const theme = definePixelTheme({
    id: 'pixel-myth',
    name: 'Myth',
    kind: 'myth',
    colors: { bg: '#070a0e', accent: GOLD, warm: '#c08a3c', dim: '#74847a' },
    assets: { bg: PIXEL_MYTH_ART.bg, char: PIXEL_MYTH_ART.char, prop: PIXEL_MYTH_ART.prop }
  });

  theme.scene.characterX = ACTOR_X;

  function runningCount(signals) {
    const list = signals.activities || [];
    let count = 0;
    for (let i = 0; i < list.length; i += 1) {
      const item = list[i];
      if (item && (item.status === 'running' || item.state === 'running')) count += 1;
    }
    return count;
  }

  function alpha(color, value) {
    return 'rgba(' + color + ',' + Math.max(0, Math.min(1, value)).toFixed(3) + ')';
  }

  function drawMist(api, frame) {
    const t = frame.now / 1000;
    const calm = frame.signals.phase === 'waiting' ? 0.55 : 1;
    const bands = [[24, 0.10, 7], [26, 0.07, 5], [22, 0.045, 3]];
    for (let b = 0; b < bands.length; b += 1) {
      const y = bands[b][0];
      const base = (t * bands[b][2] * calm + b * 151) % 448;
      for (let d = 0; d < 6; d += 1) {
        const x = (base + d * 23) % 448;
        api.rect(alpha('157,179,164', bands[b][1] * calm), x, y + (d % 2), 11, 1);
      }
    }
    const fog = 0.05 + 0.03 * Math.sin(t * 0.9);
    api.rect(alpha('163,185,170', fog), 296, 25, 148, 1);
    api.rect(alpha('163,185,170', fog * 0.8), 320, 23, 118, 1);
  }

  function drawFireflies(api, frame) {
    const t = frame.now / 1000;
    const calm = frame.signals.phase === 'waiting' ? 0.45 : 1;
    for (let i = 0; i < 6; i += 1) {
      const x = 312 + ((i * 37 + Math.sin(t * 0.6 + i * 1.3) * 7 + 120) % 118);
      const y = 13 + ((i * 5 + Math.sin(t * 0.9 + i * 1.9) * 3 + 12) % 12);
      const glow = (0.30 + 0.28 * Math.sin(t * 1.6 + i * 2.1)) * calm;
      api.rect(alpha('216,178,94', glow * 0.5), x, y, 1, 1);
      if (i % 3 === 0) api.rect(alpha('169,200,160', glow), x + 1, y, 1, 1);
    }
    api.rect(alpha('192,154,74', 0.20 + 0.10 * Math.sin(t * 1.7)), 319, 20, 1, 1);
    api.rect(alpha('192,154,74', 0.16 + 0.09 * Math.sin(t * 1.7 + 1.2)), 333, 18, 1, 1);
    api.rect(alpha('224,178,94', 0.22 + 0.14 * Math.sin(t * 2.1)), 352, 21, 2, 1);
    api.rect(alpha('224,178,94', 0.22 + 0.14 * Math.sin(t * 2.1 + 1.1)), 372, 21, 2, 1);
  }

  function drawBirds(api, frame) {
    const t = frame.now / 1000;
    for (let i = 0; i < 3; i += 1) {
      const x = 240 + ((t * 3 + i * 9) % 60);
      const y = 7 - (i % 2);
      api.rect(alpha('120,140,136', 0.5), x, y, 2, 1);
      api.rect(alpha('120,140,136', 0.35), x + 2, y - 1, 1, 1);
    }
  }

  function drawStepBeacons(api, frame) {
    const step = Number(frame.signals.step) || 0;
    const active = step > 0 ? (step - 1) % NODES.length : -1;
    for (let i = 0; i < NODES.length; i += 1) {
      const x = NODES[i][0];
      const y = NODES[i][1];
      if (i === active) {
        const pulse = 0.55 + 0.45 * Math.sin(frame.now / 210);
        api.rect(alpha('216,178,94', 0.95), x, y - 1, 1, 1);
        api.rect(alpha('216,178,94', 0.16 * pulse), x - 1, y - 3, 3, 3);
        api.rect(alpha('242,220,154', 0.30), x, y - 2, 1, 1);
      } else {
        api.rect(alpha('116,132,112', 0.35), x, y, 1, 1);
      }
    }
  }

  function drawToolSparks(api, frame) {
    if (frame.signals.phase === 'answer') return;
    if (!runningCount(frame.signals)) return;
    const f = Math.max(0, Math.min(3, frame.frame | 0));
    const tip = TIPS[f];
    const prev = TIPS[Math.max(0, f - 1)];
    for (let i = 1; i <= 3; i += 1) {
      const x = prev[0] + (tip[0] - prev[0]) * (i / 4);
      const y = prev[1] + (tip[1] - prev[1]) * (i / 4);
      api.rect(alpha('216,178,94', 0.42 - i * 0.09), x, y, 1, 1);
    }
    api.rect(GOLD_HI, tip[0], tip[1], 1, 1);
    if (f === 0) {
      api.rect(alpha('216,178,94', 0.55), tip[0] - 1, tip[1] + 1, 1, 1);
    } else if (f === 1) {
      api.rect(alpha('242,220,154', 0.8), tip[0], tip[1] + 1, 1, 1);
      api.rect(alpha('216,178,94', 0.5), tip[0] - 2, tip[1] + 2, 1, 1);
    } else if (f === 2) {
      api.rect(alpha('242,220,154', 0.9), tip[0] - 1, tip[1] - 1, 1, 1);
      api.rect(alpha('216,178,94', 0.7), tip[0] - 2, tip[1] - 2, 1, 1);
      api.rect(alpha('242,220,154', 0.55), tip[0] - 3, tip[1] - 3, 1, 1);
    } else {
      api.rect(alpha('216,178,94', 0.75), tip[0] - 1, tip[1] + 1, 1, 1);
      api.rect(alpha('242,220,154', 0.5), tip[0] - 3, tip[1] + 2, 1, 1);
    }
  }

  function drawGoldRing(api, frame) {
    const p = Math.min(1, frame.clipTime / 620);
    const cx = 311;
    const cy = 17;
    const radius = 5 + p * 13;
    for (let i = 0; i < 8; i += 1) {
      const a = (i / 8) * Math.PI * 2 - Math.PI / 2;
      const x = cx + Math.cos(a) * radius;
      const y = cy + Math.sin(a) * radius * 0.55;
      api.rect(i % 2 === 0 ? GOLD_HI : GOLD, x, y, 1, 1);
    }
    for (let i = 0; i < 6; i += 1) {
      const x = 300 + ((i * 11 + frame.clipTime / 12) % 30);
      const y = 6 + ((i * 7 + frame.clipTime / 26) % 20);
      api.rect(alpha('233,203,124', 0.30 * (1 - p)), x, y, 1, 1);
    }
    const q = Math.min(1, Math.max(0, (frame.clipTime - 70) / 620));
    if (q > 0) {
      for (let i = 0; i < 10; i += 1) {
        const a = (i / 10) * Math.PI * 2;
        api.rect(alpha('233,203,124', 0.75 * (1 - q * 0.4)), 394 + Math.cos(a) * 9 * q, 20 + Math.sin(a) * 4 * q, 1, 1);
      }
    }
    const glow = 0.25 + 0.30 * Math.sin(frame.clipTime / 80);
    api.rect(alpha('233,203,124', Math.max(0.1, glow)), 351, 21, 2, 1);
    api.rect(alpha('233,203,124', Math.max(0.1, glow)), 371, 21, 2, 1);
    api.rect(alpha('242,220,154', 0.35), 362, 1, 1, 2);
  }

  function drawError(api, frame) {
    const p = Math.min(1, frame.clipTime / 600);
    api.rect(alpha('201,74,60', 0.10 * (1 - p * 0.5)), 250, 0, 198, 32);
    for (let i = 0; i < 6; i += 1) {
      const a = (i / 6) * Math.PI * 2 + 0.4;
      const r = 5 + p * 9;
      api.rect(alpha('201,74,60', 0.85 - p * 0.4), 316 + Math.cos(a) * r, 16 + Math.sin(a) * r * 0.6, 1, 1);
    }
    for (let i = 0; i < 5; i += 1) {
      api.rect(alpha('150,146,136', 0.30 * (1 - p)), 303 + i * 4, 28 - ((frame.clipTime / 40 + i * 3) % 7), 1, 1);
    }
    api.rect(alpha('242,220,154', 0.18), 351, 21, 2, 1);
    api.rect(alpha('242,220,154', 0.18), 371, 21, 2, 1);
  }

  function drawThinking(api, frame) {
    const t = frame.now / 1000;
    const pulse = 0.5 + 0.5 * Math.sin(t * 2.4);
    api.rect(alpha('242,220,154', 0.45 + 0.4 * pulse), 319, 5, 1, 1);
    api.rect(alpha('216,178,94', 0.16 + 0.12 * pulse), 318, 3, 3, 4);
    for (let i = 0; i < 3; i += 1) {
      const rise = (t * 7 + i * 6) % 16;
      const y = 19 - rise;
      const x = 318 + Math.sin(t * 1.3 + i * 2.1) * 1.5;
      api.rect(alpha('216,178,94', 0.45 * (1 - rise / 16)), x, y, 1, 1);
    }
  }

  function drawScroll(api, frame) {
    const s = frame.signals;
    const open = Math.min(1, (Number(s.answerChars) || 0) / 24);
    if (open <= 0) return;
    const x = 325;
    const y = 7;
    const h = Math.max(4, Math.round(3 + open * 14));
    api.rect('#2c2016', x, y, 7, h);
    api.rect('#e3d3ac', x + 1, y + 1, 5, h - 2);
    api.rect('#b89a68', x + 1, y + 1, 5, 1);
    api.rect('#9a7f52', x + 1, y + h - 2, 5, 1);
    const lines = Math.min(4, Math.floor((Number(s.answerChars) || 0) / 40) + 1);
    for (let i = 0; i < lines; i += 1) {
      const w = i === lines - 1 ? 3 : 4;
      api.rect('#6b5136', x + 2, y + 4 + i * 3, w, 1);
    }
    api.rect(GOLD, x + 1, y + h - 4, 2, 2);
  }

  function drawForeground(api, frame) {
    const t = frame.now / 1000;
    const sway = Math.sin(t * 1.3) > 0 ? 1 : 0;
    api.rect('rgba(8,13,10,0.9)', 330, 29, 1, 2);
    api.rect('rgba(44,58,44,0.8)', 329 + sway, 28, 1, 1);
    api.rect('rgba(8,13,10,0.9)', 408, 30, 1, 1);
    api.rect('rgba(44,58,44,0.7)', 407 + sway, 28, 1, 2);
    api.rect('rgba(8,13,10,0.85)', 412, 29, 1, 2);
    api.rect('rgba(8,13,10,1)', 434, 26, 8, 6);
    api.rect('rgba(52,64,52,0.6)', 434, 26, 8, 1);
    api.rect('rgba(8,13,10,1)', 436, 24, 4, 2);
    api.rect('rgba(0,0,0,0.24)', 0, 31, 448, 1);
    api.rect('rgba(0,0,0,0.20)', 0, 0, 4, 32);
    api.rect('rgba(0,0,0,0.20)', 444, 0, 4, 32);
  }

  theme.scene.layers = [
    pixelBackgroundLayer('bg', theme.colors.bg),
    {
      id: 'env',
      layer: 'environment',
      order: 10,
      draw: function (api, frame) {
        drawMist(api, frame);
        drawBirds(api, frame);
        drawFireflies(api, frame);
      }
    },
    {
      id: 'actor',
      layer: 'character',
      order: 20,
      draw: function (api, frame) {
        let lift = 0;
        if (frame.clip === 'action' && frame.frame === 2) lift = 2;
        if (frame.clip === 'success' && frame.frame === 1) lift = 1;
        api.rect('rgba(0,0,0,0.18)', ACTOR_X + 1, 29, 22, 1);
        api.rect('rgba(0,0,0,0.30)', ACTOR_X + 3, 30, 22 - lift * 4, 2);
        api.sprite('char', frame.animation, frame.frame, ACTOR_X, 0, 1);
      }
    },
    {
      id: 'prop',
      layer: 'props',
      order: 30,
      draw: function (api) {
        api.rect('rgba(0,0,0,0.26)', 388, 30, 12, 2);
        api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 386, 16, 1);
      }
    },
    {
      id: 'fx',
      layer: 'effects',
      order: 40,
      draw: function (api, frame) {
        drawStepBeacons(api, frame);
        if (frame.clip === 'success') {
          drawGoldRing(api, frame);
        } else if (frame.clip === 'error') {
          drawError(api, frame);
        } else if (frame.clip === 'action') {
          drawToolSparks(api, frame);
        }
        if (frame.signals.phase === 'thinking') drawThinking(api, frame);
        if (frame.signals.phase === 'answer') drawScroll(api, frame);
        if (frame.signals.phase === 'waiting' && !frame.reduced) {
          api.rect(alpha('169,200,160', 0.10 + 0.05 * Math.sin(frame.now / 900)), 302, 24, 30, 1);
        }
      }
    },
    {
      id: 'fore',
      layer: 'foreground',
      order: 50,
      draw: drawForeground
    }
  ];

  theme.layout = { scene: 'wide', textSide: 'left' };
  return theme;
})();
PIXEL_THEMES.push(PIXEL_MYTH_THEME);
