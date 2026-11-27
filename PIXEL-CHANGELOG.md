# PIXEL-CHANGELOG

## 1.1.1 — 文本与角色让位修复

- 新增 `pixelTextInset(cssWidth, offsetX, scale, actorX)`：按整数缩放后的实际角色位置计算文本右内边距，考虑 letterbox 偏移。
- `PixelSkin` 用 `ResizeObserver` 监听卡片宽度，把计算结果以内联 `right` 写给 `.tv-pixel-text`；CSS 百分比只作首帧兜底。
- 修复 760px 面板（1× 缩放、左右各 156px 黑边）时最后一行压住角色约 48px 的问题；920px 仍保持 8px 间隙。
- 新增回归：smoke 93 项（`pixelTextInset` 精确值）、像素专项 12 项（760/920 文本与角色间距）。

## 1.2.2 — 小恐龙跳跃

- 删除「脚没抬够就把障碍物推到身后」的兜底：它会造成障碍物突然左移，看起来像瞬移。
- 跳跃改为按障碍物高度与宽度规划：`dinoJumpPlan(width, height, speed)` 计算滞空时间、重力、初速度与起跳提前量，保证整只恐龙（27px）在字符块通过期间都在其顶部之上。
- 回归：smoke 新增 1.2×3 组高度/宽度/速度的净空断言（94 项）。

## 1.2.1 — 折叠高度与卡片明暗

- 折叠不再只隐藏动画：根节点加 `data-collapsed`，折叠时 `min-height` 从 118px 收回头部 32px，再点展开恢复 118px。
- 去掉深色/浅色设置项与系统主题监听；卡片明暗由皮肤场景决定（`skinTone`）。小恐龙、机械工坊用浅色卡片，极光、矩阵、赛车、深海与六款像素主题用深色卡片。
- 设置页只保留外观与活动轨迹开关；旧 localStorage 里的 `theme` 字段会被忽略。
- 回归：smoke 93、pixel-engine 12、integration 含 32px 折叠与四种皮肤明暗断言。

## 1.2.0 — 六款主题接入（PIXEL-02 → PIXEL-07）

- 六款主题并行开发完成后统一集成到 `client.js`：交界地、生存协议、罪恶都市夜、西游神话、魔法学院、复仇者指挥中心；设置页从 8 项扩到 14 项，外观网格 4 列。
- 修复 680/760px 整数缩放留下的大面积 letterbox：`pixelViewport` 允许半档缩放（1、1.5、2），`pixelTextInset` 随实际缩放与 offset 计算文本右边界。
- 测试：smoke 93/93、integration 96 项、pixel-engine 12 项、六份主题测试 6–8 项各自全绿。
- 已知限制：`completed` 事件在 Dock 卸载前窗口极短，六款主题的完成动画主要靠 `tool_complete`/`answer` 触发验证；520px 下场景细节会被裁到中心。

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
