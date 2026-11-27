const PIXEL_AVENGERS_THEME = (function () {
  const COLORS = {
    bg: '#040a12',
    panel: '#0a1a28',
    line: '#1d465f',
    cyan: '#5ce1ff',
    soft: '#2a8fb0',
    ice: '#b9f3ff',
    amber: '#ffb347',
    red: '#ff4b47',
    redSoft: '#7d1f24'
  };
  const SCREEN = { x0: 304, x1: 412, y0: 4, y1: 13 };
  const NODES = [[316, 10], [344, 8], [372, 9], [382, 10]];
  // Character motion comes from the shared PIXEL_CLIPS only:
  // 'idle', 'action', 'success' and 'error'. There is no local animation loop.

  function rgba(r, g, b, a) {
    return 'rgba(' + r + ',' + g + ',' + b + ',' + a.toFixed(3) + ')';
  }

  function failAlpha(frame) {
    const t = frame.signals.lastFailAt;
    if (!t) return 0;
    const age = frame.now - t;
    if (age < 0) return 0;
    if (age < 4200) return 1;
    if (age < 5800) return 1 - (age - 4200) / 1600;
    return 0;
  }

  function runningCount(signals) {
    const list = signals.activities || [];
    let n = 0;
    for (let i = 0; i < list.length; i += 1) {
      if (list[i] && list[i].status === 'running') n += 1;
    }
    return n;
  }

  function drawRing(api, cx, cy, radius, color, squash) {
    for (let i = 0; i < 10; i += 1) {
      const a = (i / 10) * Math.PI * 2;
      api.rect(color, cx + Math.cos(a) * radius, cy + Math.sin(a) * radius * (squash || 0.6), 1, 1);
    }
  }

  const background = {
    id: 'avengers-room',
    layer: 'background',
    order: 0,
    draw: function (api) {
      const view = api.view();
      api.rect(COLORS.bg, 0, 0, view.logicalWidth, view.logicalHeight);
      api.sprite('bg', { frameWidth: 448, frameHeight: 32, columns: 1, row: 0 }, 0, 0, 0, 1);
    }
  };

  const environment = {
    id: 'avengers-ambient',
    layer: 'environment',
    order: 10,
    draw: function (api, frame) {
      const now = frame.now;
      const reduced = frame.reduced;
      const phase = frame.signals.phase;
      const pulse = reduced ? 0.5 : 0.5 + 0.5 * Math.sin(now / 620);

      // reactor breathes; the glow is kept faint so the core art stays crisp
      api.rect(rgba(52, 178, 212, 0.04 + 0.035 * pulse), 423, 10, 16, 16);
      api.rect(rgba(120, 232, 250, 0.05 + 0.05 * pulse), 426, 10, 10, 16);
      api.rect(rgba(80, 210, 235, 0.10 + 0.08 * pulse), 416, 30, 28, 1);

      // slow diagnostic sweep across the tactical wall
      if (!reduced) {
        const sx = SCREEN.x0 + ((now / 95) % (SCREEN.x1 - SCREEN.x0));
        api.rect(rgba(120, 230, 255, 0.07), sx, SCREEN.y0, 1, SCREEN.y1 - SCREEN.y0);
      }

      // desk under-light
      api.rect(rgba(70, 200, 230, 0.08 + 0.05 * pulse), 320, 29, 66, 1);

      // holographic projector ring around the floating task map
      if (!reduced) {
        const a = now / 1200;
        for (let i = 0; i < 4; i += 1) {
          const ang = a + i * (Math.PI / 2);
          api.rect(rgba(120, 232, 250, 0.35), 393 + Math.cos(ang) * 6,
            22 + Math.sin(ang) * 3, 1, 1);
        }
      }

      // beacon: amber on watch, red only while the alarm is latched
      const beat = reduced ? 0.7 : Math.sin(now / 480) > 0 ? 0.95 : 0.16;
      if (failAlpha(frame) > 0) {
        api.rect(rgba(255, 72, 60, 0.55 + 0.4 * beat), 429, 2, 3, 2);
      } else {
        api.rect(rgba(255, 179, 71, 0.20 + 0.16 * beat), 429, 2, 3, 2);
      }

      if (phase === 'waiting') {
        // standby: the wall dims and a single radar ring idles over the map
        api.rect(rgba(4, 12, 22, 0.22), SCREEN.x0, SCREEN.y0, SCREEN.x1 - SCREEN.x0,
          SCREEN.y1 - SCREEN.y0);
        if (!reduced) {
          const p = (now % 2600) / 2600;
          drawRing(api, 358, 9, 2 + p * 11, rgba(92, 225, 255, 0.32 * (1 - p)), 0.55);
        }
        api.rect(rgba(150, 240, 255, 0.45), 358, 9, 1, 1);
      }
    }
  };

  const character = {
    id: 'avengers-commander',
    layer: 'character',
    order: 20,
    draw: function (api, frame) {
      const alert = failAlpha(frame);
      api.rect('rgba(0,0,0,0.30)', 298, 29, 22, 3);
      if (alert > 0) {
        api.rect(rgba(255, 58, 48, 0.10 * alert), 299, 2, 19, 26);
      }
      api.sprite('char', frame.animation, frame.frame, 298, 0, 1);
    }
  };

  const props = {
    id: 'avengers-holo-table',
    layer: 'props',
    order: 30,
    draw: function (api, frame) {
      const reduced = frame.reduced;
      api.rect('rgba(70,200,230,0.10)', 387, 24, 14, 4);
      api.rect('rgba(80,220,245,0.22)', 393, 25, 1, 3);
      api.sprite('prop', { frameWidth: 16, frameHeight: 16, columns: 1, row: 0 }, 0, 386, 16, 1);
      if (!reduced) {
        const t = frame.now / 560;
        api.rect('rgba(160,242,255,0.55)', 394 + Math.round(Math.sin(t) * 3),
          19 + Math.round(Math.cos(t) * 2), 1, 1);
      }
    }
  };

  const effects = {
    id: 'avengers-tactical-fx',
    layer: 'effects',
    order: 40,
    draw: function (api, frame) {
      const now = frame.now;
      const signals = frame.signals;
      const phase = signals.phase;
      const reduced = frame.reduced;
      const alert = failAlpha(frame);
      const step = Math.max(0, Math.min(4, signals.step || 0));
      const running = runningCount(signals);

      // ---- thinking: the wall analyses the map line by line
      if (phase === 'thinking' && !reduced) {
        const t = (now % 1500) / 1500;
        const y = SCREEN.y0 + t * (SCREEN.y1 - SCREEN.y0);
        api.rect(rgba(110, 230, 255, 0.08), SCREEN.x0, y - 2, 108, 1);
        api.rect(rgba(140, 240, 255, 0.20), SCREEN.x0, y, 108, 1);
        api.rect(rgba(220, 255, 255, 0.8), SCREEN.x0 + 22 + Math.sin(now / 300) * 30, y, 1, 1);
        api.rect(rgba(92, 225, 255, 0.22), SCREEN.x0, SCREEN.y0, 1, 9);
        api.rect(rgba(92, 225, 255, 0.22), SCREEN.x1, SCREEN.y0, 1, 9);
      }

      // ---- step progress: desk pips + mission nodes light with real step count
      for (let i = 0; i < 4; i += 1) {
        const on = i < step;
        let a = on ? 0.85 : 0.22;
        if (on && i === step - 1 && !reduced) a = 0.55 + 0.4 * Math.sin(now / 180);
        api.rect(rgba(92, 225, 255, a), 330 + i * 12, 22, 4, 1);
      }
      for (let i = 0; i < step; i += 1) {
        const n = NODES[i];
        api.rect(rgba(92, 225, 255, 0.26), n[0] - 2, n[1] - 1, 5, 3);
        api.rect(rgba(185, 243, 255, 0.9), n[0], n[1], 1, 1);
      }

      // ---- tool work: a data link from the commander to the wall
      if (running > 0 && !reduced) {
        const n = NODES[1];
        const ax = 321;
        const ay = 12;
        const len = n[0] - ax;
        for (let i = 0; i < len; i += 3) {
          const t = i / len;
          api.rect(rgba(92, 225, 255, 0.16), ax + i, Math.round(ay + (n[1] - ay) * t), 1, 1);
        }
        const p = (now % 700) / 700;
        api.rect(rgba(210, 250, 255, 0.9), ax + len * p,
          Math.round(ay + (n[1] - ay) * p), 1, 1);
        const rad = 2 + ((now % 900) / 900) * 4;
        drawRing(api, n[0], n[1], rad, rgba(92, 225, 255, 0.45), 0.6);
      }

      // ---- any tool finishing: a small confirmation ripple at the right node
      const doneAge = signals.lastDoneAt ? now - signals.lastDoneAt : -1;
      if (doneAge >= 0 && doneAge < 900 && !reduced) {
        const p = doneAge / 900;
        drawRing(api, 382, 10, 2 + p * 7, rgba(160, 250, 230, 0.55 * (1 - p)), 0.6);
      }

      // ---- answer: the briefing writes itself along the desk
      if (phase === 'answer') {
        const x = 320 + ((now / 14) % 66);
        api.rect(rgba(140, 238, 255, 0.55), x, 29, 12, 1);
        api.rect(rgba(92, 225, 255, 0.35), 334, 25, 19, 1);
        if (!reduced) {
          const b = 0.45 + 0.35 * Math.sin(now / 240);
          api.rect(rgba(92, 225, 255, b), 333, 25, 1, 3);
          api.rect(rgba(92, 225, 255, b), 353, 25, 1, 3);
        }
      }

      // ---- a tool finished: confirm on the wall without faking progress
      if (frame.clip === 'success') {
        const p = reduced ? 0.6 : Math.min(1, frame.clipTime / 620);
        const sx = SCREEN.x0 + p * (SCREEN.x1 - SCREEN.x0);
        api.rect(rgba(190, 255, 240, 0.22), sx - 6, SCREEN.y0, 12, 9);
        api.rect(rgba(240, 255, 255, 0.72), sx, SCREEN.y0, 1, 9);
      }

      // ---- error: a hard red mark on the failing node
      if (frame.clip === 'error') {
        const p = reduced ? 1 : Math.min(1, frame.clipTime / 700);
        api.rect(rgba(255, 60, 50, 0.14 * (1 - p)), 0, 0, 448, 32);
        const n = NODES[3];
        const s = 2 + Math.round(p * 3);
        api.rect('rgba(255,74,64,0.95)', n[0] - s, n[1], 2, 1);
        api.rect('rgba(255,74,64,0.95)', n[0] + s, n[1], 2, 1);
        api.rect('rgba(255,74,64,0.95)', n[0], n[1] - s, 1, 2);
        api.rect('rgba(255,74,64,0.95)', n[0], n[1] + s, 1, 2);
      }

      // ---- sustained alarm: unmistakably red for ~5 seconds
      if (alert > 0) {
        const pulse = reduced ? 0.75 : 0.55 + 0.45 * Math.sin(now / 170);
        api.rect(rgba(255, 38, 32, 0.06 * alert), 0, 0, 448, 32);
        api.rect(rgba(255, 58, 48, 0.70 * alert * pulse), 0, 0, 448, 2);
        api.rect(rgba(255, 58, 48, 0.45 * alert * pulse), 0, 30, 448, 2);
        api.rect(rgba(255, 64, 54, 0.8 * alert), SCREEN.x0 - 1, SCREEN.y0 - 1, 110, 1);
        api.rect(rgba(255, 64, 54, 0.8 * alert), SCREEN.x0 - 1, SCREEN.y1 + 1, 110, 1);
        api.rect(rgba(255, 64, 54, 0.8 * alert), SCREEN.x0 - 1, SCREEN.y0 - 1, 1, 11);
        api.rect(rgba(255, 64, 54, 0.8 * alert), SCREEN.x1, SCREEN.y0 - 1, 1, 11);
        const n = NODES[3];
        const s = 3 + Math.round(pulse * 2);
        api.rect('rgba(255,90,70,0.95)', n[0] - s, n[1] - s, 1, 1);
        api.rect('rgba(255,90,70,0.95)', n[0] + s, n[1] - s, 1, 1);
        api.rect('rgba(255,90,70,0.95)', n[0] - s, n[1] + s, 1, 1);
        api.rect('rgba(255,90,70,0.95)', n[0] + s, n[1] + s, 1, 1);
        api.rect(rgba(255, 40, 34, 0.16 * alert), 414, 8, 34, 21);
        api.rect(rgba(255, 86, 66, 0.9 * alert * pulse), 428, 1, 5, 3);
        api.rect(rgba(255, 60, 50, 0.6 * alert), 0, 15, 4, 1);
        api.rect(rgba(255, 60, 50, 0.6 * alert), 444, 15, 4, 1);
      }
    }
  };

  const foreground = {
    id: 'avengers-frame',
    layer: 'foreground',
    order: 50,
    draw: function (api) {
      for (let y = 1; y < 32; y += 2) {
        api.rect('rgba(0,0,0,0.06)', 0, y, 448, 1);
      }
      api.rect('rgba(0,0,0,0.32)', 0, 0, 448, 1);
      api.rect('rgba(0,0,0,0.32)', 0, 31, 448, 1);
      api.rect('rgba(92,225,255,0.10)', 0, 1, 3, 1);
      api.rect('rgba(92,225,255,0.10)', 445, 1, 3, 1);
    }
  };

  const theme = definePixelTheme({
    id: 'pixel-avengers',
    name: 'Avengers Command',
    kind: 'room',
    colors: COLORS,
    assets: {
      bg: PIXEL_AVENGERS_ART.bg,
      char: PIXEL_AVENGERS_ART.char,
      prop: PIXEL_AVENGERS_ART.prop
    }
  });
  theme.scene.characterX = 298;
  theme.layout = { scene: 'wide', textSide: 'left' };
  theme.scene.layers = [background, environment, character, props, effects, foreground];
  return theme;
})();
PIXEL_THEMES.push(PIXEL_AVENGERS_THEME);
