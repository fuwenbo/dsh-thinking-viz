import React from 'react';
import { createRoot } from 'react-dom/client';

/* 这是视觉设计用的预览工装：用真实组件 + 真实 React 渲染，但数据是模拟的。
   它不代表 DSH 运行时验证，只用于排版/动效自查。 */

const params = new URLSearchParams(window.location.search);
const scene = params.get('scene') || 'thinking';
const skin = params.get('skin') || 'aurora';
const theme = params.get('theme') || 'light';
const collapsed = params.get('collapsed') === '1';
const openSettings = params.get('settings') === '1';

window.localStorage.setItem('dsh-thinking-viz:collapsed:v2', collapsed ? '1' : '0');
window.localStorage.setItem('dsh-thinking-viz:settings:v2', JSON.stringify({ style: skin, theme, tools: true }));

let NS_DICT = {};

const t = key => NS_DICT[key] || key;

function createStore(initial) {
  let snapshot = initial;
  const listeners = new Set();
  return {
    get() {
      return snapshot;
    },
    set(next) {
      snapshot = next;
      for (const listener of listeners) listener();
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => listeners.delete(listener);
    }
  };
}

const turnTimings = new Map([[2, { startTime: Date.now() - 8200 }]]);
const turnEnds = new Map();
const mockArgs = {
  has: key => key === 'command' || key === 'file_path',
  text: key => (key === 'command' ? 'pnpm run build' : '/Users/fuwenbo/Documents/Default Project/dsh-thinking-viz/client.js'),
  keys: () => ['command', 'file_path'],
  value: key => mockArgs.text(key)
};
let runningCalls = [];
if (scene === 'tools') {
  runningCalls = [
    { callId: 'c1', name: 'read_file', turn: 2, step: 4, time: Date.now() - 2400, phase: 'start', args: mockArgs },
    { callId: 'c2', name: 'bash', turn: 2, step: 4, time: Date.now() - 800, phase: 'preparing', subCalls: [], args: mockArgs }
  ];
}
if (scene === 'manytools') {
  const names = ['read_file', 'bash', 'grep', 'write', 'web_search', 'edit_file'];
  runningCalls = names.map((name, i) => ({
    callId: 'm' + i,
    name,
    turn: 2,
    step: 4,
    time: Date.now() - (6 - i) * 900,
    phase: 'start',
    args: mockArgs
  }));
}

const chatStore = createStore({
  legacy: {
    partial: { turn: 2, step: 3, blocks: [{ kind: 'reasoning', text: '' }] },
    runningCalls: runningCalls,
    turnTimings: turnTimings,
    turnEnds: turnEnds
  }
});

const sessionStore = createStore(new Map([
  ['preview', { running: true, pendingInteraction: null, completionUnread: false }]
]));

function useChat(selector) {
  return React.useSyncExternalStore(
    chatStore.subscribe,
    () => selector(chatStore.get()),
    () => selector(chatStore.get())
  );
}

function useSessionStatus(selector) {
  return React.useSyncExternalStore(
    sessionStore.subscribe,
    () => selector(sessionStore.get()),
    () => selector(sessionStore.get())
  );
}

const REASONING = '先确认输入区上方的 dock 到底继承哪些布局变量，再看 chat 快照里 partial 的生命周期。跨 step 时 partial 会变成 null，所以思考文本必须按轮自己累积，不能只显示当前这一块。接着验证工具调用是否稳定复用同一个数组，这决定了选择器会不会每 400 毫秒触发一次无谓的重渲染。最后把轮次、步数和工具耗时接进面板，让等待时也能看见真实的进度。';
const ANSWER = '改造后的面板会在输入框上方显示当前轮次与步数，并用真实的字符增量驱动动画。你可以切换极光、矩阵、小恐龙和赛车仪表盘四种外观，主题可以跟随系统或手动指定深色。工具调用会以真实名称和耗时出现在底部。';

const RACE_REASONING = REASONING + REASONING;
let reasoningText = '';
let answerText = '';
let index = 0;
let answerIndex = 0;
let ticks = 0;

function publish() {
  const blocks = [];
  if (reasoningText) blocks.push({ kind: 'reasoning', text: reasoningText });
  if (scene === 'answer' && answerText) blocks.push({ kind: 'text', text: answerText });
  chatStore.set({
    legacy: {
      partial: { turn: 2, step: scene === 'answer' ? 5 : 3, blocks: blocks },
      runningCalls: runningCalls,
      turnTimings: turnTimings,
      turnEnds: turnEnds
    }
  });
}

const timer = setInterval(() => {
  ticks += 1;
  if (scene === 'race') {
    const source = RACE_REASONING;
    index = Math.min(source.length, index + 3 + Math.floor(Math.random() * 6));
    reasoningText = source.slice(0, index);
  } else if (scene !== 'waiting' && !(scene === 'answer' && ticks > 18)) {
    index = Math.min(REASONING.length, index + 4 + Math.floor(Math.random() * 9));
    reasoningText = REASONING.slice(0, index);
  }
  if (scene === 'answer') {
    answerIndex = Math.min(ANSWER.length, answerIndex + 3 + Math.floor(Math.random() * 7));
    answerText = ANSWER.slice(0, answerIndex);
  }
  if (scene === 'tools' && ticks === 10) {
    runningCalls = [runningCalls[1]];
  }
  publish();
}, 120);

async function main() {
  const captured = [];
  window.__ModuleLoader__ = {
    load(options) {
      const plugin = options.factory(name => {
        if (name === 'react') return React;
        throw new Error('unexpected require: ' + name);
      });
      window.__plugin = plugin;
    }
  };
  await import('../client.js');
  const plugin = window.__plugin;
  NS_DICT = plugin.__test.DICTS.zh;
  plugin.apply({
    effect(fn) {
      fn();
    },
    locale: {
      register() {
        return () => {};
      }
    },
    slots: {
      inject(owner, register) {
        register();
      },
      register(config, component) {
        captured.push(component);
        return () => {};
      }
    }
  });

  const root = createRoot(document.getElementById('stage'));

  if (scene === 'detail') {
    root.render(React.createElement(
      'div',
      { className: 'tv-detail-host' },
      React.createElement('div', { className: 'tv-detail-kicker' }, 'PLUGIN · @local/dsh-thinking-viz'),
      React.createElement(captured[1], {
        t: t,
        subject: { kind: 'bundle', pkg: { name: '@local/dsh-thinking-viz' } }
      })
    ));
    window.__previewReady = true;
    return;
  }

  const mountDock = key => root.render(React.createElement(captured[0], {
    key: key,
    t: t,
    sessionId: 'preview',
    useChat: useChat,
    useSessionStatus: useSessionStatus
  }));
  mountDock('dock-0');
  if (params.get('remount') === '1') {
    let count = 0;
    setInterval(() => {
      count += 1;
      mountDock('dock-' + count);
    }, 1500);
  }
  if (params.get('cycle') === '1') {
    const skins = ['aurora', 'matrix', 'gauge'];
    let index = 0;
    setInterval(() => {
      index = (index + 1) % skins.length;
      window.localStorage.setItem('dsh-thinking-viz:settings:v2', JSON.stringify({ style: skins[index], theme, tools: true }));
      mountDock('dock-cycle-' + index);
    }, 900);
  }

  if (openSettings) {
    setTimeout(() => {
      const gear = document.querySelector('.tv-iconbtn');
      if (gear) gear.click();
    }, 300);
  }
  window.__previewReady = true;
}

main();

if (timer) {
  window.addEventListener('beforeunload', () => clearInterval(timer));
}
