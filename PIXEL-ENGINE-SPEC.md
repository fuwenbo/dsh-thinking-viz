# PIXEL-ENGINE-SPEC

dsh-thinking-viz 的像素主题引擎（PIXEL-01）。目标不是游戏引擎，而是一层很薄的
“像素场景 + 帧动画 + 真实事件映射”能力，让后续的艾尔登法环、生化危机、GTA6、
黑神话、哈利波特、复仇者联盟等像素主题只写素材和配置，不碰会话数据与卡片骨架。

实现位于 `client.js` 的 `/* ==== pixel theme engine (PIXEL-01) ==== */` 段，
运行时没有新增依赖，全部使用 Canvas 2D。

## 1. 能力边界

做：

- 逻辑分辨率 + 整数缩放的像素画布，DPR 上限 2，关闭平滑；
- 六层场景，按 order 绘制，可逐层显隐；
- Sprite Sheet 帧动画，loop / once、优先级、暂停、变速、结束回 idle；
- 11 类标准事件，从现有 signals 适配，不新增协议、不改工具事件；
- 主题注册表与校验、每个实例独立状态；
- 118px 卡片内的 Demo，共用现有 `useCanvasLoop` 单循环。

不做：物理、碰撞、关卡、编辑器、自由摄像机、音频、资源热更新、多画布叠加。

## 2. 数据流

```
signals (phase / turn / step / reasoningChars / answerChars / activities / timestamps)
        │
        ├─ mapPixelEvents(prev, next) ── events[] ── eventMap[event.type] ── animator.play(clip)
        │
        └─ renderer.clear() → layers (background … foreground) → renderer.present()
```

`PixelSkin` 是唯一接入点：一个 `useCanvasLoop`，每帧先跑事件适配，再按 30fps
门限绘制。没有第二个 rAF，没有定时器，没有在组件外创建的循环。

## 3. API

| 函数 | 作用 |
| --- | --- |
| `pixelViewport(lw, lh, cw, ch, dpr)` | 计算逻辑尺寸、物理画布尺寸、整数缩放、居中偏移。`fit >= 1` 时向下取整，`fit < 1` 时允许小数缩小。DPR 限制在 1–2。 |
| `pixelLayerOrder(layers)` | 过滤 `visible === false`，按 `order` 升序。 |
| `pixelFrameRect(animation, frame)` | 把帧号展开为 sheet 内的 `{x,y,width,height}`，支持 `columns` 与 `row`。 |
| `validatePixelTheme(theme)` | 返回 `{ok, errors}`；检查 id/name、logical、六层合法性、idle、每段帧参数、eventMap/assets/colors。 |
| `createPixelRegistry()` | `register / get / has / list / validate / createState`；重复 id 直接抛错。 |
| `createPixelAnimator(animations)` | `play / update / pause / resume / setSpeed / current / frame / finished / reset`。 |
| `pixelEventState()` | 事件适配器的初始状态（turn/step/phase/字符数/工具 callId 表）。 |
| `mapPixelEvents(prev, next)` | 返回 `{state, events}`，事件只包含真实变化，详见 `PIXEL-EVENT-MAPPING.md`。 |
| `createPixelRenderer(canvas, logical, background)` | `resize / clear / load / image / sprite / rect / present`；图片按 key 缓存。 |
| `definePixelTheme(options)` | 组合六层、动画表、事件表、素材、颜色，返回主题对象。 |

渲染器约定：

- `canvas.width = cssWidth * dpr`，`canvas.height = cssHeight * dpr`；
- `ctx.imageSmoothingEnabled = false`；
- 先画到与逻辑尺寸等大的 buffer，再以整数倍 `drawImage` 到主画布并居中；
- `sprite(key, animation, frame, x, y, scale)` 的坐标是逻辑坐标；
- 图片加载失败不抛异常，保留占位，避免整块皮肤崩掉。

## 4. 场景与图层

`PIXEL_LAYERS` 固定为：

`background → environment → character → props → effects → foreground`

- `background`：静态底图（Demo 使用预渲染的 448×32 PNG）；
- `environment`：可随时间变化的景物（尘埃、萤火、控制台闪烁）；
- `character`：唯一角色 Sprite Sheet；
- `props`：道具、载具、工位等小物件；
- `effects`：成功火花、失败红闪、扫描线等活动特效；
- `foreground`：扫描线、暗角、遮罩，最后绘制。

Demo 逻辑分辨率是 448×32，角色 24×32 放在 x=298，道具 16×16 放在 x=386；
在 920px 面板下以 2 倍（fit 取整）绘制，在 680px 下自动降到 1 倍。

## 5. 动画

`PIXEL_CLIPS` 是 4 行 × 4 帧的 sprite sheet：

| clip | 行 | 帧长 | 循环 | 优先级 | 结束 |
| --- | --- | --- | --- | --- | --- |
| idle | 0 | 220ms | 是 | 0 | — |
| action | 1 | 130ms | 否 | 2 | idle |
| success | 2 | 150ms | 否 | 3 | idle |
| error | 3 | 150ms | 否 | 4 | idle |

`play(id)` 默认不打断同 id 动画；优先级更高的可抢占；`once` 播完回调 `onEnd`
并回到 `next`（默认 idle）。工具完成/失败必须能打断 action，但不能被低优先级的
`thinking_update` 拉回。

## 6. 生命周期与性能

- 一张卡片只有一个 `useCanvasLoop`；切换皮肤时组件卸载，循环随 effect 清理。
- `document.hidden` 为真时整帧跳过；恢复可见后下一帧继续。
- 30fps 上限由 `useCanvasLoop` 统一控制（非 reduced 模式 33ms 门限）。
- `prefers-reduced-motion: reduce` 时：动画器只 `update(0)`，画布在素材就绪后
  绘制一帧并冻结；文字与状态仍随真实数据更新。
- 图片只在 `load()` 时创建一次，之后按 key 复用；不会每帧 `new Image()`。
- 主题切换会重建 renderer（尺寸/素材可能不同），旧实例的 canvas 由 React 回收。

## 7. 接入一个新主题

```js
const theme = definePixelTheme({
  id: 'pixel-elden',
  name: 'Elden Ring',
  scene: { logical: { width: 448, height: 32 }, layers: [/* 六个层对象 */] },
  animations: { /* 至少 idle */ },
  eventMap: { /* 11 类事件 → clip */ },
  assets: { bg: 'data:image/png;base64,...', char: '...' },
  colors: { bg: '#06080c', accent: '#d8b46a' }
});

PIXEL_REGISTRY.register(theme);
```

然后在外观选择器里加一张卡、在 `STYLES`/`SKINS` 里注册一个包装组件即可；
不需要改数据层、活动轨或卡片骨架。

## 8. 验证

- `node --test test/smoke.mjs`：92 项，含引擎纯函数、主题校验、六层、帧表、事件映射；
- `node test/pixel-engine.mjs`：10 项浏览器检查（渲染、动画推进、680px、浅色、reduced-motion、设置 8 卡）；
- `node test/integration.mjs`：102 项，像素皮肤已纳入 920/800/680/520 的骨架与溢出检查。

预览图在 `preview/out/pixel-*.png`，全部是 harness 假数据，只用于版式自查，
不代表真实 DSH 会话已验证。
