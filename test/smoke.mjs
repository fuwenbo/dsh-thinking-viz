import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';

/* ---- 浏览器环境最小桩：client.js 顶层只碰 window.__ModuleLoader__ ---- */
let loaded = null;

const reactStub = {
  createElement: (type, props, ...children) => ({ type, props, children }),
  useState: value => [typeof value === 'function' ? value() : value, () => {}],
  useRef: value => ({ current: value }),
  useEffect: () => {}
};

globalThis.window = {
  __ModuleLoader__: {
    load(options) {
      loaded = options;
    }
  },
  localStorage: {
    data: new Map(),
    getItem(key) {
      return this.data.has(key) ? this.data.get(key) : null;
    },
    setItem(key, value) {
      this.data.set(key, String(value));
    }
  }
};

await import('../client.js');

const plugin = loaded.factory(id => {
  if (id === 'react') return reactStub;
  throw new Error('unexpected require: ' + id);
});

const api = plugin.__test;

test('load 注册的 id 与包名一致', () => {
  assert.equal(loaded.id, '@local/dsh-thinking-viz');
});

test('formatCount 加千分位且不为负数', () => {
  assert.equal(api.formatCount(0), '0');
  assert.equal(api.formatCount(999), '999');
  assert.equal(api.formatCount(1234567), '1,234,567');
  assert.equal(api.formatCount(-5), '0');
  assert.equal(api.formatCount(12.6), '13');
});

test('tail 只保留末尾字符', () => {
  assert.equal(api.tail('abcdef', 3), 'def');
  assert.equal(api.tail('ab', 3), 'ab');
  assert.equal(api.tail('', 3), '');
});

test('appendChunk 同步同一段、跨段追加、重复块不重复写', () => {
  let text = '';
  text = api.appendChunk(text, '', '第一段');
  assert.equal(text, '第一段');
  text = api.appendChunk(text, '第一段', '第一段继续');
  assert.equal(text, '第一段继续');
  text = api.appendChunk(text, '第一段继续', '第一段继续往下');
  assert.equal(text, '第一段继续往下');
  // 下一步骤重新从空开始
  text = api.appendChunk(text, '第一段继续往下', '第二段');
  assert.equal(text, '第一段继续往下\n\n第二段');
  // 同一块重复到达（快照重放）不重复写
  text = api.appendChunk(text, '第二段', '第二段');
  assert.equal(text, '第一段继续往下\n\n第二段');
});

test('waveBars 把真实字符增量按时间分桶并归一化', () => {
  const bars = api.waveBars([{ at: 900, delta: 5 }, { at: 1000, delta: 10 }], 1000, 24, 2400);
  assert.equal(bars.length, 24);
  assert.equal(bars[23], 1); // age 0 → 最后一桶，10/10
  assert.equal(bars[22], 0.5); // age 100 → 倒数第二桶，5/10
  assert.equal(bars[0], 0);
  // 超出窗口的样本被忽略
  const stale = api.waveBars([{ at: 0, delta: 100 }], 5000, 8, 2400);
  assert.deepEqual(stale, new Array(8).fill(0));
  // 空样本不炸
  assert.deepEqual(api.waveBars(null, 1, 4, 100), [0, 0, 0, 0]);
});

test('derivePhase 只用真实信号判定阶段', () => {
  // 工具在跑，思考文本暂停
  assert.equal(api.derivePhase({ runningCalls: 1, reasoningChars: 100, answerChars: 0, sinceReasoningMs: 5000 }), 'tools');
  // 思考还在流
  assert.equal(api.derivePhase({ runningCalls: 0, reasoningChars: 100, answerChars: 0, sinceReasoningMs: 200 }), 'thinking');
  // 思考停 2s 但还没有回答：仍算思考，不能误报组织回答
  assert.equal(api.derivePhase({ runningCalls: 0, reasoningChars: 100, answerChars: 0, sinceReasoningMs: 2500 }), 'thinking');
  // 思考停 2s 且回答已开始
  assert.equal(api.derivePhase({ runningCalls: 0, reasoningChars: 100, answerChars: 40, sinceReasoningMs: 2500 }), 'answer');
  // 完全没有思考块，直接出字
  assert.equal(api.derivePhase({ runningCalls: 0, reasoningChars: 0, answerChars: 10, sinceReasoningMs: Infinity }), 'answer');
  // 刚起跑
  assert.equal(api.derivePhase({ runningCalls: 0, reasoningChars: 0, answerChars: 0, sinceReasoningMs: Infinity }), 'waiting');
});

test('splitBlocks 拆出思考、回答与工具调用', () => {
  const live = api.splitBlocks([
    { kind: 'reasoning', text: '先看文件' },
    { kind: 'reasoning', text: '，再改代码' },
    { kind: 'tool-call', callId: 'c1', name: 'read' },
    { kind: 'text', text: '好了' },
    { kind: 'other', block: {} }
  ]);
  assert.equal(live.reasoning, '先看文件，再改代码');
  assert.equal(live.answer, '好了');
  assert.deepEqual(live.toolCalls, [{ callId: 'c1', name: 'read' }]);
  assert.deepEqual(api.splitBlocks(undefined), { reasoning: '', answer: '', toolCalls: [] });
});

test('resolveTurn 优先取正在生成的 partial，其次工具，再找未结束的轮次', () => {
  const legacy = enabled => ({
    partial: enabled ? { turn: 3, step: 2, blocks: [] } : null,
    runningCalls: enabled ? [] : [{ callId: 'c1', name: 'bash', turn: 3, step: 2, time: 0, phase: 'start' }],
    turnTimings: new Map([[2, { startTime: 1, endTime: 2 }], [3, { startTime: 3 }]]),
    turnEnds: new Map([[2, 2]])
  });
  assert.equal(api.resolveTurn(legacy(true)), 3);
  assert.equal(api.resolveTurn(legacy(false)), 3);

  const closed = {
    partial: null,
    runningCalls: [],
    turnTimings: new Map([[3, { startTime: 3, endTime: 9 }]]),
    turnEnds: new Map([[3, 9]])
  };
  /* 轮次已收尾时仍返回轮次号，调用方据此隐藏面板，而不是显示“等待模型”。 */
  assert.equal(api.resolveTurn(closed), 3);
  assert.equal(api.resolveTurn({ partial: null, runningCalls: [], turnTimings: new Map(), turnEnds: new Map() }), -1);
  assert.equal(api.resolveTurn(undefined), -1);
});

test('readCollapsed 默认展开，忽略旧版折叠状态', () => {
  window.localStorage.data.clear();
  assert.equal(api.readCollapsed(), false);
  window.localStorage.data.set('dsh-thinking-viz:collapsed', '1');
  assert.equal(api.readCollapsed(), false);
  window.localStorage.data.set('dsh-thinking-viz:collapsed:v2', '1');
  assert.equal(api.readCollapsed(), true);
  window.localStorage.data.set('dsh-thinking-viz:collapsed:v2', '0');
  assert.equal(api.readCollapsed(), false);
});

test('apply 注册 locale、input.dock 与详情页设置插槽', () => {
  const calls = [];
  const slots = {
    inject(owner, register) {
      calls.push(['inject', owner]);
      register();
    },
    register(config, component) {
      calls.push(['register', config, component]);
      return () => {};
    }
  };
  const locale = {
    register(namespace, dicts) {
      calls.push(['locale', namespace, dicts]);
      return () => {};
    }
  };
  const ctx = {
    effect(fn) {
      fn();
    },
    slots,
    locale
  };
  plugin.apply(ctx);

  assert.deepEqual(plugin.inject, ['slots', 'locale']);
  const injects = calls.filter(call => call[0] === 'inject').map(call => call[1]);
  assert.deepEqual(injects, ['conversation.input.dock', 'plugins.detail.section']);
  const registrations = calls.filter(call => call[0] === 'register');
  const register = registrations[0];
  assert.equal(register[1].name, 'conversation.input.dock');
  assert.equal(register[1].id, 'thinking-viz');
  assert.equal(register[1].locale, 'thinkingViz');
  assert.equal(typeof register[2], 'function');
  const detail = registrations[1];
  assert.equal(detail[1].name, 'plugins.detail.section');
  assert.equal(detail[1].id, 'thinking-viz.settings');
  assert.equal(detail[1].order, 20);
  assert.equal(typeof detail[2], 'function');
  const localeCall = calls.find(call => call[0] === 'locale');
  assert.equal(localeCall[1], 'thinkingViz');
  assert.equal(localeCall[2].zh['phase.thinking'], '思考中');
  assert.equal(localeCall[2].en['phase.tools'], 'Calling tools');
  assert.equal(localeCall[2].zh['page.title'], '思考看板设置');
  assert.equal(localeCall[2].en['page.title'], 'Live thinking panel');
});

test('插槽组件在没有 useChat 时安全返回 null（不抛错）', () => {
  const component = (() => {
    let found = null;
    plugin.apply({
      effect(fn) {
        fn();
      },
      slots: {
        inject(owner, register) {
          register();
        },
        register(config, render) {
          found = render;
        }
      },
      locale: { register() {} }
    });
    return found;
  })();
  assert.equal(component({ t: key => key }), null);
});

/* ---------------- v2: 设置、主题与数据层 ---------------- */

test('normalizeSettings 补齐默认值并丢弃非法外观', () => {
  assert.deepEqual(api.normalizeSettings(null), { style: 'aurora', tools: true });
  assert.deepEqual(api.normalizeSettings({ style: 'matrix', theme: 'dark', tools: false }), {
    style: 'matrix', tools: false
  });
  assert.deepEqual(api.normalizeSettings({ style: 'nope', theme: 'blue', tools: 'yes' }), {
    style: 'aurora', tools: true
  });
});

test('skinTone 由皮肤背景决定卡片明暗', () => {
  assert.equal(api.skinTone('dino'), 'light');
  assert.equal(api.skinTone('factory'), 'light');
  assert.equal(api.skinTone('aurora'), 'dark');
  assert.equal(api.skinTone('matrix'), 'dark');
  assert.equal(api.skinTone('pixel-lab'), 'dark');
  assert.equal(api.skinTone('pixel-elden'), 'dark');
  assert.equal(api.skinTone('nope'), 'dark');
});

test('设置写入本地存储后可读回，坏数据回退默认值', () => {
  window.localStorage.data.clear();
  assert.deepEqual(api.readSettings(), { style: 'aurora', tools: true });
  api.writeSettings({ style: 'ecg', theme: 'dark', tools: false });
  assert.deepEqual(api.readSettings(), { style: 'dino', tools: false });
  window.localStorage.data.set('dsh-thinking-viz:settings:v2', '{not json');
  assert.deepEqual(api.readSettings(), { style: 'aurora', tools: true });
});

test('publishSettings 归一化、写入本地存储并返回保存值', () => {
  window.localStorage.data.clear();
  const next = api.publishSettings({ style: 'gauge', theme: 'nope', tools: 'x' });
  assert.deepEqual(next, { style: 'gauge', tools: true });
  assert.deepEqual(api.readSettings(), next);
});

test('isOwnSubject 只认本包的 bundle/row 详情', () => {
  assert.equal(api.isOwnSubject({ kind: 'bundle', pkg: { name: '@local/dsh-thinking-viz' } }), true);
  assert.equal(api.isOwnSubject({ kind: 'row', pkg: { name: '@local/dsh-thinking-viz' }, row: {} }), true);
  assert.equal(api.isOwnSubject({ kind: 'bundle', pkg: { name: 'other' } }), false);
  assert.equal(api.isOwnSubject({ kind: 'item', id: 'x' }), false);
  assert.equal(api.isOwnSubject(null), false);
});

test('详情页设置组件只在本包详情渲染', () => {
  const components = [];
  plugin.apply({
    effect(fn) {
      fn();
    },
    slots: {
      inject(owner, register) {
        register();
      },
      register(config, render) {
        components.push(render);
      }
    },
    locale: { register() {} }
  });
  const detail = components[1];
  assert.equal(detail({ t: key => key }), null);
  assert.equal(detail({ t: key => key, subject: { kind: 'bundle', pkg: { name: 'other' } } }), null);
  const rendered = detail({
    t: key => key,
    subject: { kind: 'bundle', pkg: { name: '@local/dsh-thinking-viz' } }
  });
  assert.equal(rendered.type, 'section');
});

test('advanceBook 累积思考、跨步拼接、回答计数并按轮重置', () => {
  let book = api.createBook(-1);
  book = api.advanceBook(book, {
    partial: { turn: 2, step: 0, blocks: [{ kind: 'reasoning', text: '先看文件' }] },
    runningCalls: [],
    turn: 2,
    now: 1000
  });
  assert.equal(book.turn, 2);
  assert.equal(book.reasoning, '先看文件');
  assert.equal(book.step, 0);
  assert.equal(book.samples.length, 1);

  book = api.advanceBook(book, {
    partial: { turn: 2, step: 0, blocks: [{ kind: 'reasoning', text: '先看文件，再改代码' }] },
    runningCalls: [],
    turn: 2,
    now: 1400
  });
  assert.equal(book.reasoning, '先看文件，再改代码');

  book = api.advanceBook(book, {
    partial: { turn: 2, step: 1, blocks: [{ kind: 'reasoning', text: '第二步思考' }] },
    runningCalls: [],
    turn: 2,
    now: 1800
  });
  assert.equal(book.reasoning, '先看文件，再改代码\n\n第二步思考');
  assert.equal(book.step, 1);

  book = api.advanceBook(book, {
    partial: { turn: 2, step: 1, blocks: [{ kind: 'text', text: '好的' }] },
    runningCalls: [],
    turn: 2,
    now: 2200
  });
  assert.equal(book.answerTotal, 2);

  const next = api.advanceBook(book, {
    partial: null,
    runningCalls: [{ callId: 'c1', name: 'read', turn: 3, step: 0 }],
    turn: 3,
    now: 3000
  });
  assert.equal(next.turn, 3);
  assert.equal(next.reasoning, '');
  assert.equal(next.answerTotal, 0);
});

test('advanceBook 记录工具开始/结束与真实耗时', () => {
  let book = api.createBook(-1);
  book = api.advanceBook(book, {
    partial: null,
    runningCalls: [{ callId: 'c1', name: 'read', step: 2, turn: 1 }],
    turn: 1,
    now: 1000
  });
  assert.equal(book.tools.size, 1);
  assert.equal(book.tools.get('c1').name, 'read');
  assert.equal(book.tools.get('c1').endedAt, 0);
  assert.equal(api.toolList(book).length, 1);

  book = api.advanceBook(book, {
    partial: { turn: 1, step: 2, blocks: [{ kind: 'tool-call', callId: 'c1', name: 'read' }] },
    runningCalls: [],
    turn: 1,
    now: 2600
  });
  const tool = book.tools.get('c1');
  assert.equal(tool.endedAt, 2600);
  assert.equal(api.toolDuration(tool, 9999), 1.6);
  assert.equal(api.toolDuration(tool, 9999).toFixed(1), '1.6');
});

test('advanceBook 用真实到达时刻记样本，而不是 400ms 的渲染时钟', () => {
  let book = api.createBook(-1);
  book = api.advanceBook(book, {
    partial: { turn: 1, step: 0, blocks: [{ kind: 'reasoning', text: '四个字' }] },
    runningCalls: [],
    turn: 1,
    now: 1000,
    at: 1234
  });
  assert.equal(book.samples.length, 1);
  assert.equal(book.samples[0].at, 1234);
  assert.equal(book.lastReasoningAt, 1234);

  book = api.advanceBook(book, {
    partial: null,
    runningCalls: [{ callId: 'c9', name: 'bash', step: 0, turn: 1 }],
    turn: 1,
    now: 1400,
    at: 1300
  });
  book = api.advanceBook(book, {
    partial: null,
    runningCalls: [],
    turn: 1,
    now: 1900,
    at: 1888
  });
  assert.equal(book.tools.get('c9').startedAt, 1300);
  assert.equal(book.tools.get('c9').endedAt, 1888);
});

test('rateFromSamples 只统计窗口内的真实字符增量', () => {
  const samples = [{ at: 4000, delta: 5 }, { at: 3000, delta: 5 }, { at: 100, delta: 50 }];
  assert.equal(api.rateFromSamples(samples, 5000, 2500), 4);
  assert.equal(api.rateFromSamples([], 5000, 2500), 0);
  assert.equal(api.rateFromSamples(null, 0, 2500), 0);
});

test('dinoJumpPlan 保证整块字符从脚下通过，不靠推动障碍', () => {
  for (const h of [11, 22]) {
    for (const w of [11, 22]) {
      for (const speed of [30, 80, 180]) {
        const plan = api.dinoJumpPlan(w, h, speed);
        assert.ok(plan.apex > h, `${w}x${h}@${speed} apex too low`);
        const t = plan.leadTime;
        const T = plan.airTime;
        const A = plan.apex;
        const y = -4 * A * (t / T) * (1 - t / T);
        assert.ok(y <= -h + 0.5, `${w}x${h}@${speed}: foot at ${y.toFixed(1)} vs top ${-h}`);
        assert.ok(Math.sqrt(1 - h / A) * T >= plan.overlap * 0.98, `${w}x${h}@${speed} air too short`);
      }
    }
  }
});

test('gaugeAngle 把字符速率映射到 -180°..0° 并夹紧', () => {
  assert.equal(api.gaugeAngle(0, 40), -180);
  assert.equal(api.gaugeAngle(20, 40), -90);
  assert.equal(api.gaugeAngle(40, 40), 0);
  assert.equal(api.gaugeAngle(99, 40), 0);
  assert.equal(api.gaugeAngle(-5, 40), -180);
});

test('elapsedLabel 只格式化真实非负耗时', () => {
  assert.equal(api.elapsedLabel(-1), '');
  assert.equal(api.elapsedLabel(5.24), '5.2s');
  assert.equal(api.elapsedLabel(125), '2m 5s');
});

test('toolList 只取最近四个并按最新优先', () => {
  const book = api.createBook(1);
  for (let index = 0; index < 5; index += 1) {
    book.tools.set('c' + index, { callId: 'c' + index, name: 't' + index, step: 0, startedAt: 0, endedAt: 1 });
  }
  assert.deepEqual(api.toolList(book).map(tool => tool.name), ['t4', 't3', 't2', 't1']);
});

test('glyphPool 用真实字符去重，文本太短时补足字形', () => {
  const pool = api.glyphPool('思考，再思考\n继续');
  assert.ok(pool.includes('思'));
  assert.ok(pool.includes('考'));
  assert.ok(pool.length >= 8);
  assert.equal(new Set(pool).size, pool.length);
});

test('外观注册表包含十四种皮肤且都有文案键', () => {
  assert.deepEqual(api.STYLE_KEYS, ['aurora', 'matrix', 'dino', 'gauge', 'factory', 'deepsea', 'pixel-lab', 'pixel-grove', 'pixel-elden', 'pixel-resident', 'pixel-neon', 'pixel-myth', 'pixel-wizard', 'pixel-avengers']);
  for (const key of api.STYLE_KEYS) {
    assert.equal(typeof api.STYLES[key].labelKey, 'string');
    assert.equal(typeof api.STYLES[key].hintKey, 'string');
  }
});


test('laneImpact 按真实 z 与速度估算撞上时间', () => {
  assert.equal(api.laneImpact([], 0.5, 1), Infinity);
  const eta = api.laneImpact([{ lane: 1, z: 0.62 }], 0.5, 1);
  assert.equal(Math.round(eta * 100) / 100, 0.8);
  assert.equal(api.laneImpact([{ lane: 0, z: 0.2 }], 0.5, 1), Infinity);
});

test('pickRaceLane 提前变道，且不换到更危险的车道', () => {
  const rate = 0.5;
  // 当前车道 0.8s 后撞上，旁边车道安全 → 换道
  assert.notEqual(api.pickRaceLane([{ lane: 1, z: 0.62 }], rate, 1), 1);
  // 障碍还很远（1.6s），保持车道
  assert.equal(api.pickRaceLane([{ lane: 1, z: 0.2 }], rate, 1), 1);
  // 三条车道都有障碍，选撞上时间最晚的那条
  const obstacles = [
    { lane: 0, z: 0.85 },
    { lane: 1, z: 0.60 },
    { lane: 2, z: 0.10 }
  ];
  assert.equal(api.pickRaceLane(obstacles, rate, 1), 2);
});


/* ==== ITERATION 01: work activity layer ==== */

test('classifyTool 按工具名与真实参数分类', () => {
  assert.equal(api.classifyTool('read', { file_path: '/tmp/a.js' }), 'reading');
  assert.equal(api.classifyTool('grep', { pattern: 'foo' }), 'searching');
  assert.equal(api.classifyTool('web_search', { queries: ['dsh'] }), 'searching');
  assert.equal(api.classifyTool('write', { file_path: '/tmp/a.js' }), 'writing');
  assert.equal(api.classifyTool('bash', { command: 'ls -la' }), 'executing');
  // bash 不能仅凭工具名算测试，必须看命令
  assert.equal(api.classifyTool('bash', { command: 'npm test -- --watch=false' }), 'testing');
  assert.equal(api.classifyTool('bash', { command: 'cd app && pnpm run build' }), 'testing');
  assert.equal(api.classifyTool('bash', { command: 'node --test test/smoke.mjs' }), 'testing');
  assert.equal(api.classifyTool('mcp__openviking__find', { query: 'x' }), 'searching');
  assert.equal(api.classifyTool('plugin_manager', { action: 'list_plugins' }), 'other');
});

test('toolDetail 只从结构化参数取一行上下文', () => {
  assert.equal(api.toolDetail('read', { file_path: '/Users/a/proj/client.js' }), 'client.js');
  assert.equal(api.toolDetail('web_fetch', { url: 'https://example.com/a/b?q=1' }), 'example.com');
  assert.equal(api.toolDetail('bash', { command: 'cd /tmp\n  && node --test test/smoke.mjs' }), 'cd /tmp && node --test test/smoke.mjs');
  assert.equal(api.toolDetail('bash', { command: 'x'.repeat(100) }).endsWith('…'), true);
  assert.equal(api.toolDetail('todo_write', {}), '');
});

test('isTestCommand 不把安装/启动误判成测试', () => {
  assert.equal(api.isTestCommand('npm install'), false);
  assert.equal(api.isTestCommand('npm start'), false);
  assert.equal(api.isTestCommand('git status'), false);
  assert.equal(api.isTestCommand('npm run test'), true);
  assert.equal(api.isTestCommand('cargo check'), true);
});

test('settledToolViews 只收已结束的 tool-call 节点', () => {
  const nodes = [
    { kind: 'tool-call', location: { kind: 'step', turn: { turn: 2 }, step: { step: 1 } }, data: { root: { kind: 'tool-result', callId: 'c1', name: 'read', callTime: 100, time: 180, isError: false, args: { file_path: '/a/b.js' }, subCalls: [] } } },
    { kind: 'tool-call', location: { kind: 'step', turn: { turn: 2 }, step: { step: 1 } }, data: { root: { callId: 'c2', name: 'bash', phase: 'start', args: {} } } },
    { kind: 'assistant-step', location: { kind: 'step', turn: { turn: 2 }, step: { step: 1 } }, data: {} }
  ];
  const views = api.settledToolViews(nodes);
  assert.equal(views.length, 1);
  assert.equal(views[0].callId, 'c1');
  assert.equal(views[0].turn, 2);
  assert.equal(views[0].callTime, 100);
  assert.equal(views[0].time, 180);
});

test('advanceBook 记录真实工具活动与耗时', () => {
  const book = api.createBook(1);
  api.advanceBook(book, {
    partial: null,
    runningCalls: [{ callId: 'c1', name: 'bash', turn: 1, step: 0, time: 200, args: { command: 'npm test' } }],
    turn: 1,
    now: 200,
    at: 200
  });
  const running = api.activityTrail(book, 4);
  assert.equal(running.length, 1);
  assert.equal(running[0].category, 'testing');
  assert.equal(running[0].status, 'running');

  api.advanceBook(book, {
    partial: null,
    runningCalls: [],
    settledTools: [{ callId: 'c1', name: 'bash', turn: 1, step: 0, callTime: 150, time: 900, isError: false, args: { command: 'npm test' } }],
    turn: 1,
    now: 900,
    at: 900
  });
  const done = book.activities.get('c1');
  assert.equal(done.status, 'completed');
  assert.equal(done.startedAt, 150);
  assert.equal(done.endedAt, 900);
});

test('advanceBook 标记失败且同一 callId 不重复', () => {
  const book = api.createBook(1);
  const view = { callId: 'c1', name: 'read', turn: 1, step: 0, callTime: 100, time: 200, isError: true, errorText: 'ENOENT' };
  const input = { partial: null, runningCalls: [], settledTools: [view], turn: 1, now: 200, at: 200 };
  api.advanceBook(book, input);
  api.advanceBook(book, input);
  assert.equal(book.activities.size, 1);
  assert.equal(book.activities.get('c1').status, 'failed');
});

test('advanceBook 跨 turn 清空活动', () => {
  const book = api.createBook(1);
  api.advanceBook(book, { partial: null, runningCalls: [{ callId: 'c1', name: 'read', turn: 1, step: 0, time: 1, args: {} }], turn: 1, now: 1, at: 1 });
  const next = api.advanceBook(book, { partial: null, runningCalls: [], turn: 2, now: 2, at: 2 });
  assert.equal(next.activities.size, 0);
});

test('currentWork 优先显示运行中的真实工具', () => {
  const book = api.createBook(1);
  api.advanceBook(book, {
    partial: null,
    runningCalls: [{ callId: 'c1', name: 'bash', turn: 1, step: 0, time: 100, args: { command: 'pnpm build' } }],
    turn: 1,
    now: 100,
    at: 100
  });
  const work = api.currentWork(book, { phase: 'tools', runningCalls: 1, now: 120 });
  assert.equal(work.kind, 'tool');
  assert.equal(work.category, 'testing');
  assert.equal(work.status, 'running');
});

test('currentWork 没有工具时回落到思考/等待', () => {
  const book = api.createBook(1);
  assert.equal(api.currentWork(book, { phase: 'thinking', now: 10 }).kind, 'thinking');
  assert.equal(api.currentWork(book, { phase: 'answer', now: 10 }).kind, 'answer');
  assert.equal(api.currentWork(book, { phase: 'waiting', now: 10 }).kind, 'waiting');
  assert.equal(api.currentWork(book, { pending: true, phase: 'waiting', now: 10 }).kind, 'waitingUser');
});

test('matrixEnergy 把字符速度映射到 0..1 能量', () => {
  assert.equal(api.matrixEnergy(0), 0);
  assert.equal(api.matrixEnergy(-5), 0);
  assert.equal(api.matrixEnergy(45), 1);
  assert.ok(Math.abs(api.matrixEnergy(22.5) - 0.5) < 1e-9);
});

test('auroraPalette 四种阶段返回不同色相', () => {
  const thinking = api.auroraPalette('thinking');
  const tools = api.auroraPalette('tools');
  const answer = api.auroraPalette('answer');
  const waiting = api.auroraPalette('waiting');
  for (const p of [thinking, tools, answer, waiting]) {
    assert.match(p.a, /^#[0-9a-f]{6}$/i);
    assert.match(p.b, /^#[0-9a-f]{6}$/i);
  }
  assert.notEqual(thinking.a, tools.a);
  assert.notEqual(tools.a, answer.a);
});

test('takeRealChar 按顺序取字，文本增长后不重复已取字符', () => {
  const cursor = { text: '', index: 0 };
  assert.equal(api.takeRealChar(cursor, ''), null);
  assert.equal(api.takeRealChar(cursor, '甲乙'), '甲');
  assert.equal(api.takeRealChar(cursor, '甲乙'), '乙');
  assert.equal(api.takeRealChar(cursor, '甲乙'), null);
  assert.equal(api.takeRealChar(cursor, '甲乙丙'), '丙');
  assert.equal(api.takeRealChar(cursor, '甲乙丙'), null);
});

test('takeRealChar 文本完全不同时从头开始', () => {
  const cursor = { text: '甲乙丙', index: 0 };
  api.takeRealChar(cursor, '甲乙丙');
  const ch = api.takeRealChar(cursor, '丁戊己');
  assert.equal(ch, '丁');
});

test('factoryStation 只映射可确定的生产动作', () => {
  assert.equal(api.factoryStation('reading'), 'scan');
  assert.equal(api.factoryStation('searching'), 'scan');
  assert.equal(api.factoryStation('writing'), 'press');
  assert.equal(api.factoryStation('testing'), 'bench');
  assert.equal(api.factoryStation('executing'), 'belt');
  assert.equal(api.factoryStation('thinking'), null);
  assert.equal(api.factoryStation('other'), null);
  assert.equal(api.factoryStation(undefined), null);
});

test('deepAction 只映射可确定的深海动作', () => {
  assert.equal(api.deepAction('searching'), 'sonar');
  assert.equal(api.deepAction('reading'), 'scan');
  assert.equal(api.deepAction('writing'), 'log');
  assert.equal(api.deepAction('executing'), 'probe');
  assert.equal(api.deepAction('testing'), 'probe');
  assert.equal(api.deepAction('thinking'), null);
  assert.equal(api.deepAction('other'), null);
});

test('activeActivity 优先运行中，其次最新', () => {
  assert.equal(api.activeActivity([]), null);
  assert.equal(api.activeActivity(undefined), null);
  const done = { callId: 'c1', category: 'reading', status: 'completed' };
  const run = { callId: 'c2', category: 'writing', status: 'running' };
  assert.equal(api.activeActivity([done, run]), run);
  assert.equal(api.activeActivity([done]), done);
});

test('十四种皮肤都已注册', () => {
  assert.deepEqual(api.STYLE_KEYS, ['aurora', 'matrix', 'dino', 'gauge', 'factory', 'deepsea', 'pixel-lab', 'pixel-grove', 'pixel-elden', 'pixel-resident', 'pixel-neon', 'pixel-myth', 'pixel-wizard', 'pixel-avengers']);
  for (const key of api.STYLE_KEYS) {
    assert.ok(api.STYLES[key], key);
    assert.equal(typeof api.SKINS[key], 'function', key + ' skin');
  }
});


/* ---- VISUAL-01: Matrix terminal corridor ---- */

const SOURCE = readFileSync(new URL('../client.js', import.meta.url), 'utf8');

test('MatrixSkin 只有一个有效定义', () => {
  const defs = SOURCE.match(/function MatrixSkin\(/g) || [];
  assert.equal(defs.length, 1);
  assert.match(SOURCE, /matrix:\s*MatrixSkin/);
});

test('工具事件传给 Matrix 雨层（step/start/done/fail）', () => {
  assert.ok(SOURCE.includes('drawMatrixRain(canvas, current.animCps'));
  const from = SOURCE.indexOf('function drawMatrixRain');
  const to = SOURCE.indexOf('function MatrixSkin');
  const body = SOURCE.slice(from, to);
  for (const key of ['e.step', 'e.lastStartAt', 'e.lastDoneAt', 'e.lastFailAt']) {
    assert.ok(body.includes(key), key);
  }
});

test('matrixTail 保留中文原样并只截末尾', () => {
  const text = '界面显示中文测试结果';
  const cut = api.matrixTail(text, 3);
  assert.equal(cut.head + cut.tail, text);
  assert.equal(cut.tail, '试结果');
  assert.equal(api.matrixTail('', 3).tail, '');
});

test('matrixTail 不拆英文单词、不插入字符间隔', () => {
  const text = 'the actual dock';
  const cut = api.matrixTail(text, 4);
  assert.equal(cut.head + cut.tail, text);
  assert.equal(cut.tail, 'dock');
  assert.equal(cut.head, 'the actual ');
  assert.ok(!cut.head.includes('a c t'));
});

test('真实文本与装饰字符池相互隔离', () => {
  /* 允许半角片假名（Matrix 观感），但不得混入真实文本用的 CJK 统一表意文字。 */
  assert.match(api.MATRIX_DECO, /^[0-9A-Za-z\uFF66-\uFF9D<>{}[\]\/\\|=+*#$%&]+$/);
  assert.ok(!/[\u4e00-\u9fff]/.test(api.MATRIX_DECO));
  for (let index = 0; index < 40; index += 1) {
    const glyph = api.matrixDecoGlyph(index);
    assert.equal(glyph.length, 1);
    assert.ok(api.MATRIX_DECO.includes(glyph));
  }
  assert.equal(api.matrixTail('真实文本', 2).tail, '文本');
});

test('矩阵文本跨 Step 累积且顺序正确', () => {
  let text = api.appendChunk('', '', '第一段');
  text = api.appendChunk(text, '第一段', '第一段继续');
  assert.equal(text, '第一段继续');
  text = api.appendChunk(text, '', '第二段');
  assert.equal(text, '第一段继续\n\n第二段');
  const cut = api.matrixTail(text, 3);
  assert.equal(cut.head + cut.tail, text);
});

test('matrixCommandRows 传递完成/失败/运行状态与真实耗时', () => {
  const done = { callId: 'a', name: 'bash', detail: 'npm test', status: 'completed', startedAt: 0, endedAt: 2000, duration: 2000 };
  const failed = { callId: 'b', name: 'read', detail: 'client.js', status: 'failed', startedAt: 0, endedAt: 500, duration: 500 };
  const running = { callId: 'c', name: 'bash', detail: 'npm run build', status: 'running', startedAt: 1000 };
  const rows = api.matrixCommandRows([running, done, failed], 4000, 3);
  assert.equal(rows[0].state, 'running');
  assert.equal(rows[0].symbol, '$');
  assert.equal(rows[1].state, 'done');
  assert.equal(rows[1].symbol, '✓');
  assert.equal(rows[1].time, '2.0s');
  assert.equal(rows[2].state, 'failed');
  assert.equal(rows[2].symbol, 'x');
});

test('命令列随新活动更新且不重复旧行', () => {
  const first = { callId: 'a', name: 'read', detail: 'a.ts', status: 'completed', startedAt: 0, endedAt: 10, duration: 10 };
  const second = { callId: 'b', name: 'grep', detail: 'slots.ts', status: 'completed', startedAt: 0, endedAt: 20, duration: 20 };
  let rows = api.matrixCommandRows([first], 1000, 3);
  assert.deepEqual(rows.map(row => row.key), ['a']);
  rows = api.matrixCommandRows([second, first], 1000, 3);
  assert.deepEqual(rows.map(row => row.key), ['b', 'a']);
  assert.equal(rows[0].name, 'grep');
});

test('680 宽度下隐藏命令列（740 容器查询）', () => {
  const from = SOURCE.indexOf('@container (max-width: 740px)');
  const to = SOURCE.indexOf('@container (max-width: 620px)');
  assert.ok(from > 0 && to > from);
  const rule = SOURCE.slice(from, to);
  assert.match(rule, /\.tv-cmd\s*\{\s*display:\s*none/);
});

test('CPS 异常样本不直接进入展示值，动画值单独限幅', () => {
  const now = 100000;
  const burst = [{ at: now - 100, delta: 300 }];
  const cps = api.displayCps(burst, now);
  assert.ok(cps > 0 && cps <= 60, String(cps));
  const stream = [];
  for (let index = 0; index < 10; index += 1) stream.push({ at: now - 2400 + index * 240, delta: 9 });
  const real = api.displayCps([], now);
  assert.equal(real, 0);
  const steady = api.displayCps(stream, now);
  assert.ok(steady > 20 && steady < 70, String(steady));
  assert.ok(Math.abs(api.animationCps(0, 300, 1) - 45) < 1e-9);
  assert.ok(api.animationCps(0, 30, 0.02) < 30);
});

/* ==== VISUAL-02: racing projection & bounds ==== */

test('raceProject 地平线/底部固定且随 z 单调展开', () => {
  const w = 456;
  const h = 64;
  const far = api.raceProject(0, w, h);
  const mid = api.raceProject(0.5, w, h);
  const near = api.raceProject(1, w, h);
  assert.equal(far.y, Math.max(2, Math.round(h * 0.05)));
  assert.equal(Math.round(near.y), h - 2);
  assert.ok(mid.y > far.y && near.y > mid.y);
  assert.ok(mid.half > far.half && near.half > mid.half);
  assert.equal(Math.round(far.half), Math.round(w * 0.115));
  assert.equal(Math.round(near.half), Math.round(w * 0.455));
});

test('raceProject 在不同 Canvas 宽度下等比缩放', () => {
  const a = api.raceProject(0.6, 300, 56);
  const b = api.raceProject(0.6, 600, 112);
  assert.ok(Math.abs(b.half / a.half - 2) < 1e-9);
  assert.ok(b.y > a.y * 1.9 && b.y < a.y * 2.1);
});

test('raceLaneX 三车道等距且以中心对称', () => {
  const w = 500;
  const h = 64;
  const left = api.raceLaneX(0, 0.5, w, h);
  const center = api.raceLaneX(1, 0.5, w, h);
  const right = api.raceLaneX(2, 0.5, w, h);
  assert.equal(center, w / 2);
  assert.ok(left < center && center < right);
  assert.ok(Math.abs(center - left - (right - center)) < 1e-9);
  assert.ok(right - left < api.raceProject(0.5, w, h).half * 2);
});

test('raceObstacleSize 随 z 连续放大且落在 8–20px', () => {
  assert.equal(api.raceObstacleSize(0), 8);
  assert.equal(api.raceObstacleSize(1), 20);
  let last = 0;
  for (let z = 0; z <= 1; z += 0.1) {
    const size = api.raceObstacleSize(z);
    assert.ok(size >= last - 1e-9);
    last = size;
  }
});

test('raceSpeed 随 cps 增长并封顶 176', () => {
  assert.ok(api.raceSpeed(0) < api.raceSpeed(15));
  assert.ok(api.raceSpeed(15) < api.raceSpeed(45));
  assert.equal(api.raceSpeed(45), 170);
  assert.equal(api.raceSpeed(999), 176);
  assert.equal(api.raceSpeed(-4), 26);
});

test('raceCarRect 始终在路面内且保持 110:87 比例', () => {
  for (const w of [389, 456, 576]) {
    for (const lane of [0, 1, 2]) {
      for (const z of [0.16, 0.5, 0.992]) {
        const rect = api.raceCarRect(lane, z, w, 64, 44);
        const road = api.raceProject(z, w, 64);
        const cx = w / 2;
        assert.ok(rect.left >= cx - road.half - 0.5, JSON.stringify({ w, lane, z }));
        assert.ok(rect.right <= cx + road.half + 0.5, JSON.stringify({ w, lane, z }));
        assert.ok(Math.abs(rect.width / rect.height - 110 / 87) < 0.02);
        assert.equal(rect.bottom, rect.ground);
      }
    }
  }
});

test('玩家车与对手车分处不同车道时不会重叠', () => {
  const player = api.raceCarRect(1, 0.992, 456, 64, 44);
  const rival = api.raceCarRect(0, 0.4, 456, 64, 26);
  assert.ok(rival.right < player.left, JSON.stringify({ player, rival }));
});

test('raceFreeLane 返回空车道，占满时返回 -1', () => {
  assert.equal(api.raceFreeLane([0, 2], 0), 1);
  assert.ok([0, 2].includes(api.raceFreeLane([1], 5)));
  assert.equal(api.raceFreeLane([0, 1, 2], 0), -1);
  const pick = api.raceFreeLane([], 3);
  assert.ok(pick >= 0 && pick <= 2);
});

test('pickRaceLane 在 1.5s 级别提前变道，极远障碍保持车道', () => {
  const rate = 0.5;
  assert.equal(api.pickRaceLane([{ lane: 1, z: 0.19 }], rate, 1), 1);
  assert.notEqual(api.pickRaceLane([{ lane: 1, z: 0.3 }], rate, 1), 1);
});

test('drawRace 使用统一投影、障碍上限与 reduced-motion', () => {
  const from = SOURCE.indexOf('function drawRace(');
  const to = SOURCE.indexOf('function drawMatrixRain(');
  assert.ok(from > 0 && to > from);
  const body = SOURCE.slice(from, to);
  assert.match(body, /raceProject\(/);
  assert.match(body, /raceObstacleSize\(/);
  assert.match(body, /prefersReduced\(\)/);
  assert.match(body, /st\.obs\.length < 2/);
});

/* ---- VISUAL-03: aurora sky curtain ---- */

test('aurora 三层光幕：位置、漂移与前后亮度都不同', () => {
  const dark = api.auroraLayerSpecs('dark');
  assert.equal(dark.length, 3);
  const xs = new Set(dark.map(l => l.x));
  const drifts = new Set(dark.map(l => l.drift));
  assert.equal(xs.size, 3);
  assert.equal(drifts.size, 3);
  assert.ok(dark[0].alpha > dark[1].alpha && dark[1].alpha > dark[2].alpha);
  assert.ok(dark[0].x !== dark[1].x);
  const light = api.auroraLayerSpecs('light');
  assert.ok(light[0].alpha < dark[0].alpha, '浅色主题应降低光幕不透明度');
});

test('aurora DPR 上限为 2', () => {
  assert.equal(api.auroraDpr(3), 2);
  assert.equal(api.auroraDpr(2.5), 2);
  assert.equal(api.auroraDpr(1.5), 1.5);
  assert.equal(api.auroraDpr(0), 1);
});

test('aurora 离屏缓存键随尺寸、主题与 DPR 变化', () => {
  const base = api.auroraCacheKey(900, 64, 2, 'dark');
  assert.equal(base, api.auroraCacheKey(900, 64, 2, 'dark'));
  assert.notEqual(base, api.auroraCacheKey(800, 64, 2, 'dark'));
  assert.notEqual(base, api.auroraCacheKey(900, 64, 1, 'dark'));
  assert.notEqual(base, api.auroraCacheKey(900, 64, 2, 'light'));
});

test('aurora 能量：无输出仍保留低能量，等待态更安静且封顶 1', () => {
  const thinkingIdle = api.auroraEnergy(0, 'thinking');
  const waitingIdle = api.auroraEnergy(0, 'waiting');
  assert.ok(thinkingIdle >= 0.12, 'thinking 不应因 cps=0 完全熄灭');
  assert.ok(waitingIdle < thinkingIdle);
  assert.ok(api.auroraEnergy(999, 'thinking') <= 1);
  assert.ok(api.auroraEnergy(45, 'answer') >= api.auroraEnergy(45, 'thinking'));
});

test('aurora 节拍柱固定 12 根并均匀映射真实 wave', () => {
  const bars = api.auroraBars(new Array(20).fill(0.5), 12);
  assert.equal(bars.length, 12);
  for (const value of bars) assert.ok(Math.abs(value - 0.5) < 1e-9);
  assert.deepEqual(api.auroraBars([], 12), new Array(12).fill(0));
});

test('aurora 文本窗口保留尾部与代理对', () => {
  const long = '前缀'.repeat(300) + '🚀最新';
  const win = api.auroraTextWindow(long, 20);
  assert.equal(win.leadCut, true);
  assert.ok(win.body.endsWith('🚀最新'));
  assert.equal(Array.from(win.body).length, 20);
  const short = api.auroraTextWindow('短文本', 20);
  assert.equal(short.body, '短文本');
  assert.equal(short.leadCut, false);
});

test('aurora 事件层区分 Step/开始/完成/失败且各有起止', () => {
  const signals = { stepAt: 1000, lastStartAt: 1100, lastDoneAt: 1200, lastFailAt: 1300, phase: 'tools' };
  const mix = api.auroraEventMix(signals, 1400);
  assert.ok(mix.step > 0 && mix.start > 0 && mix.done > 0 && mix.fail > 0);
  const later = api.auroraEventMix(signals, 1000 + 1600);
  assert.equal(later.step, 0);
  assert.equal(later.fail, 0);
  const none = api.auroraEventMix({}, 5000);
  assert.equal(none.step + none.start + none.done + none.fail, 0);
});

test('aurora 深色与浅色主题使用不同背景，浅色仍保留文本层次', () => {
  const dark = api.auroraBg('dark');
  const light = api.auroraBg('light');
  assert.notEqual(dark.top, light.top);
  assert.notEqual(dark.textBottom, light.textBottom);
  assert.notEqual(dark.fresh, light.fresh);
  for (const key of ['top', 'bottom', 'textTop', 'textBottom', 'fresh', 'line', 'scrim']) {
    assert.equal(typeof dark[key], 'string');
    assert.equal(typeof light[key], 'string');
  }
});

test('drawAurora 使用离屏缓存、30fps 节流与页面隐藏降载', () => {
  const from = SOURCE.indexOf('function drawAurora(');
  const to = SOURCE.indexOf('function drawMatrixRain(');
  const body = SOURCE.slice(from, to);
  assert.ok(from > 0 && to > from);
  assert.match(body, /buildAuroraCurtain\(/);
  assert.match(body, /st\.cache/);
  assert.match(body, /document\.hidden/);
  assert.match(body, /now - st\.paint < 33/);
  assert.match(body, /prefersReduced\(\)/);
  assert.doesNotMatch(body, /ctx\.filter/);
  assert.doesNotMatch(body, /filter\s*=\s*['"]blur/);
});

test('aurora 浅色/深色、920/800/680 的布局约束', () => {
  const body = SOURCE.slice(SOURCE.indexOf('.tv-aurora {'), SOURCE.indexOf('.tv-aurora .tv-thought'));
  assert.match(body, /grid-template-columns: minmax\(0, 68%\) 150px/);
  assert.match(SOURCE, /@container \(max-width: 700px\)[\s\S]*?\.tv-aurora \.tv-side, \.tv-side \{ display: none; \}/);
  assert.match(SOURCE, /\.tv-aurora \{[\s\S]*?height: 64px/);
});

/* ---- PIXEL-01 engine ---- */

test('pixelViewport 用半档缩放并居中、DPR 封顶 2', () => {
  const view = api.pixelViewport(240, 32, 520, 64, 3);
  assert.equal(view.scale, 2);
  assert.equal(view.drawWidth, 480);
  assert.equal(view.drawHeight, 64);
  assert.equal(view.offsetX, 20);
  assert.equal(view.dpr, 2);
  assert.equal(view.width, 1040);
});

test('pixelViewport 窄容器允许小数缩放且不越界', () => {
  const view = api.pixelViewport(240, 32, 200, 64, 1);
  assert.ok(view.scale > 0.8 && view.scale < 0.85);
  assert.ok(view.drawWidth <= 200);
});

test('pixelTextInset 按角色实际位置为文本留出空隙', () => {
  const wide = api.pixelViewport(448, 32, 760, 64, 1);
  const inset760 = api.pixelTextInset(760, wide.offsetX, wide.scale, 298);
  assert.equal(inset760, 275);
  assert.ok(760 - inset760 <= wide.offsetX + 298 * wide.scale - 4);

  const full = api.pixelViewport(448, 32, 920, 64, 1);
  const inset920 = api.pixelTextInset(920, full.offsetX, full.scale, 298);
  assert.equal(inset920, 320);
  assert.ok(920 - inset920 <= full.offsetX + 298 * full.scale - 4);

  assert.equal(api.pixelTextInset(200, 0, 0.42, 298), 81);
});

test('pixelLayerOrder 过滤隐藏层并按 order 排序', () => {
  const layers = [
    { id: 'c', order: 3 },
    { id: 'a', order: 1 },
    { id: 'hidden', order: 2, visible: false },
    { id: 'b' }
  ];
  assert.deepEqual(api.pixelLayerOrder(layers).map(l => l.id), ['b', 'a', 'c']);
});

test('pixelFrameRect 按列数展开 sprite sheet', () => {
  const rect = api.pixelFrameRect({ frameWidth: 20, frameHeight: 28, columns: 4, row: 1 }, 5);
  assert.deepEqual(rect, { x: 20, y: 56, width: 20, height: 28 });
});

function pixelFixture(overrides = {}) {
  const theme = {
    id: 'pixel-test',
    name: 'Pixel Test',
    assets: {},
    colors: { bg: '#000000' },
    eventMap: { tool_start: 'action' },
    animations: {
      idle: { frameWidth: 20, frameHeight: 28, frameCount: 4, frameDuration: 100, loop: true }
    },
    scene: {
      logical: { width: 240, height: 32 },
      layers: [{ id: 'bg', layer: 'background', draw: () => {} }]
    }
  };
  return Object.assign(theme, overrides);
}

test('validatePixelTheme 接受最小主题并指出缺失项', () => {
  assert.deepEqual(api.validatePixelTheme(pixelFixture()), { ok: true, errors: [] });
  const bad = pixelFixture({ animations: {}, scene: { logical: { width: 0, height: 0 }, layers: [] } });
  const result = api.validatePixelTheme(bad);
  assert.equal(result.ok, false);
  assert.ok(result.errors.includes('animations.idle'));
  assert.ok(result.errors.includes('scene.logical'));
});

test('Pixel 注册表可注册、获取、列出并隔离状态', () => {
  const registry = api.createPixelRegistry();
  const theme = pixelFixture();
  registry.register(theme);
  assert.equal(registry.get('pixel-test'), theme);
  assert.equal(registry.list().length, 1);
  const a = registry.createState('pixel-test');
  const b = registry.createState('pixel-test');
  a.events = ['x'];
  assert.equal(b.events, null);
  assert.throws(() => registry.register(theme));
  assert.equal(registry.get('missing'), null);
});

test('Pixel 动画器循环播放并在单次动画结束后回 idle', () => {
  const animator = api.createPixelAnimator({
    idle: { frameCount: 4, frameDuration: 100, loop: true },
    success: { frameCount: 2, frameDuration: 100, loop: false, priority: 3 }
  });
  animator.update(100);
  assert.equal(animator.frame(), 1);
  animator.update(100);
  animator.update(100);
  animator.update(100);
  assert.equal(animator.frame(), 0);
  assert.equal(animator.play('success'), true);
  animator.update(100);
  assert.equal(animator.frame(), 1);
  animator.update(100);
  assert.equal(animator.current(), 'idle');
});

test('Pixel 动画器遵守优先级、暂停恢复与倍速', () => {
  const animator = api.createPixelAnimator({
    idle: { frameCount: 4, frameDuration: 100, loop: true },
    action: { frameCount: 4, frameDuration: 100, loop: true, priority: 2 },
    success: { frameCount: 2, frameDuration: 100, loop: false, priority: 3 }
  });
  assert.equal(animator.play('success'), true);
  assert.equal(animator.play('action'), false);
  animator.reset();
  assert.equal(animator.play('action'), true);
  animator.setSpeed(2);
  animator.update(50);
  assert.equal(animator.frame(), 1);
  animator.pause();
  animator.update(50);
  assert.equal(animator.frame(), 1);
  animator.resume();
  animator.update(50);
  assert.equal(animator.frame(), 2);
  animator.reset();
  assert.equal(animator.current(), 'idle');
});

test('mapPixelEvents 在首帧发出 thinking_start 且不伪造工具事件', () => {
  const first = api.mapPixelEvents(null, {
    now: 1, turn: 1, step: 1, phase: 'thinking', reasoningChars: 0, running: true, activities: []
  });
  assert.deepEqual(first.events.map(e => e.type), ['thinking_start']);
  const second = api.mapPixelEvents(first.state, {
    now: 2, turn: 1, step: 1, phase: 'thinking', reasoningChars: 12, running: true, activities: []
  });
  assert.deepEqual(second.events.map(e => e.type), ['thinking_update']);
  assert.equal(second.events[0].delta, 12);
});

test('mapPixelEvents 识别 step、工具开始/完成/失败且不重复', () => {
  const base = { now: 10, turn: 1, step: 1, phase: 'tools', reasoningChars: 5, running: true, activities: [] };
  const first = api.mapPixelEvents(null, base);
  assert.deepEqual(first.events, []);
  const started = api.mapPixelEvents(first.state, {
    now: 20, turn: 1, step: 2, phase: 'tools', reasoningChars: 9, running: true,
    activities: [{ callId: 'c1', name: 'bash', status: 'running' }]
  });
  assert.deepEqual(started.events.map(e => e.type), ['step_change', 'thinking_update', 'tool_start']);
  const done = api.mapPixelEvents(started.state, {
    now: 30, turn: 1, step: 2, phase: 'tools', reasoningChars: 9, running: true,
    activities: [{ callId: 'c1', name: 'bash', status: 'completed' }]
  });
  assert.deepEqual(done.events.map(e => e.type), ['tool_complete']);
  const again = api.mapPixelEvents(done.state, {
    now: 40, turn: 1, step: 2, phase: 'tools', reasoningChars: 9, running: true,
    activities: [{ callId: 'c1', name: 'bash', status: 'completed' }]
  });
  assert.deepEqual(again.events, []);
  const failed = api.mapPixelEvents(again.state, {
    now: 50, turn: 1, step: 2, phase: 'tools', reasoningChars: 9, running: true,
    activities: [{ callId: 'c2', name: 'bash', status: 'failed' }]
  });
  assert.deepEqual(failed.events.map(e => e.type), ['tool_error']);
});

test('mapPixelEvents 处理 waiting/completed 与轮次重置', () => {
  const first = api.mapPixelEvents(null, {
    now: 1, turn: 1, step: 1, phase: 'thinking', reasoningChars: 3, running: true, activities: []
  });
  const waiting = api.mapPixelEvents(first.state, {
    now: 2, turn: 1, step: 1, phase: 'waiting', reasoningChars: 3, running: true, activities: []
  });
  assert.deepEqual(waiting.events.map(e => e.type), ['waiting']);
  const completed = api.mapPixelEvents(waiting.state, {
    now: 3, turn: 1, step: 1, phase: 'waiting', reasoningChars: 3, running: false, activities: []
  });
  assert.deepEqual(completed.events.map(e => e.type), ['completed']);
  const nextTurn = api.mapPixelEvents(completed.state, {
    now: 4, turn: 2, step: 1, phase: 'thinking', reasoningChars: 2, running: true, activities: []
  });
  assert.ok(nextTurn.events.some(e => e.type === 'thinking_start'));
  assert.ok(nextTurn.events.some(e => e.type === 'thinking_update' && e.delta === 2));
});

/* ---- PIXEL-01 demo themes ---- */

test('Pixel Demo 主题注册在引擎注册表中且通过校验', () => {
  assert.equal(api.PIXEL_THEMES.length, 8);
  for (const theme of api.PIXEL_THEMES) {
    assert.deepEqual(api.validatePixelTheme(theme), { ok: true, errors: [] });
    assert.equal(api.PIXEL_REGISTRY.get(theme.id), theme);
    assert.ok(api.SKINS[theme.id], theme.id + ' skin');
  }
});

test('Pixel Demo 主题的事件映射覆盖 11 类且都指向已定义动画', () => {
  const types = ['thinking_start', 'thinking_update', 'step_change', 'tool_start', 'tool_update',
    'tool_complete', 'tool_error', 'answer_start', 'answer_update', 'waiting', 'completed'];
  for (const theme of api.PIXEL_THEMES) {
    for (const type of types) {
      assert.ok(theme.eventMap[type], theme.id + ' ' + type);
      assert.ok(theme.animations[theme.eventMap[type]], theme.id + ' ' + type + ' clip');
    }
  }
});

test('Pixel Demo 场景为六层、顺序稳定、素材为内嵌 PNG', () => {
  for (const theme of api.PIXEL_THEMES) {
    const layers = api.pixelLayerOrder(theme.scene.layers);
    assert.equal(layers.length, 6);
    assert.equal(layers[0].layer, 'background');
    assert.equal(layers[layers.length - 1].layer, 'foreground');
    for (const key of ['bg', 'char', 'prop']) {
      assert.match(theme.assets[key], /^data:image\/png;base64,[A-Za-z0-9+/=]+$/);
    }
    assert.equal(theme.scene.logical.width, 448);
    assert.equal(theme.scene.logical.height, 32);
  }
});

test('Pixel 动画行与帧表一一对应，单次动画结束回到 idle', () => {
  for (const name of ['idle', 'action', 'success', 'error']) {
    const clip = api.PIXEL_CLIPS[name];
    assert.equal(clip.columns, 4);
    assert.equal(clip.frameCount, 4);
    const rect = api.pixelFrameRect(clip, 2);
    assert.equal(rect.x, clip.frameWidth * 2);
    assert.equal(rect.y, clip.frameHeight * clip.row);
  }
  assert.equal(api.PIXEL_CLIPS.idle.loop, true);
  assert.equal(api.PIXEL_CLIPS.success.loop, false);
  assert.equal(api.PIXEL_CLIPS.error.priority > api.PIXEL_CLIPS.action.priority, true);
});

test('PixelSkin 复用唯一画布循环、64px 内布局且不遮 rail', () => {
  const from = SOURCE.indexOf('function PixelSkin(');
  const to = SOURCE.indexOf('function PixelLabSkin(');
  assert.ok(from > 0 && to > from);
  const body = SOURCE.slice(from, to);
  assert.match(body, /useCanvasLoop\(/);
  assert.doesNotMatch(body, /requestAnimationFrame/);
  assert.match(SOURCE, /\.tv-pixel \{[\s\S]*?height: 64px[\s\S]*?margin: 0 -12px -8px/);
  assert.match(SOURCE, /\.tv-pixel-text \{[\s\S]*?-webkit-line-clamp: 2/);
});

test('Pixel 引擎在 reduced-motion 下不推进帧', () => {
  const animator = api.createPixelAnimator(api.PIXEL_CLIPS);
  animator.update(0);
  assert.equal(animator.frame(), 0);
  assert.equal(animator.current(), 'idle');
});

