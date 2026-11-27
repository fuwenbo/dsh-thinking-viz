# VISUAL-SPEC

dsh-thinking-viz 的统一视觉与布局契约。适用于全部十四种外观：极光（aurora）、矩阵（matrix）、小恐龙（dino）、赛车（gauge）、机械工坊（factory）、深海探测（deepsea）、两个像素引擎 Demo：像素实验室（pixel-lab）、像素森林（pixel-grove），以及 1.2.0 起的六款像素主题：交界地（pixel-elden）、生存协议（pixel-resident）、罪恶都市夜（pixel-neon）、西游神话（pixel-myth）、魔法学院（pixel-wizard）、复仇者指挥中心（pixel-avengers）。卡片明暗不再由用户设置决定，而是由皮肤声明的场景色调（`skinTone`）自动选择：小恐龙、机械工坊为浅色卡片，其余为深色卡片。像素主题仍遵守本契约的 118px 骨架、断点与数据真实性要求，内部构图由 `PIXEL-ENGINE-SPEC.md` 约定。

## 1. 卡片骨架

```
┌──────────────────────────────────────────────┐ 118px
│ Header  32px   状态灯 · 当前工作 · 轮次/步 · 耗时 · cps · 实时 · 齿轮 · 折叠 │
├──────────────────────────────────────────────┤
│ Body    64px   皮肤自己的构图（Canvas 为主）   │
├──────────────────────────────────────────────┤
│ Rail    22px   最近真实活动（类别 · 摘要 · 时长 · 状态）│
└──────────────────────────────────────────────┘
```

- 展开高度固定在 `--tv-h-card`（118px），三块分别是 `--tv-h-head` 32、`--tv-h-body` 64、`--tv-h-rail` 22；只在模型工作时出现，空闲时为 `null`。折叠时根节点带 `data-collapsed='1'`，高度收回头部 32px，展开恢复 118px。
- 宽度沿用 composer 变量：`min(920px, calc(100% - 2*side-clearance - 4*dock-inset))`，不另设宽度。
- 圆角 `--dsw-radius-lg`；背景 `--dsw-specific-menu`；边框 0；`backdrop-filter: var(--dsw-menu-backdrop-filter)`。
- 面板不得因为内容变长而改变高度；Body 内部由皮肤自己裁切或淡出。

## 2. Header

从左到右：状态灯 / 阶段名 / 当前工作标题 + 参数摘要 / 轮次·步数 chip / 耗时 / 真实 cps / 实时点 / 齿轮 / 折叠。

信息层级：**状态 > 轮次·步数 > 耗时 > 辅助（cps、实时点）**。窄容器依次隐藏辅助与耗时，阶段名与 chip 不隐藏。

- 阶段色跟随皮肤：极光蓝紫、矩阵绿、赛车红、工坊琥珀、深海青。
- `title` 只来自真实活动或真实阶段，不根据 reasoning 推测「完成了什么」。
- 耗时只认真实 `turnTimings.startTime`；取不到就不显示。

## 3. Body

### 极光 Aurora（68% / 150px）

- 左侧 68%：最近两行真实文本，底部对齐；`.tv-text` 用 `-webkit-line-clamp: 2`，超长以 `…` 收尾。
- 文字渐变从顶部 `--tv-aurora-text-top` 到底部 `--tv-aurora-text-bottom`，末 12 字 `--tv-aurora-fresh`。
- 右侧 150px：12 根真实节奏柱 + 推理/工具/输出三列统计；1px 左分隔线。
- 光幕：3 层离屏纹理（蓝主/青副/紫远），DPR≤2；每帧只 tint + 位移；事件环与暖色叠加在 0.6–1.6s 内收束。
- 浅色主题使用 multiply 合成，背景 `#e5eefc → #c9daf3`，不是反色。

### 矩阵 Matrix（终端窗 + 命令列）

- 左侧终端窗：`tty0` 角标、1px 低透明绿边、近实底；真实文本按自然字距排 3 行，最新行最亮，末 6 字近白。
- 窗外是独立装饰雨 Canvas：远/近两层、低亮度、9px 换字、停止后冻结；不得混入真实文本。
- 右侧命令列 168px：最近 3 条真实活动（`$` 运行 / `✓` 完成 / `x` 失败 + 名称 + 摘要 + 时长）；空活动不显示列。
- 宽度 <740px 隐藏命令列；Matrix 固定深色。

### 赛车 Racing（60% / 40%）

- 左侧 60% 追尾赛道：固定深色 palette、`raceProject(z)` 单点透视、路肩/虚线/速度划痕；玩家 44px、对手 26px；同屏最多 2 块字符路障，每车道最多一块。
- 左下 HUD：真实 `cpsShown` + 56px 速度条；无数据时显示 `idle`。
- 右侧 40%：深色底、左侧 14px 渐隐、顶部「真实思考」标签、底部最近两行、末 12 字暖金。
- `tools` 阶段路面琥珀警示；`lastDoneAt` 通过脉冲；`lastFailAt` 红闪；`waiting` 速度降到 12。

### 小恐龙 / 工坊 / 深海

构图各自独立，但同样限定在 64px Body 内；真实字符只进入恐龙障碍、工坊箱子、深海记录点，装饰元素不冒充真实数据。

## 4. Activity Rail

- 最多 3 条（920），680 及以下 2 条，超出显示 `+N`；`+N` 的基数来自真实活动总数，不由可见条数推断。
- 每条：状态点、类别·摘要、真实耗时；`running` 用品牌色脉冲、`done` 灰点、`failed` 红色虚线边框 + `!` 前缀，避免与红色皮肤的 running 混淆。
- 状态只来自 `RunningToolCall` / `ToolResultNode`；离开运行集且无结果的活动按完成收尾，不显示假 spinner。
- Matrix 用右侧命令列承载同一份活动，Rail 保留 22px 空占位，防止高度跳动。

## 5. 响应式

| 面板宽度 | 行为 |
| --- | --- |
| 920 | 完整：文本两行、cps、实时点、耗时、3 条活动 |
| 800 | 正常：同上，文本与信号列按比例收缩 |
| 680 | 隐藏 cps、实时点；活动降到 2 条；极光隐藏信号列；矩阵隐藏命令列 |
| 520 | 隐藏耗时；保留阶段、轮次·步数、核心文本、折叠/设置 |

所有断点用 `@container`（容器是 `.tv-root`），不用 viewport 媒体查询。验收时用 DOM 实际高度，不看 CSS 声明：展开 `root=118 / head=32 / body=64 / rail=22`，折叠 `root=32`，`scrollWidth <= clientWidth`。

## 6. 主题

- 深色：`--tv-bg #0b0f1a`、`--tv-fg #e9eef8`、`--tv-dim #8a97ad`、`--tv-line rgba(255,255,255,.10)`。
- 浅色：`--tv-bg #f5f7fb`、`--tv-fg #1b2333`、`--tv-dim #5d6b80`、`--tv-line rgba(15,23,42,.10)`。
- Matrix 在浅色宿主里仍是深色终端；Racing 固定深色舞台，但右侧栏文字与卡片边框跟随宿主。
- 切换主题后 Canvas 必须重绘：Aurora 用 `theme` 进缓存键；Matrix/Racing 在 draw 内读主题或固定 palette。

## 7. 动画与性能

- 统一绘制上限 30fps（`useCanvasLoop` 与恐龙循环共用 33ms 门限）；rAF 仍按屏幕刷新醒着，但不会每帧重绘。
- Canvas 离屏预渲染、DPR 上限 2；不在 draw 里创建渐变以外的大对象。
- 页面 `document.hidden` 时跳过绘制；`prefers-reduced-motion` 时 Aurora/Matrix 静态一帧，Racing 停止位移，仍保留阶段色与文字。
- 实测（headless，920/DPR2，3s）：皮肤 clear/fill 帧率 27–30fps，长任务 0，单 Canvas，堆增量 <1MB。

## 8. 数据真实性底线

1. 思考文本只来自 `partial.blocks[kind=reasoning]`，跨 Step 累积，跨 Turn 清空。
2. 工具活动只来自 `runningCalls`、partial 的 `tool-call`、Chat 节点里 settled 的 `tool-call`。
3. 成功/失败只来自 `ToolResultNode.isError`，不从文字推断。
4. cps 是真实字符增量的分桶采样；展示值 `cpsShown` 与动画值 `animCps` 分离，header/HUD 只显示前者。
5. 统计（推理/工具/输出）只数真实数据；无数据时显示空状态或 `0`。
6. `waiting`、`completed`、`failed` 是不同状态，不共用「运行中」样式。

## 9. 已知边界

- 插件无法拿到 logprobs、层数、注意力；不画这些。
- 真实 DSH 截图依赖已登录窗口与屏幕录制权限；preview 只做版式自查。
- `.tv-root` 与对话区是同一 flex 列的兄弟，面板高度会缩小对话可视区，不是浮层遮挡。
