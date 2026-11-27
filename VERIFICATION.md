# 工作活动层验证报告

日期：2026-11-26
版本：0.8.3
环境：macOS 26（Darwin），DSH Desktop `0.2.2-rc.5`，profile `desktop`，插件按 `link:` 安装。

## 结论摘要

| 项目 | 状态 |
| --- | --- |
| DSH 数据字段是否真实存在 | **已核对源码**（下表逐项） |
| 分类与摘要的纯逻辑 | **自动化测试通过**（65 项） |
| 语法与注册 | **通过**（`node --check`、注册测试） |
| 版式与固定高度 | **预览工装通过**（假数据，仅版式） |
| 真实会话中的读取与识别 | **未完成**：GUI 需要登录窗口，macOS 屏幕录制权限未授予，窗口捕获全黑；没有绕过认证 |

因此本报告**不声称**「已在真实会话中验证」。真实会话里最后一步确认，需要重启 DSH 后在已登录窗口看下一轮；见文末。

## 一、DSH 数据来源（逐字段核对）

核对对象是当前安装包 `/Applications/DeepSeek Harness.app/Contents/Resources/app.asar/dsh/node_modules/@deepseek-ai/` 内的 TypeScript 源码。

| 数据 | 文件与符号 | 结论 |
| --- | --- | --- |
| 工具结果（结束时间、成功/失败、错误、参数、子调用） | `dsh-client-ui-conversation/src/client/contract/records.ts` 的 `ToolResultNode`：`time`、`callTime`、`isError`、`error?: {name, code, reason?}`、`args`、`subCalls` | 可读 |
| 运行中的工具（开始时间、turn、step） | 同文件 `PreparingToolCall` / `StartedToolCall` | 可读 |
| 工具参数 | `ToolArgs = PartialArguments`（`dsh-util-values`），读取 API `keys() / has() / text() / value()`；流式参数可能尚未完整 | 可读，按部分参数处理 |
| 工具节点 | `dsh-client-ui-chat/src/client/conversation-nodes/tool.ts`：`ChatNodeDataMap['tool-call'] = { root: ToolCallBlock }`；`isSettledTool(root)` 为 `'kind' in root` | 可读 |
| 节点 turn / step | `ChatConversationViewNode.location`（`kind: 'turn' | 'step'`，`location.turn.turn`、`location.step.step`） | 可读 |
| 当前流式思考 | `legacy.partial.blocks` 中 `kind: 'reasoning'` 的 `text` | 可读 |
| 运行中工具列表 | `legacy.runningCalls`（引用稳定，未变化时复用） | 可读 |
| 等待用户 | `SessionStatus.pendingInteraction`（`key/kind/sessionId`） | 只能判断「在等」；拿不到表单细节 |
| 轮次开始时间 | `legacy.turnTimings.get(turn).startTime` | 可读 |
| logprobs / 层数 / 注意力 | — | **不存在于会话快照**，不画 |

## 二、识别规则（实现与测试一致）

- 类别：读取 / 修改 / 执行 / 搜索 / 测试 / 其他。
- 先看工具名；`bash` 等终端工具**必须**再看 `command` 参数：命中 `npm|pnpm|yarn test`、`node --test`、`pytest`、`playwright test`、`cargo test|check|build`、`tsc`、`make` 等才归「测试」，否则归「执行」。`npm install`、`npm start`、`git status` 不算测试（有测试用例）。
- 摘要只取结构化参数：命令首行、文件名 `basename`、pattern、URL 主机名、子代理描述等；不拿 reasoning 里的自述当工具结果。
- 失败只来自 `ToolResultNode.isError` / `error`，不用关键词猜。
- 同一 `callId` 只记一条；跨 step 保留，跨 turn 由新 book 清空。
- 工具离开 `runningCalls` 但结果节点尚未到达的那一帧，活动先按「完成」收尾，避免假 spinner；这不是成功判定，只是收尾。

## 三、自动化测试

```
node --check client.js        # 通过
node --test test/smoke.mjs    # 45/45 通过
```

新增覆盖：

- `classifyTool`：read / grep / web_search / write / bash 执行 / bash 测试 / MCP 尾名 / 未知工具
- `toolDetail`：文件名、URL 主机、命令单行化与截断、无参工具为空
- `isTestCommand`：安装/启动/状态命令不误判
- `settledToolViews`：只收 `tool-call` 且已 settled 的节点，带 turn/step/callTime/time
- `advanceBook`：运行中创建、settled 后补真实起止时间、失败标记、callId 去重、跨 turn 清空
- `currentWork`：运行工具优先、失败覆盖、思考/回答/等待回落、等待用户确认优先

## 四、未完成项与建议动作

1. 重启 DSH（client bundle 只在启动时装配）。
2. 在任一真实会话里发一条会触发工具的消息，例如「读一下 README 再跑测试」。
3. 观察：标题是否出现「正在读取 / 正在测试」与文件名/命令；底部活动轨是否出现 1–4 条并带耗时；故意失败的命令是否标红；等待授权时是否显示「等待你的确认」。

如果任何一项与真实事件不符，请把那一段截图或文字发回，我按实际数据显示修正。

## 五、无法获取的信息（明确不做）

- 下一 token 概率、注意力、层数：会话快照没有，继续用真实文本驱动的矩阵/恐龙/赛车代替。
- 等待授权的具体内容：`pendingInteraction` 只有 key/kind，没有表单字段。
- 工具被中断的明确状态：`ToolResultNode` 有 `interrupted` 的是 assistant 节点，不是单个工具；当前按最后观测时间收尾。

## 六、ITERATION 02（Aurora / Matrix 动画层）

### 已执行

- `node --check client.js` 通过。
- `node --test test/smoke.mjs` 41/41 通过，新增 `matrixEnergy`、`auroraPalette`、`takeRealChar`（按序、文本增长、文本替换）用例。
- 动效探针（Playwright + headless Chromium 1208，harness 假数据，仅验证动画行为，不代表真实会话）：
  - Aurora：thinking 阶段 energy 从 0.69 升到 0.87，文本停止约 4s 后回落到 0.33；连续两帧像素不同，确认在动且会衰减。
  - Matrix：连续两帧 canvas 内容不同，确认雨滴在动；控制台无 pageerror。
- 预览：12 张场景重拍（aurora-thinking/dark/tools、matrix、dino、gauge、settings、collapsed、窄屏、插件详情页），无页面错误。

### 数据映射（实现）

| 视觉 | 数据 |
| --- | --- |
| Aurora 能量、光带速度/幅度、粒子 | `cps`（2.5s 窗口），attack 7.5 / release 1.15 |
| Aurora 色相 | phase：thinking / tools / answer / waiting，1.7s 平滑过渡 |
| Aurora 事件 | `stepAt` 扩散环、`lastStartAt` 聚拢、`lastDoneAt` 爆散、`lastFailAt` 红闪、answer 汇聚 |
| Matrix 行内容 | 真实 reasoning/answer 文本，按到达顺序横向成行，新行在底部 |
| Matrix 速度/亮度 | `cps` → energy |
| Matrix 事件 | 工具开始环形脉冲、完成亮线、失败红闪、Step 重排 |
| 远景装饰雨 | 固定 ASCII 字符集，独立于真实文本，更小更暗 |

### 未完成 / 限制

- 真实 DSH 会话尚未验证（GUI 需登录，屏幕录制权限未授予；不绕过认证）。重启 DSH 后请在真实会话确认：极光是否随输出加速/停止而增强/衰减，矩阵最新一行是否与思考文本一致、切换工具时是否有脉冲。
- 56px 高度下 Matrix 选择「可读的横向行 + 背景装饰雨」，而不是把单字打散到各列；如果更偏好经典竖列字符雨，可再切一版。

## 七、ITERATION 03（机械工坊 / 深海探测）

### 已执行

- `node --check client.js` 通过；`node --test test/smoke.mjs` 45/45 通过。
- 新增纯函数测试：`factoryStation`（读取/搜索→扫描、修改→压机、测试→检测、执行→传送带、other→null）、`deepAction`（搜索→声呐、读取→扫描、修改→记录、执行/测试→探测器、other→null）、`activeActivity`（运行中优先、否则最新）、六皮肤注册表。
- 预览：新增 factory / factory-dark / deepsea / deepsea-tools / factory-narrow / deepsea-narrow，与原有 12 张一起重建；无 pageerror。
- 人工检查 56px 与 520px 窄屏构图：机器轮廓、传送带、箱子里的真实字符、潜艇/声呐/探测器均可见。

### 数据映射

| 真实信号 | 机械工坊 | 深海探测 |
| --- | --- | --- |
| thinking / waiting | 待机灯慢闪，传送带低速 | 低速悬停、气泡 |
| reading / searching | 扫描工位（门架 + 扫描头 + 蓝光） | 扫描光束 / 声呐脉冲 |
| writing | 压机工位（冲头下压） | 数据记录光点 |
| executing | 电机加速、传送带提速 | 释放探测器 |
| testing | 检测工位（绿灯、屏幕） | 探测器检测 |
| completed | 工位绿闪、火花 | 探测器回收 |
| failed | 工位红闪 | 红色异常信号 |
| Step 变化 | 工位切换 | 声呐横扫 |
| cps | 传送带速度 | 潜艇推进、气泡频率 |

箱子上的字：按真实文本到达顺序从 `takeRealChar` 取，一个箱子一个字；深海右下角声呐读数是真实文本尾部 16 字。两者都不是随机装饰。

### 未完成 / 限制

- 真实 DSH 会话仍未验证：GUI 401、macOS 屏幕录制权限未授予，窗口捕获全黑；不绕过认证。需重启 DSH 后在已登录窗口确认六种外观都能切换、动画与真实事件对应。
- 深海探测的「数据记录」只画光点，不把文本写成海底发现；避免让装饰被误读为探索结果。


## 八、ITERATION VISUAL-01（Matrix 终端回廊）

### 已执行

- 清理重复定义：删掉后出现的旧 `MatrixSkin`（自带 rAF、不传事件 extras），只保留使用 `useCanvasLoop` 的那一份；`SKINS.matrix` 仍指向最终函数，未改注册方式与数据层。
- 重构为「终端窗 + 双层装饰雨 + 右侧命令列」：
  - 终端窗内是真实文本，按自然字距换行，最近三行从底部进入、向上滚动；最新行最亮、末 6 字近白，历史行渐暗。真实文本不再拆成定宽字符格，英文/数字/标点正常。
  - 雨是独立 Canvas：远/近两层，更小更暗，30fps 节流、`document.hidden` 暂停、`destination-out` 渐隐；不参与真实文本，不遮挡终端窗。输出停止后 `motion=0` 冻结，不再制造新字符。
  - 命令列只在有活动时出现，最多三行，显示真实工具名、命令/文件名摘要、状态符号与真实耗时；容器 ≤740px 隐藏。
  - CPS 拆分：`displayCps`（2.5s 采样、单桶爆发按均值且封顶 60、其余封顶 120）供 header；`animationCps`（attack 4.2 / release 1.05、上限 45）供 Canvas。
- 测试：`node --check client.js` 通过；`node --test test/smoke.mjs` 55/55。新增 10 项覆盖：Matrix 单一定义、事件 extras 传递、中文尾截、英文不拆散、真实/装饰隔离、跨 Step 累积、完成/失败状态、命令列更新、740 隐藏命令列、CPS 异常封顶与动画限幅。
- 预览（假数据，仅版式）：`preview/out/matrix.png`、`matrix-tools.png`、`matrix-before.png`（旧版同宽对比）。实测 800px 时 root 760 / 终端 558 / 命令列 168；680px 时 root 648 / 终端 624 / 命令列隐藏；520px 无横向溢出；面板高度恒为 120（含 1px 边框）。
- 预检查：`preview/shoot.mjs` 全场景重建无 pageerror。

### 未完成 / 限制

- 真实 DSH 会话仍未验证：需要重启以装配 0.8.2 的 client bundle，并在已登录窗口观察连续思考、多工具、失败工具与窄屏；本报告不声称已在真实会话确认。
- 装饰雨在静态截图中几乎是背景纹理，主要靠运动感知；若希望更明显的「雨幕」，需要再单独调参。
- 右侧命令列在 680–740px 之间隐藏，属于设计阈值；没有做 740px 附近的逐像素回归。


## 九、ITERATION VISUAL-02（Racing 街机追尾）

### 已执行

- 分支与基线：项目此前无 Git，本轮 `git init` 并提交基线 `a817648`（`snapshot before VISUAL-02 racing rework`），在 `visual-02-racing` 分支开发；`.gitignore` 排除 `node_modules/`、`preview/bundle.js`、`preview/out/`。
- 统一投影：新增 `raceProject(z,w,h)`、`raceLaneX`、`raceObstacleSize`、`raceSpeed`、`raceCarRect`、`raceFreeLane` 六个纯函数；`drawRace` 与后续绘制全部使用同一套坐标，不再写死分辨率。
- 重写 `drawRace(canvas, signals, cars)`：60/40 分栏；玩家 44px、对手 26px；真实文本增量 → 三车道路障（阴影/侧面/顶面/警示条/字符），每车道最多一块、同屏最多 2 块；ETA 提前 1.55s 变道，弹簧 64/13.5；30fps 节流、页面隐藏跳过、reduced-motion 静止；工具开始琥珀警示、完成通过脉冲、失败红闪、等待降速。
- 右侧真实思考区：深色渐变、14px 分隔渐隐、「真实思考」标签、底部两行、末 12 字暖金；窄屏按比例缩放。
- HUD：真实 `cpsShown` + 速度条；无数据时 `idle`；`animCps` 与展示值分离。
- 测试：`node --check client.js` 通过；`node --test test/smoke.mjs` **65/65**。新增 10 项：project 地平线与底部、宽度缩放、三车道对称、障碍尺寸连续、速度封顶、车辆不越界与 110:87、玩家/对手不重叠、空闲车道、1.55s 提前变道、统一投影/障碍上限/reduced-motion。
- 预览（假数据，仅版式）：`preview/out/race-920.png`、`race-800.png`、`race-680.png`、`race-tools.png`、`race-waiting.png`；面板高度恒 120。
- 公共布局依赖：`conversation.input.dock`（composer 上方）、`--dsh-composer-*` 宽度变量、`.tv-body` 64px、`.tv-rail` 22px；`.tv-race` 以 `height:64px; margin-bottom:-8px` 填满 body 到 rail。

### 未完成 / 限制

- 真实 DSH 会话截图未完成：需要重启装配 0.8.3 的 client bundle，并在已登录窗口跑连续输出、多工具、等待三种场景；本报告不声称已在真实会话验证。
- 路障仍是简化 3D 立方体，近看辨识度足够但不属于精细像素美术；对手车的避障决策是动画行为，不代表真实赛车操作。
- `prefers-reduced-motion` 的验证目前是源码断言 + 静止截图，未做逐帧回归。

## 十、ITERATION VISUAL-03（Aurora 极光天幕）

### 已执行

- 分支：从 `visual-02-racing` HEAD 拉出 `visual-03-aurora`，只改 Aurora 相关代码与文案；Matrix/Racing 未动。
- 重构 `drawAurora`：三层预渲染光幕（主/副/远）+ 星空，尺寸/主题/DPR 变化才重建；能量由 `auroraEnergy(cps, phase)` 驱动，相位色 0.55/s 平滑；事件层用 `auroraEventMix` 输出 step/start/done/fail/warm/waiting 六路独立包络。
- 重写 `AuroraSkin`：左侧 68% 两行真实文本 + 末 12 字近白高亮，右侧 150px 真实统计（推理/工具/输出 + 12 根节拍柱）；≤700px 隐藏信号列。
- 浅色主题单独调色：背景 `#e5eefc → #c9daf3`，幕帘 multiply 合成 + 深蓝着色，白色暗角降为 0.34/0.10；文字渐变 `#46597c → #0d1830`，fresh `#0f56c8`。
- 修复两个真实裁切问题：
  - `.tv-thought` 内 `<p>` 的浏览器默认 `margin:12px` 把第二行推出可视区，补 `margin:0`；
  - 文字渐变止于 92%，最后 8% 的 `background-clip:text` 没有背景，导致第二行底部字形透明；渐变改到 100%。
- 测试：`node --check client.js` 通过；`node --test test/smoke.mjs` **75/75**。新增 10 项：三层 spec、DPR≤2、缓存键、能量 floor/封顶、12 根柱、文本窗口、事件区分、浅/深背景、源码检查（离屏/30fps/hidden/reduced/no filter）、68%/150px/700px 布局。
- 性能探针（920px 面板、DPR 2、3.6s）：`tv-aurora-bg` 共 108 次绘制（约 30fps），长任务 0 个，canvas 1840×128（CSS 920×64），主线程无 >50ms 阻塞。
- 预览（假数据，仅版式）：`preview/out/aurora-thinking.png`（浅色 920）、`aurora-920.png`、`aurora-800.png`、`aurora-680.png`、`aurora-waiting.png`；面板高度恒 120。
- 面板实测（680/920）：root 120、body 64、aurora 64；文本块 37px 内两行完整，信号列在 680 隐藏。

### 未完成 / 限制

- 真实 DSH 会话仍未验证：需要重启装配 0.9.0 的 client bundle，并在已登录窗口确认连续输出、工具调用、等待三种场景；本报告不声称已在真实会话确认。
- 浅色幕帘的观感依赖屏幕与周围白底，静态截图中比深色更含蓄；若需要更强的「极光感」，可再提高幕帘 alpha 或增加一层暖色副幕。
- 光幕纹理的竖向条纹在 920px 下最清晰，680px 下会显得更稀；这是按宽度等比缩放的结果，未做逐像素回归。

## 十一、ITERATION VISUAL-04（集成与统一布局）

### 已执行

- 合并前审计：三分支的改动都已在 `visual-03-aurora` 当前树上（Matrix 改动早于 `git init`，包含在基线 `a817648`）；`client.js` 中每个皮肤只有一份定义（MatrixSkin 3170、DinoSkin 3416、GaugeSkin 3460、AuroraSkin 3497、FactorySkin 4190、DeepSkin 4205），无重复注册；`client.js` 无 `__tvDebug` / `console.log` / `debugger`。
- 统一骨架：新增 `--tv-h-card:118px`、`--tv-h-head:32px`、`--tv-h-body:64px`、`--tv-h-rail:22px`、`--tv-font-mono`、`--tv-motion:220ms`；`.tv-root` 设 `min-height`，`.tv-head` 改 `border-box` 并收到 32px；`.tv-body`、`.tv-rail` 改用 token。
- Rail：`activityTrail(book, 3)`；`ActivityRail` 接收真实 `total`，920 显示 3 条 +3，≤700 显示 2 条 +4；failed 增加红色虚线边框与 `!` 前缀，running 仍用品牌色脉冲，避免红色皮肤的 running 与 failed 撞色。
- 断点：容器 ≤700px 隐藏 cps、实时点、第三条活动；≤560px 隐藏耗时；520px 保留阶段、轮次·步数、核心文本与两个入口。
- 30fps 统一门限：`useCanvasLoop` 内 33ms 绘制门限；小恐龙自带 rAF 循环也加同样门限。rAF 仍按屏幕刷新调度，但不会每帧重绘。
- reduced-motion：Aurora 在 reduced 模式下能量直接取目标值、相位色不再缓动，保证画面静止；Matrix 保持静态一帧；Racing dt=0。
- 新增 `test/integration.mjs`（真实 React + harness + Playwright）：
  - 三皮肤 × 920/800/680/520：`root=118 / head=32 / body=64 / rail=22`、`scrollWidth <= clientWidth`、阶段文字非空；窄屏 cps/实时点隐藏、chip 保留。
  - rail：920 → 3 条 +3；680 → 2 条 +4；状态枚举只允许 running/done/failed。
  - 主题切换：三皮肤 Canvas 截图 sha1 前后不同，确认真实重绘。
  - reduced-motion：aurora/matrix 600ms 内两帧完全一致。
  - 连续切皮肤 3.9s：每 150ms 采样，Canvas 数始终 ≤1，结束 root=118，无 pageerror。
  - 结果 **32/32 通过**。
- 测试：`node --check client.js` 通过；`node --test test/smoke.mjs` **75/75**；`node test/integration.mjs` **32/32**。
- 性能（headless Chromium，920px、DPR2、3s，假数据）：
  - 全屏清屏/填充帧率：aurora 29.1、matrix 26.7、gauge 27.5、dino 29.5、factory 29.1、deepsea 28.7 fps。
  - 长任务 0；单 Canvas；堆增量 364–970KB。
  - 注：这是无头 + 假数据的测量，真实会话仍需用户机器观察。
- 预览：`preview/out/` 全量重拍无 pageerror；关键图为 `aurora-920/800/680/520`、`aurora-thinking`（浅色）、`aurora-waiting`、`matrix-920/680/520/light/tools`、`gauge-920/680/520/light/tools/waiting`、`rail-many-920/680`。
- 文档与版本：README 增 VISUAL-04，新增 `VISUAL-SPEC.md`、`VISUAL-CHANGELOG.md`；`package.json` 1.0.0；分支 `visual-03-aurora` 提交后快进合入 `main`。

### 真实 DSH 验证（2026-11-27 08:49）

- 版本：`package.json` 1.0.0，`client.js` mtime 2026-11-26 18:55；DSH 主进程 19377 启动于 2026-11-27 08:48:33，GUI `http://127.0.0.1:59430`，确认已加载新 bundle。
- 证据：`screencapture -x -l7474 /tmp/dsh-window.png` 成功，截图存 `preview/out/real-gui-1.0.0.png`；截图窗口标题为当前会话，面板出现在输入框正上方。
- 截图中所见（Matrix 皮肤，真实会话）：
  - Header：「正在操作 bash」+ 第 34 轮 · 第 5 步 + 58.5s + 120.0 字符/秒；右侧实时点、设置、折叠入口。
  - 终端窗：真实思考文本两行，最新行 `Let me capture and inspect.` 高亮并带光标。
  - 命令列：`bash · screencapture -x -L…`、`bash · ls -lt ~/Library/Lo…`、`compress · m05760-m05792 V…`，均为本会话真实工具调用，非假数据。
  - 面板宽度与输入框对齐，整体高度约 118px，未压住上方聊天内容。
- 观察项：展示 CPS 在高速流式时到达 120.0 上限（展示值封顶，符合规格中的异常处理；若希望显示「120+」可再调）。
- 说明：本次只覆盖 Matrix 皮肤的连续工具状态；六皮肤四状态矩阵尚未逐张补齐。

### 未完成 / 限制

- 六皮肤 × 四状态（连续思考、连续工具、等待、最终回答）的真实截图矩阵尚未补齐：已完成其中 1 张（Matrix/连续工具）。后续可让用户切换皮肤后逐张补，或写脚本点击切换。
- 性能数据来自 headless + 假会话；真实会话的 CPU/GPU、长会话内存增长需要在用户机器上观察。
- 520px 下 header 只有阶段、chip、设置与折叠；耗时与 cps 按设计隐藏，未提供悬浮提示。
- 六皮肤在 680px 左右的构图都经过截图检查，但未做 1px 级像素回归；后续改样式时以 `VISUAL-SPEC.md` 的断点与高度为准。
