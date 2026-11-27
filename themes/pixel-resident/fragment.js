// PIXEL-03 · Survival Protocol / pixel-resident
// A dark lab control bay: a survivor at a green CRT terminal, a card reader and
// a red wall beacon. All coordinates are the engine's 448×32 logical pixels.
const PIXEL_RESIDENT_THEME = (function () {
  const C = {
    bg: '#05080a',
    green: '#6dffa8',
    greenHi: '#c9ffdd',
    greenDim: 'rgba(109, 255, 168, 0.42)',
    greenFaint: 'rgba(109, 255, 168, 0.14)',
    amber: '#f0c060',
    amberDim: 'rgba(240, 192, 96, 0.55)',
    red: '#ff4b47',
    redHi: '#ffd0c8',
    redDim: 'rgba(255, 75, 71, 0.28)'
  };

  const STATION = { x: 318, y: 4, w: 96, h: 28 };
  const SCREEN = { x: 325, y: 10, w: 55, h: 12 };
  const PROP = { x: 400, y: 16 };
  const BEACON = { x: 437, y: 4 };
  const LED = { x: 410, y: 25 };

  // 3×5 pixel font, only the glyphs the terminal needs.
  const FONT = {
    S: ['111', '100', '111', '001', '111'],
    E: ['111', '100', '110', '100', '111'],
    R: ['110', '101', '110', '101', '101'],
    0: ['111', '101', '101', '101', '111'],
    1: ['010', '110', '010', '010', '111'],
    2: ['111', '001', '111', '100', '111'],
    3: ['111', '001', '111', '001', '111'],
    4: ['101', '101', '111', '001', '001'],
    5: ['111', '100', '111', '001', '111'],
    6: ['111', '100', '111', '101', '111'],
    7: ['111', '001', '001', '010', '010'],
    8: ['111', '101', '111', '101', '111'],
    9: ['111', '101', '111', '001', '111']
  };

  function drawText(api, text, x, y, color) {
    let cx = x;
    for (let i = 0; i < text.length; i += 1) {
      const glyph = FONT[text[i]];
      if (glyph) {
        for (let row = 0; row < 5; row += 1) {
          for (let col = 0; col < 3; col += 1) {
            if (glyph[row][col] === '1') api.rect(color, cx + col, y + row, 1, 1);
          }
        }
      }
      cx += 4;
    }
  }

  function phaseColor(phase) {
    if (phase === 'tools') return C.amber;
    if (phase === 'answer') return C.greenHi;
    if (phase === 'waiting') return 'rgba(109, 255, 168, 0.38)';
    if (phase === 'thinking') return 'rgba(109, 255, 168, 0.72)';
    return 'rgba(109, 255, 168, 0.32)';
  }

  function runningActivities(signals) {
    const list = Array.isArray(signals.activities) ? signals.activities : [];
    let count = 0;
    for (let i = 0; i < list.length; i += 1) {
      if (list[i] && list[i].status === 'running') count += 1;
    }
    return count;
  }

  function drawScreen(api, frame) {
    const now = frame.now;
    const signals = frame.signals;
    const clip = frame.clip;
    const reduced = !!frame.reduced;
    const waiting = signals.phase === 'waiting';
    const error = clip === 'error';
    const success = clip === 'success';
    const running = runningActivities(signals);

    api.rect('#031008', SCREEN.x, SCREEN.y, SCREEN.w, SCREEN.h);
    api.rect('rgba(5, 22, 12, 0.9)', SCREEN.x + 1, SCREEN.y + 6, SCREEN.w - 2, 4);
    api.rect('rgba(109, 255, 168, 0.10)', SCREEN.x + 1, SCREEN.y, SCREEN.w - 2, 1);

    if (error) {
      api.rect('rgba(255, 75, 71, 0.6)', SCREEN.x, SCREEN.y, SCREEN.w, 1);
      api.rect('rgba(255, 75, 71, 0.45)', SCREEN.x, SCREEN.y + SCREEN.h - 1, SCREEN.w, 1);
      api.rect('rgba(255, 75, 71, 0.30)', SCREEN.x, SCREEN.y, 1, SCREEN.h);
      api.rect('rgba(255, 75, 71, 0.30)', SCREEN.x + SCREEN.w - 1, SCREEN.y, 1, SCREEN.h);
      drawText(api, 'ERR', SCREEN.x + 4, SCREEN.y + 2, '#ff8a80');
      for (let i = 0; i < 20; i += 1) {
        const x = SCREEN.x + 2 + ((i * 17 + Math.floor(now / 40) * 7) % (SCREEN.w - 4));
        const y = SCREEN.y + 2 + ((i * 13 + Math.floor(now / 30) * 5) % (SCREEN.h - 4));
        api.rect(i % 3 === 0 ? 'rgba(255, 150, 140, 0.55)' : 'rgba(255, 75, 71, 0.28)', x, y, 1, 1);
      }
      if (!reduced) {
        const band = SCREEN.x + 2 + (Math.floor(now / 60) % (SCREEN.w - 4));
        api.rect('rgba(255, 210, 200, 0.16)', band, SCREEN.y + 1, 1, SCREEN.h - 2);
      }
      return;
    }

    const head = success ? '#d9ffe6' : waiting ? 'rgba(109, 255, 168, 0.40)' : '#9dffc2';
    const step = Math.max(0, Math.min(99, Number(signals.step) || 0));
    drawText(api, 'S' + String(step).padStart(2, '0'), SCREEN.x + 3, SCREEN.y + 1, head);

    const dash = waiting ? 'rgba(109, 255, 168, 0.20)' : 'rgba(109, 255, 168, 0.44)';
    api.rect(dash, SCREEN.x + 18, SCREEN.y + 1, 4, 1);
    api.rect(dash, SCREEN.x + 24, SCREEN.y + 1, 4, 1);
    api.rect(dash, SCREEN.x + 30, SCREEN.y + 1, 3, 1);
    const cursorOn = reduced ? true : Math.floor(now / 540) % 2 === 0;
    if (cursorOn) api.rect(head, SCREEN.x + 36, SCREEN.y + 1, 2, 3);

    const pc = phaseColor(signals.phase);
    api.rect(pc, SCREEN.x + 41, SCREEN.y + 1, 2, 2);
    api.rect(pc, SCREEN.x + 43, SCREEN.y + 2, 1, 1);

    if (running > 0 && !waiting) {
      const spin = reduced ? 0 : Math.floor(now / 120) % 6;
      const ring = [[0, 0], [1, 0], [2, 1], [1, 2], [0, 2], [0, 1]];
      const a = ring[spin];
      const b = ring[(spin + 1) % ring.length];
      api.rect(C.green, SCREEN.x + 47 + a[0], SCREEN.y + 1 + a[1], 1, 1);
      api.rect(C.greenDim, SCREEN.x + 47 + b[0], SCREEN.y + 1 + b[1], 1, 1);
    }

    // Real signal amplitude: output speed drives the waveform height.
    const energy = Math.max(0, Math.min(1, (Number(signals.animCps) || 0) / 42));
    const amp = 0.35 + energy * 1.65;
    const wave = waiting ? 0.15 : 0.35 + energy * 0.65;
    for (let x = 2; x <= 34; x += 1) {
      const waveY = Math.round(Math.sin(x * 0.62 + now / 130) * amp * 0.7);
      const zeroY = Math.round(Math.sin(x * 0.21 + now / 520) * amp * 0.25);
      const y = SCREEN.y + 9 - Math.max(-2, Math.min(2, waveY + zeroY));
      const bright = x % 5 === 0 ? C.green : C.greenDim;
      api.rect(bright, SCREEN.x + x, y, 1, 1);
    }
    api.rect('rgba(109, 255, 168, ' + (0.10 + wave * 0.10).toFixed(2) + ')', SCREEN.x + 2, SCREEN.y + 9, 33, 1);

    // Activity pips: real tool status, no synthetic percentage.
    const activities = Array.isArray(signals.activities) ? signals.activities : [];
    for (let i = 0; i < 4; i += 1) {
      const item = activities[i];
      const px = SCREEN.x + 38 + i * 4;
      if (!item) {
        api.rect('rgba(109, 255, 168, 0.12)', px, SCREEN.y + 10, 2, 1);
      } else if (item.status === 'failed') {
        api.rect(C.red, px, SCREEN.y + 10, 2, 1);
      } else if (item.status === 'running') {
        const pulse = reduced ? 0.8 : 0.55 + 0.45 * Math.abs(Math.sin(now / 240 + i));
        api.rect('rgba(109, 255, 168, ' + pulse.toFixed(2) + ')', px, SCREEN.y + 10, 2, 1);
      } else {
        api.rect('rgba(109, 255, 168, 0.32)', px, SCREEN.y + 10, 2, 1);
      }
    }

    if (success) {
      const p = reduced ? 1 : Math.min(1, frame.clipTime / 520);
      api.rect('rgba(109, 255, 168, ' + (0.10 * (1 - p)).toFixed(2) + ')', SCREEN.x + 1, SCREEN.y + 1, SCREEN.w - 2, SCREEN.h - 2);
      const check = [[22, 7], [23, 8], [24, 9], [25, 8], [26, 7], [27, 6], [28, 5]];
      for (let i = 0; i < check.length; i += 1) {
        api.rect(C.greenHi, SCREEN.x + check[i][0], SCREEN.y + check[i][1], 1, 1);
      }
      api.rect(C.green, SCREEN.x, SCREEN.y + SCREEN.h - 1, SCREEN.w, 1);
    }

    if (waiting) {
      api.rect('rgba(0, 0, 0, 0.16)', SCREEN.x + 1, SCREEN.y + 1, SCREEN.w - 2, SCREEN.h - 2);
      const dots = reduced ? 2 : Math.floor(now / 600) % 4;
      for (let i = 0; i < 3; i += 1) {
        if (i <= dots) api.rect('rgba(109, 255, 168, 0.45)', SCREEN.x + 40 + i * 3, SCREEN.y + 5, 1, 1);
      }
    }

    if (!reduced) {
      const scan = SCREEN.y + 1 + (Math.floor(now / 90) % (SCREEN.h - 2));
      api.rect('rgba(180, 255, 210, 0.05)', SCREEN.x + 1, scan, SCREEN.w - 2, 1);
    }
  }

  // Env layer state: the screen wipes only on a real step change.
  let lastStep = -1;
  let stepAt = 0;

  function drawEnvironment(api, frame) {
    const now = frame.now;
    const signals = frame.signals;
    const clip = frame.clip;
    const error = clip === 'error';
    const success = clip === 'success';
    const reduced = !!frame.reduced;

    if (!reduced) {
      if (lastStep < 0) lastStep = signals.step;
      else if (signals.step !== lastStep) {
        lastStep = signals.step;
        stepAt = now;
      }
    }

    // Station body first, then everything that lives on its screen / beacons.
    api.sprite('station', { frameWidth: 96, frameHeight: 28, columns: 1, row: 0 }, 0, STATION.x, STATION.y, 1);
    api.rect('rgba(0, 0, 0, 0.38)', STATION.x + 2, 31, 92, 1);
    drawScreen(api, frame);

    // CRT spill on the wall and floor; very low alpha so the text zone stays dark.
    api.rect('rgba(109, 255, 168, 0.04)', 326, 5, 56, 3);
    api.rect('rgba(109, 255, 168, 0.05)', 330, 30, 76, 2);
    for (let i = 0; i < 5; i += 1) {
      const gx = 334 + i * 14;
      api.rect('rgba(109, 255, 168, ' + (0.05 + (i % 2) * 0.04).toFixed(2) + ')', gx, 30, 6, 1);
    }

    // Card-slot and alarm-button glows on the station.
    if (success) {
      const p = reduced ? 1 : Math.min(1, frame.clipTime / 600);
      api.rect('rgba(109, 255, 168, ' + (0.55 * (1 - p * 0.5)).toFixed(2) + ')', 391, 9, 10, 1);
      api.rect('rgba(109, 255, 168, ' + (0.18 * (1 - p)).toFixed(2) + ')', 388, 9, 18, 5);
    }
    if (error) {
      const pulse = 0.55 + 0.45 * (reduced ? 0 : Math.abs(Math.sin(now / 110)));
      api.rect('rgba(255, 75, 71, ' + (0.45 * pulse).toFixed(2) + ')', 404, 8, 8, 1);
      api.rect('rgba(255, 75, 71, ' + (0.20 * pulse).toFixed(2) + ')', 402, 6, 12, 5);
    }

    // Beacon: dim red at rest, fast bright pulse on failure.
    if (error) {
      const p = reduced ? 1 : 0.5 + 0.5 * Math.sin(now / 90);
      api.rect('rgba(255, 75, 71, ' + (0.10 * p).toFixed(2) + ')', 426, 0, 22, 12);
      api.rect('rgba(255, 75, 71, ' + (0.25 + 0.2 * p).toFixed(2) + ')', 433, 2, 10, 5);
      api.rect(C.red, BEACON.x - 1, BEACON.y, 4, 2);
      api.rect(C.redHi, BEACON.x, BEACON.y, 2, 1);
      api.rect('rgba(255, 75, 71, 0.25)', 431, 1, 14, 1);
    } else {
      const rest = reduced ? 0.18 : 0.12 + 0.10 * (0.5 + 0.5 * Math.sin(now / 720));
      api.rect('rgba(255, 75, 71, ' + rest.toFixed(2) + ')', BEACON.x, BEACON.y, 2, 1);
    }

    // Reader LED: idle slow, running fast, success solid, failure red.
    const running = runningActivities(signals);
    const ledColor = error ? C.redHi : C.greenHi;
    let ledAlpha = 0.4;
    if (reduced) ledAlpha = 0.8;
    else if (success) ledAlpha = 1;
    else if (running > 0) ledAlpha = 0.45 + 0.55 * (Math.floor(now / 180) % 2);
    else if (clip === 'idle') ledAlpha = 0.3 + 0.4 * (Math.floor(now / 900) % 2);
    else ledAlpha = 0.75;
    const ledGlow = error
      ? 'rgba(255, 75, 71, ' + (0.08 + ledAlpha * 0.12).toFixed(2) + ')'
      : 'rgba(109, 255, 168, ' + (0.08 + ledAlpha * 0.12).toFixed(2) + ')';
    api.rect(ledGlow, LED.x - 1, LED.y - 1, 3, 3);
    api.rect(ledColor, LED.x, LED.y, 1, 1);

    // Ambient dust, right side only.
    if (!reduced) {
      for (let i = 0; i < 6; i += 1) {
        const dx = 304 + ((i * 37 + Math.floor(now / 110)) % 110);
        const dy = 5 + ((i * 7 + Math.floor(now / 700)) % 22);
        api.rect(i % 2 ? 'rgba(160, 255, 200, 0.10)' : 'rgba(240, 192, 96, 0.08)', dx, dy, 1, 1);
      }
    }

    // Step wipe on the glass (only while the 260ms window is open).
    if (!reduced && stepAt > 0 && now - stepAt >= 0 && now - stepAt < 260) {
      const p = (now - stepAt) / 260;
      const gx = SCREEN.x + 2 + Math.floor(p * (SCREEN.w - 4));
      api.rect('rgba(200, 255, 224, ' + (0.5 * (1 - p)).toFixed(2) + ')', gx, SCREEN.y + 1, 1, SCREEN.h - 2);
      for (let i = 0; i < 4; i += 1) {
        const gy = SCREEN.y + 2 + ((i * 5 + Math.floor(now / 40)) % (SCREEN.h - 4));
        api.rect('rgba(109, 255, 168, 0.32)', SCREEN.x + 4 + ((i * 11) % 40), gy, 2, 1);
      }
    }
  }

  function drawProps(api, frame) {
    const error = frame.clip === 'error';
    const success = frame.clip === 'success';
    api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, PROP.x, PROP.y, 1);
    api.rect('rgba(0, 0, 0, 0.30)', PROP.x + 1, 31, 13, 1);
    if (success) {
      api.rect('rgba(109, 255, 168, 0.55)', PROP.x + 4, 18, 8, 1);
      api.rect('rgba(109, 255, 168, 0.25)', PROP.x + 2, 17, 12, 3);
    }
    if (error) {
      api.rect('rgba(255, 75, 71, 0.5)', PROP.x + 5, 20, 6, 1);
    }
  }

  function drawEffects(api, frame) {
    const now = frame.now;
    const reduced = !!frame.reduced;
    const clip = frame.clip;
    if (clip === 'success') {
      const p = reduced ? 1 : Math.min(1, frame.clipTime / 650);
      for (let i = 0; i < 10; i += 1) {
        const angle = (i / 10) * Math.PI * 2;
        const radius = 3 + p * 8;
        api.rect(i % 2 ? C.green : C.greenHi,
          Math.round(396 + Math.cos(angle) * radius),
          Math.round(11 + Math.sin(angle) * radius * 0.45), 1, 1);
      }
      api.rect('rgba(109, 255, 168, ' + (0.20 * (1 - p)).toFixed(2) + ')', STATION.x, STATION.y, STATION.w, 1);
      api.rect('rgba(109, 255, 168, ' + (0.14 * (1 - p)).toFixed(2) + ')', STATION.x, STATION.y, 1, STATION.h);
      if (!reduced) {
        const sx = 330 + p * 80;
        api.rect('rgba(109, 255, 168, 0.22)', sx, 29, 1, 2);
      }
    } else if (clip === 'error') {
      const p = reduced ? 1 : Math.min(1, frame.clipTime / 700);
      const wash = reduced ? 0.07 : 0.10 * (1 - p * 0.45);
      api.rect('rgba(255, 60, 54, ' + wash.toFixed(3) + ')', 300, 0, 148, 32);
      api.rect('rgba(255, 75, 71, ' + (0.30 * (1 - p)).toFixed(2) + ')', 300, 0, 148, 1);
      api.rect('rgba(255, 75, 71, ' + (0.30 * (1 - p)).toFixed(2) + ')', 300, 31, 148, 1);
      if (!reduced) {
        for (let i = 0; i < 7; i += 1) {
          const angle = (i / 7) * Math.PI * 2 + now / 300;
          const radius = 6 + 9 * Math.abs(Math.sin(now / 240 + i));
          api.rect(i % 2 ? C.red : 'rgba(255, 190, 170, 0.72)',
            Math.round(396 + Math.cos(angle) * radius),
            Math.round(11 + Math.sin(angle) * radius * 0.32), 1, 1);
        }
      }
    } else if (clip === 'action') {
      if (!reduced) {
        for (let i = 0; i < 4; i += 1) {
          const t = ((frame.clipTime / 260) + i * 0.22) % 1;
          const x = 320 + t * 20;
          const y = 12 + Math.sin(t * 7 + i) * (1.4 + i * 0.35);
          api.rect(i % 2 ? C.green : C.amberDim, Math.round(x), Math.round(y), 1, 1);
        }
        api.rect('rgba(109, 255, 168, ' + (0.20 + 0.16 * Math.sin(now / 130)).toFixed(2) + ')', 322, 11, 3, 1);
      }
    }
    if (frame.signals.phase === 'waiting' && !reduced) {
      const a = 0.03 + 0.02 * (0.5 + 0.5 * Math.sin(now / 900));
      api.rect('rgba(0, 0, 0, ' + a.toFixed(3) + ')', 300, 0, 148, 32);
    }
  }

  function drawForeground(api) {
    const view = api.view();
    for (let y = 1; y < view.logicalHeight; y += 2) {
      api.rect('rgba(0, 0, 0, 0.045)', 0, y, view.logicalWidth, 1);
    }
    api.rect('rgba(0, 0, 0, 0.30)', 0, 0, 4, view.logicalHeight);
    api.rect('rgba(0, 0, 0, 0.30)', view.logicalWidth - 4, 0, 4, view.logicalHeight);
    api.rect('rgba(0, 0, 0, 0.22)', 0, view.logicalHeight - 1, view.logicalWidth, 1);
    // A pair of foreground cables at the far right; they stay clear of the screen.
    api.rect('rgba(0, 0, 0, 0.55)', 442, 22, 1, 9);
    api.rect('rgba(62, 74, 66, 0.55)', 443, 23, 1, 8);
    api.rect('rgba(0, 0, 0, 0.50)', 445, 25, 1, 6);
  }

  const theme = definePixelTheme({
    id: 'pixel-resident',
    name: 'Survival Protocol',
    kind: 'resident',
    colors: {
      bg: C.bg,
      accent: C.green,
      warm: C.amber,
      dim: '#1c3a2b'
    },
    assets: {
      bg: PIXEL_RESIDENT_ART.bg,
      char: PIXEL_RESIDENT_ART.char,
      prop: PIXEL_RESIDENT_ART.prop,
      station: PIXEL_RESIDENT_ART.station
    }
  });

  theme.scene.characterX = 298;
  theme.layout = { scene: 'wide', textSide: 'left' };
  theme.scene.layers = [
    pixelBackgroundLayer('bg', theme.colors.bg),
    { id: 'resident-environment', layer: 'environment', order: 10, draw: drawEnvironment },
    pixelActorLayer(),
    { id: 'resident-props', layer: 'props', order: 30, draw: drawProps },
    { id: 'resident-effects', layer: 'effects', order: 40, draw: drawEffects },
    { id: 'resident-foreground', layer: 'foreground', order: 50, draw: drawForeground }
  ];
  return theme;
})();

PIXEL_THEMES.push(PIXEL_RESIDENT_THEME);
