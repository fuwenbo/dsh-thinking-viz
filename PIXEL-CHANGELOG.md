# PIXEL-CHANGELOG

## 1.1.1 — 文本与角色让位修复

- 新增 `pixelTextInset(cssWidth, offsetX, scale, actorX)`：按整数缩放后的实际角色位置计算文本右内边距，考虑 letterbox 偏移。
- `PixelSkin` 用 `ResizeObserver` 监听卡片宽度，把计算结果以内联 `right` 写给 `.tv-pixel-text`；CSS 百分比只作首帧兜底。
- 修复 760px 面板（1× 缩放、左右各 156px 黑边）时最后一行压住角色约 48px 的问题；920px 仍保持 8px 间隙。
- 新增回归：smoke 93 项（`pixelTextInset` 精确值）、像素专项 12 项（760/920 文本与角色间距）。

## 1.1.0 — PIXEL-01 引擎与两个 Demo

新增：

- 轻量 Pixel Theme Engine（`client.js` 内 `pixel theme engine` 段）：
  - `pixelViewport` 逻辑分辨率/整数缩放/DPR≤2；
  - 六层场景与 `pixelLayerOrder`；
  - Sprite Sheet 帧动画（loop/once、优先级、暂停、变速、结束回 idle）；
  - 11 类标准事件适配（`mapPixelEvents`）与 `eventMap`；
  - 主题校验、注册表、每实例状态隔离；
  - `createPixelRenderer` 图片缓存与 `imageSmoothingEnabled = false`。
- 两个 Demo 外观：`pixel-lab`（实验室）与 `pixel-grove`（森林）；
  角色为原创 24×32 四行 sprite sheet，背景为 448×32 预渲染 PNG，全部 base64 内嵌。
- `PixelSkin` 接入 `conversation.input.dock`，共用 `useCanvasLoop`，无第二个 rAF。
- 设置页 8 张外观卡（4 列 × 2 行）。
- 文档：`PIXEL-ENGINE-SPEC.md`、`PIXEL-ASSET-GUIDE.md`、`PIXEL-EVENT-MAPPING.md`、本文件。

验证：

- `node --test test/smoke.mjs`：92 项通过；
- `node test/pixel-engine.mjs`：10 项通过（渲染、动画推进、680px、浅色、reduced-motion、8 卡）；
- `node test/integration.mjs`：48 项通过（像素皮肤纳入四档骨架检查）；
- 预览：`preview/out/pixel-lab.png`、`pixel-lab-light.png`、`pixel-lab-tools.png`、
  `pixel-lab-680.png`、`pixel-grove.png`、`pixel-grove-tools.png`。

已知限制：

- `completed` 的 success 动画窗口很短（面板随轮次收尾卸载），只在映射层保证；
- 逻辑分辨率 448×32、角色固定 x=298；更高角色需要改场景布局；
- 未做主题热切换的自定义素材懒加载；素材仍随 `client.js` 打包；
- 真实 DSH 会话尚未验证（本轮只做引擎与 Demo，未重启装载）。
