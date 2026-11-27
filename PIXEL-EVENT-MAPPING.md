# PIXEL-EVENT-MAPPING

像素主题只接收 **真实会话数据**。事件由 `mapPixelEvents(prev, next)` 从现有
signals 适配，不新增协议，也不把 reasoning 里的自述当作工具结果。

## 1. 输入字段

| signals 字段 | 用途 |
| --- | --- |
| `turn` / `step` | 换轮重置、跨 Step 事件 |
| `phase` | `waiting` / `thinking` / `tools` / `answer` |
| `reasoningChars` / `answerChars` | 字符增量 → 思考/回答事件 |
| `activities` | 最近工具活动（`callId`、`status`、`name`、`detail`） |
| `lastDoneAt` / `lastFailAt` | 工具完成/失败的时间兜底 |
| `text` | 只用于画面上的真实文本叠加，不参与事件判定 |

## 2. 事件表

| 事件 | 触发条件 | Demo clip |
| --- | --- | --- |
| `thinking_start` | `phase` 从非 thinking 变为 thinking | idle |
| `thinking_update` | `reasoningChars` 增长（首帧不发） | idle |
| `step_change` | `step` 变化且 > 0（首帧不发） | action |
| `tool_start` | 新 `callId` 且 status=running | action |
| `tool_update` | 同一 running 活动距上次事件 > 900ms | action |
| `tool_complete` | running → completed，或 `lastDoneAt` 增长且本轮没有工具事件 | success |
| `tool_error` | running → failed，或 `lastFailAt` 增长且本轮没有工具事件 | error |
| `answer_start` | `phase` 变为 answer | action |
| `answer_update` | `answerChars` 增长（首帧不发） | action |
| `waiting` | `phase` 变为 waiting | idle |
| `completed` | `running` 由 true 变 false | success |

`step_change` 与字符增量在首帧被跳过，避免刚挂载就播一串动作。

## 3. 去重与节流

- 工具按 `callId` 记录状态，`running → completed/failed` 只发一次；
- 已经 completed/failed 的 `callId` 不会因为重复渲染再发；
- `tool_update` 每 900ms 最多一次；
- 换轮时清空 `calls / reasoning / answer / seen*`，不会把上一轮的工具带进新轮；
- `lastDoneAt / lastFailAt` 只在该轮没有任何工具事件时兜底，防止重复。

## 4. 与现有数据源的边界

- 工具的成功/失败只认 `isError` 与 `lastFailAt`，不解析 reasoning 文本；
- `reading` 类工具不会生成“障碍”或“发现”，只点亮对应工位/探测器；
- `token` 用量当前不在 signals 中，像素主题不显示 token，也不猜；
- 轮次结束后面板会立即卸载，`completed` 的视觉窗口很短；映射与测试保留，
  但不承诺用户能看到 success 片段。

## 5. 接入新主题

在主题的 `eventMap` 里把 11 类事件映射到已定义的 clip：

```js
eventMap: {
  thinking_start: 'idle',
  thinking_update: 'idle',
  step_change: 'action',
  tool_start: 'action',
  tool_update: 'action',
  tool_complete: 'success',
  tool_error: 'error',
  answer_start: 'action',
  answer_update: 'action',
  waiting: 'idle',
  completed: 'success'
}
```

`validatePixelTheme` 会检查 eventMap 存在，但不会替你验证每个值都有对应动画；
新增主题时请用 `node --test test/smoke.mjs` 里的“事件映射覆盖 11 类”用例做自检。
