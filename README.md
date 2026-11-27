# dsh-thinking-viz

模型干活的时候，在输入框正上方展开一条**实时思考视图**：正在想的文字、思考的节奏、第几轮第几步、已经调了哪些工具、本轮跑了多久，都是真的；没有思考块可读时如实显示「等待模型」，不拿假数据凑数。0.6.0 起还显示一层**工作活动**：当前正在读取/修改/执行/搜索/测试什么，以及最近 4 条真实工具活动及耗时。

提供十四种外观：极光（平静流）、矩阵（全幅数字雨）、小恐龙（像素恐龙字符跑酷）、赛车（追尾视角、双车竞速躲避字符）、机械工坊（像素流水线）、深海探测（声呐与潜艇）、两个引擎 Demo——**像素实验室**（PixelLab）与**像素森林**（PixelGrove），以及 1.2.0 起的六款像素主题：**交界地**（Elden Ring）、**生存协议**（Resident Evil）、**罪恶都市夜**（GTA VI）、**西游神话**（Black Myth）、**魔法学院**（Wizarding World）、**复仇者指挥中心**（Avengers）。像素外观由内置的轻量 Pixel Theme Engine 驱动；后续主题只需写素材与配置，不改数据层。卡片明暗由当前外观的场景背景自动决定，不再需要手动切换深色/浅色。不跑会话时，也能在「插件 → @local/dsh-thinking-viz 详情页」直接改这些设置。1.0.0 起所有外观共用同一套 118px 卡片骨架与 30fps 绘制上限，见 `VISUAL-SPEC.md`。

![矩阵外观：全幅数字雨 + 真实思考文本 + 右侧命令列](docs/matrix.png)

## 它显示什么

| 区域 | 数据来源 | 说明 |
| --- | --- | --- |
| 阶段 | `running`、`legacy.partial`、`legacy.runningCalls` | 等待模型 / 思考中 / 调用工具 / 组织回答 |
| 轮次·步数 | `partial.turn`、`partial.step`，跨 step 时由插件累积 | 第 N 轮 · 第 M 步；等待态没有真实数字时不显示 |
| 思考流 | `partial.blocks` 中 `kind === 'reasoning'` 的 `text` | 逐块累积；最新内容高亮，停止 1.2s 后取消高亮 |
| 节奏 / 脉冲 | 思考文本每次增长的字符数，用真实到达时间分桶 | 停顿时归零，不是装饰性循环动画 |
| 矩阵字符 | 雨幕上按到达顺序拼接的真实文本（自然字距）+ 半角片假名装饰雨 | 真实文本不拆分、不补空格；装饰雨不混入文本，停止后回落到低速环境雨 |
| 小恐龙 | 输出字符/秒 → 地面速度；障碍高度 → 跳跃弧线（滞空按整块宽度反推） | 跑者是像素恐龙素材（`assets/dino-runner.png`，30px 高）；障碍由 1–3 个真实字符拼成高低不一的字符块，跳过一块＝模型写出一个字。跳跃不再推动障碍：起跳点与滞空时间按障碍高度、宽度和当前速度计算，保证整只恐龙从字符块上方过去 |
| 赛车 | 输出字符/秒 → 路面滚动速度与 HUD 速度条；真实字符 → 三车道路障；右侧同一份实时思考文本 | 街机追尾，赛道占左 60%、思考流占右 40%；固定 `raceProject(z)` 单点透视，玩家车 44px、对手车 26px，每轮从三张像素车（911 / F40 / Diablo）随机抽两辆；障碍是带阴影、顶面与警示条的路障，近大远小、每车道最多一块、同屏最多 2 块，保证始终有逃生车道；变道按 ETA 提前约 1.55s 决策，弹簧过渡；HUD 展示真实 `cpsShown`，动画速度用单独限幅值，不冒充真实速率 |
| 机械工坊 | 工具类别 → 工位（读取/搜索=扫描、修改=压机、测试=检测、执行=传送带）；cps → 传送带速度；真实字符 → 箱子上的字 | 三台机器与电机只在对应工具运行时点亮；箱子里的字是当前思考/回答文本按到达顺序取的，不额外造字 |
| 深海探测 | 工具类别 → 声呐/扫描/记录/探测器；cps → 潜艇推进与气泡；Step 变化 → 扫描脉冲 | 潜艇悬停、声呐、探测器位置是动画；真实文本只用于「数据记录」的光点与右侧本来的思考流 |
| 像素实验室 | phase / Step / 工具状态 → idle / action / success / error；真实文本叠在左侧 | 引擎 Demo：六层场景、24×32 角色 sprite、控制台与地砖背景；角色动作由真实事件驱动，不按装饰循环自播成功/失败 |
| 像素森林 | 同上 | 同一套引擎的第二个主题：月亮、树线、篝火与萤火虫；验证只换素材/配色/图层就能接入 |
| 当前工作 | 当前运行工具 → 最近失败工具（20s 内）→ 真实 reasoning → 等待 | 标题如「正在读取」「正在执行」「正在测试」，后面跟真实参数摘要（文件名 / 命令） |
| 活动轨迹 | `legacy.runningCalls`、partial 的 `tool-call`、Chat 快照里的 settled `tool-call` 节点 | 按 `callId` 去重；最近 4 条，含类别、参数摘要、状态与真实耗时；超过 4 条显示 `+N` |
| 工具结果 | `ToolResultNode.isError` / `error.reason` / `time` | 失败标红；结束时间取结果节点时间，不猜 |
| 阶段计数 | 推理字符数 / 工具数 / 回答字符数 | 回答阶段显示真实回答片段 |
| 耗时 | `turnTimings.get(turn).startTime` | 只有真实开始时间才显示；取不到就不显示，不拿挂载时刻冒充 |

面板高度固定约 118px（标题 32 + 主体 64 + 活动轨 22），思考、工具、回答阶段不会因为内容长短忽高忽低；主体内部按皮肤裁切，不会把输入框顶下去。

工具执行期间 `partial` 会短暂变成 `null`，此时保留上一段思考文本；思考跨 step 重新开始时，新的块以段落形式接在后面，不会覆盖前文。跨轮（turn 变化）则自动清空，不会把上一轮的思考带进下一轮。轮次已经收尾、而会话的 `running` 尚未清除的那一小段，面板会立即隐藏，不显示「等待模型」。

## 设置

有两个入口，读写同一份设置：

1. **运行中**：面板右上角齿轮，在面板内展开设置区，不弹窗、不遮输入框。
2. **常驻**：插件管理里打开 `@local/dsh-thinking-viz` 的详情页，描述下方有「思考看板设置」。它会通过 `plugins.detail.section` 槽只在本包详情页出现，别的插件页不渲染。

可设置：

- 外观：极光 / 矩阵 / 小恐龙 / 赛车 / 机械工坊 / 深海探测 / 像素实验室 / 像素森林 / 交界地 / 生存协议 / 罪恶都市夜 / 西游神话 / 魔法学院 / 复仇者指挥中心（14 张卡，点一下立即生效：设置区自动收起、折叠的面板会展开，马上能看到动画）
- 卡片明暗：跟随外观场景（小恐龙、机械工坊为浅色卡片；极光、矩阵、赛车、深海与六款像素主题为深色卡片）
- 显示活动轨迹：开 / 关（旧键仍兼容，控制第三条活动轨的显隐）

设置存在 `localStorage` 的 `dsh-thinking-viz:settings:v2`；折叠状态存在 `dsh-thinking-viz:collapsed:v2`，首次使用默认展开。两处入口通过 `dsh-thinking-viz:settings` 自定义事件与 `storage` 事件即时同步。

## 工作活动层（ITERATION 01）

活动是独立于皮肤的数据层，所有皮肤共用同一份 `book.activities`，不由皮肤各自解析工具事件。每条活动：

```js
{
  callId, name,
  category,   // reading | writing | executing | searching | testing | other
  detail,     // 文件名 / 命令 / pattern / URL，一行，来自真实参数
  status,     // running | completed | failed
  startedAt, endedAt, step, subCount, errorText
}
```

### 数据来源与可靠性

| 字段 | DSH 来源 | 可靠性 |
| --- | --- | --- |
| callId、工具名 | `RunningToolCall.callId/name`、partial 的 `{kind:'tool-call', callId, name}`、`ToolResultNode.callId/name` | 已确认可读 |
| 参数 | `PreparingToolCall.args` / `ToolResultNode.args`（`PartialArguments` 的 `keys/has/text/value`） | 已确认可读；流式参数可能不完整 |
| 开始时间 | `ToolResultNode.callTime`；运行中取事件 `time` | 已确认；缺失时退回首次观测时间 |
| 结束时间 | `ToolResultNode.time` | 已确认 |
| 成功 / 失败 | `ToolResultNode.isError`、`error.reason/name` | 已确认 |
| 子调用 | `ToolResultNode.subCalls` | 已确认可读（当前只记数量） |
| 等待用户 | `SessionStatus.pendingInteraction` 是否存在 | 已确认；只能判断「在等」，拿不到具体表单内容 |
| turn / step | `partial.turn/step`、`runningCalls`、`ChatNode.location.turn/step` | 已确认 |
| 工具结果正文 | `ToolResultNode.content` | 可读，但本版不解析，避免把结果文本当活动 |
| logprobs / 层数 / 注意力 | — | **无法获取**，不画 |

### 分类规则

优先用工具名 + 结构化参数，`bash` 不按工具名直接算测试：

- `read` / `read_image` / `list` 等 → 读取
- `write` / `edit` / `apply_patch` 等 → 修改
- `grep` / `glob` / `web_search` / `web_fetch` 等 → 搜索
- `bash` / `shell` / `terminal` 等：命令命中 `npm|pnpm|yarn test`、`node --test`、`pytest`、`cargo test`、`tsc`、`make` 等 → 测试；否则 → 执行
- `subagent`、`todo_write`、`present`、`plugin_manager`、MCP 未识别工具 → 其他

标题不预测下一步，只描述已发生的事；工具失败后 20 秒内当前工作显示「工具出错」和真实错误摘要，之后回落到思考/等待。工具离开 `runningCalls` 但结果节点还没到的那一帧，活动先按「完成」收尾，不长时间挂着假 spinner。

### 布局

仍固定约 118px，不因新增信息变高：

1. 标题行：当前工作标题 + 参数摘要、轮次/步数、真实耗时、字符速率、设置/折叠
2. 主体 64px：原来的皮肤动画
3. 活动轨 22px：最近 4 条活动（类别 · 摘要 · 状态 · 耗时），超出显示 `+N`；关掉「显示活动轨迹」时整条隐藏

## 动画状态映射（ITERATION 02）

Aurora 与 Matrix 的每一帧都由本次会话的真实数据驱动：字符速度 `cps`（2.5s 滑动窗口的字符增量）、当前阶段、以及工具/步骤事件的时间戳。没有独立的「循环动画」在假装模型还在输出——文本停止后能量会自然回落。

### 极光 Aurora

| 视觉 | 数据来源 | 停止输出时 |
| --- | --- | --- |
| 光带亮度、起伏幅度、流速、幕帘浓度 | `cps` → 能量（0..1，attack 7.5 / release 1.15） | 约 1–2s 内回落到低能量，光带变细变慢 |
| 色相 | 阶段：思考蓝紫 / 工具青绿 / 回答暖金 / 等待暗蓝 | 保持当前阶段色 |
| 粒子数量与速度 | 能量 | 逐渐减速 |
| Step 光波、工具开始聚拢、完成爆散、失败红闪 | `stepAt`、`lastStartAt`、`lastDoneAt`、`lastFailAt` | 单次事件，有明确起止 |
| 回答阶段光带汇聚 | 阶段切换到 `answer` | 1.6s 内完成 |

### 矩阵 Matrix

- 主视图是**整幅数字雨**：黑绿底、逐列下落、亮头拖尾，字形来自半角片假名、数字与符号（不含真实文本用到的中文字符），覆盖整个 64px 主体。没有独立「终端卡片」边框，雨就是背景本身。
- 真实思考/回答文本直接叠在雨上：最近三行从底部进入、向上滚动，最新一行最亮，末 6 字接近白绿，历史行依次变暗；靠左侧渐变暗层与文字阴影保证可读，文本按自然字距显示，不拆成字符格、不插空格。
- 雨速与亮度由真实 `cps` 驱动；方向切换、工具开始 / 完成 / 失败与 Step 变化分别触发增亮、亮线、红闪与扫描线；停止输出后雨速回落到低速环境雨，但不会产生新的「真实字符」。
- 右侧命令列只在有活动时出现，最多三行：真实工具名、命令/文件名摘要、状态符号与真实耗时；容器宽度 ≤740px 时整列隐藏。数据全部来自统一活动层，不用 reasoning 推断成功。
- CPS 拆成两个值：header 显示 2.5s 采样并做异常封顶的「展示值」，Canvas 雨速使用平滑限幅的「动画值」，两者不互相冒充。
- `prefers-reduced-motion` 下只画一帧静态数字雨，不播放滚动与事件闪烁。

矩阵同样不改变面板高度（118px = 32 header + 64 body + 22 rail），窄屏只隐藏命令列；`prefers-reduced-motion` 下 Canvas 降到约 2fps 且不播放扩散/闪烁事件。

## 皮肤事件映射（ITERATION 03）

机械工坊与深海探测同样只消费统一活动层，不各自解析工具事件。

| 真实信号 | 机械工坊 | 深海探测 |
| --- | --- | --- |
| thinking（无工具、有推理） | 待机灯慢闪，传送带低速 | 低速悬停、气泡 |
| reading / searching | 扫描工位亮起，抓取箱进扫描 | 扫描光束 / 声呐脉冲 |
| writing | 压机工位亮起，冲头下压 | 数据记录光点 |
| executing | 电机加速、传送带提速 | 释放探测器 |
| testing | 检测工位亮起，指示灯变绿 | 探测器检测 |
| completed | 工位绿色反馈、火花扩散 | 探测器回收 |
| failed | 工位红闪、警示 | 红色异常信号 |
| Step 变化 | 工位切换 | 声呐横扫 |

无法可靠映射的类别（如 `other`）保持待机/巡航，不触发具体生产或探索动作。字符速度只影响传送带/潜艇速度，不影响「做出了什么」；箱子和探测器上的字来自真实文本，不额外生成。

## 安装

### 从 Git 克隆（推荐）

```bash
git clone https://github.com/fuwenbo/dsh-thinking-viz.git
```

然后：

1. 完全退出 DSH；
2. 重新打开 DSH → **插件（Plugins）→ Add plugin / 安装 bundle** → 选择克隆下来的 `dsh-thinking-viz` 文件夹；
3. 再完全退出并重开一次 DSH（Client 半边只在启动时装配）；
4. 打开任意会话发一条会思考的消息，输入框上方就会出现面板。

更新：`git pull` 后重启 DSH 即可。

### 压缩包

从 GitHub Releases 下载 `dsh-thinking-viz-1.2.2.zip`，解压到长期保留的目录，同样用 **Add plugin** 选择该目录，然后重启。

### 开发

```bash
node --check client.js
node --test test/smoke.mjs        # 94 项
node preview/build.mjs            # 预览工装（需要 /tmp/tv-preview 的 react/esbuild）
node test/integration.mjs         # 102 项，需要 Playwright
node test/pixel-engine.mjs        # 12 项，需要 Playwright
```

维护者也可以直接在本机用：

```bash
# plugin_manager action=install_bundle target=<本目录绝对路径>
```

安装后设置有两个入口：面板右上角齿轮；或 **插件 → @local/dsh-thinking-viz 详情页** 的「思考看板设置」。

## 为什么不做「概率 / 层数 / 注意力」

原 `llm-thinking-viz` 网页版直连模型接口，能拿到 `logprobs`，所以能画下一 token 概率。DSH 的会话快照只提供**已经生成的文本**，不暴露 logprobs、层数或注意力权重；硬画这些只能是假动画，与「和真实思考内容一致」相冲突，因此这一版只呈现会话里真实存在的信号，矩阵、小恐龙与仪表盘也都由真实字符增量驱动。

## VISUAL-02：Racing 追尾重构

Racing 不再是简单的「透视赛道 + 徽章」，而是一个完整的街机追尾小场景，并且只使用会话里真实存在的信号：

- **投影**：所有元素共用 `raceProject(z, width, height)`；地平线在主体顶部附近，路面从 `halfTop` 线性展开到 `halfBottom`，车、障碍、车道线都按同一个 z 计算，不写死 920/800/680 的分辨率。
- **玩家/对手**：玩家车固定近景中央车道，对手车在 z≈0.46 的远景；两车都按 `pickRaceLane` + ETA 决策变道，对手的目标车道会避开玩家当前车道。车只用三张真实素材，不伪造名次或撞车。
- **障碍**：字符来自真实思考/回答文本的增量（跳过空白），每个障碍一块真实字符，画成带阴影、侧面、顶面、琥珀顶边与警示条的路障；每车道最多一块、同屏最多 2 块，保证总有一条空车道。
- **右侧**：40% 深色栏，顶部「真实思考」标签，底部最近两行真实文本，末 12 字暖金高亮；与赛道用 1px 分隔线 + 14px 渐隐过渡。
- **HUD**：左下角药丸显示真实 `cpsShown` 与 56px 速度条；`cpsShown` 经 `displayCps` 采样并封顶，动画用的 `animCps` 单独 attack/release 限幅；无有效数据时显示 `idle`，不画假速度。
- **事件**：`phase === 'tools'` 路面琥珀警示；`lastDoneAt` 通过脉冲；`lastFailAt` 红闪；`waiting` 速度降到 12；Step 变化清空并重建障碍。开始/完成/失败不混用。
- **性能**：Canvas 30fps 节流，页面隐藏时跳过；`prefers-reduced-motion` 时 dt=0（画面静止，仍保留状态反馈）；不新增依赖。

预览（假会话，只做版式自查）：`preview/out/race-920.png`、`race-800.png`、`race-680.png`、`race-tools.png`、`race-waiting.png`。真实 DSH 会话截图仍需重启后在已登录窗口确认，本轮不声称已做真实验证。

## VISUAL-03：Aurora 极光天幕

Aurora 从「四条正弦光带」改成一块有纵深的极光天幕，仍然只画会话里真实存在的信号：

- **三层景深**：远景星空（预渲染星点，缓慢呼吸）、中景三条厚光幕（蓝主 / 青副 / 紫远），三条的横向位置、倾斜、波动幅度、漂移速度与透明度都不同；主幕最清晰，远幕最柔。光幕是带竖向条纹与亮边的预渲染纹理，不再每帧调用 blur/filter。
- **离屏缓存**：尺寸、主题或 DPR 变化才重建纹理；DPR 上限 2，缓存键 `auroraCacheKey(width, height, dpr, theme)`；每帧只做着色、位移与合成。
- **真实文本**：左侧 68% 放最近两行真实思考/回答，底部对齐、最新文本最亮、末 12 字近白高亮；文字使用渐变裁切，最新行不会被历史行冲淡。长文本取尾部 360 字，按 `Array.from` 安全切分。
- **右侧信号列**：150px，低存在感，显示真实推理字数、工具数、输出字数与 12 根节拍柱（由真实字符增量分桶）；容器 ≤700px 隐藏，优先文本。
- **能量与相位**：`auroraEnergy(cps, phase)` 把真实字符速率映射成亮度/幅度/漂移速度；thinking 低–中、tools 向右轻微聚拢、answer 亮度提高并带暖色、waiting 逐渐平静；工具开始/完成/失败、Step 切换、进入回答各有独立的 0.6–1.6s 包络，开始与完成、失败不混用。
- **性能**：Canvas 30fps 节流，页面隐藏跳过绘制，`prefers-reduced-motion` 下取消漂移/粒子/事件动画、只保留静态三层光幕与文字；不新增依赖。
- **测试**：当时新增 10 项，累计 75 项；覆盖三层 spec、DPR≤2、缓存键、能量 floor/封顶、12 根柱、文本窗口、事件区分、浅/深背景、源码检查（离屏/30fps/hidden/reduced/no filter）与 68%/150px/700px 布局。

预览（假会话，只做版式自查）：`preview/out/aurora-920.png`、`aurora-800.png`、`aurora-680.png`、`aurora-waiting.png`。真实 DSH 会话截图仍需重启后在已登录窗口确认。

## VISUAL-04：集成与统一布局

VISUAL-01/02/03 三条分支的改动最后收进当前分支，统一成一套骨架，而不是三套各自为政的卡片：

- **高度**：`--tv-h-card:118px`、`--tv-h-head:32px`、`--tv-h-body:64px`、`--tv-h-rail:22px`；`.tv-root` 设 `min-height`，Header 改用 border-box，八皮肤实测都是 118 / 32 / 64 / 22，没有因内容变长而增高。
- **Header**：状态灯、当前工作与参数摘要、轮次·步数 chip、耗时、cps、实时点、齿轮、折叠；层级固定为状态 > 轮次/步 > 耗时 > 辅助。
- **Rail**：统一显示最近 3 条真实活动；窄容器 2 条；`+N` 按真实总数计算。failed 用红色虚线边框 + `!` 前缀，running 用品牌色脉冲，红色皮肤的 running 不会再和 failed 撞色。Matrix 仍用右侧命令列承载同一份活动，Rail 保留 22px 空位。
- **断点**：容器 ≤700px 隐藏 cps、实时点、第三条活动，≤560px 隐藏耗时；520px 仍保留阶段、轮次·步数与核心文本。
- **卡片明暗**：由场景决定，不读系统主题。Aurora/Matrix/Racing 固定深色；Dino/Factory 为浅色卡片；切换外观时整张卡片同步换色。
- **性能**：所有皮肤共用 30fps 绘制门限；实测（920/DPR2、3s）clear/fill 帧率 27–30fps、长任务 0、单 Canvas、堆增量 <1MB；页面隐藏与 `prefers-reduced-motion` 分别降载/静止。
- **测试**：94 项 smoke + 102 项 integration + 12 项像素专项；`VISUAL-SPEC.md` 记录契约，`VISUAL-CHANGELOG.md` 记录每次迭代与验收状态。

## PIXEL-01：Pixel Theme Engine

1.1.0 在 `client.js` 内加了一层很薄的像素主题引擎：逻辑分辨率画布（半档缩放、DPR≤2、关闭平滑）、六层场景、Sprite Sheet 帧动画、11 类真实事件适配、主题注册表与校验。它不新增依赖、不改会话数据、不影响原有六种皮肤。1.2.0 起六款主题全部走这套引擎接入。

- 两个可运行 Demo：`pixel-lab` 与 `pixel-grove`，场景 448×32，角色 24×32 四行 sprite sheet，背景 448×32 预渲染；
- 引擎 API、生命周期与接入示例见 `PIXEL-ENGINE-SPEC.md`；
- 素材尺寸、sheet 规范与内嵌方式见 `PIXEL-ASSET-GUIDE.md`；
- 事件如何从真实 signals 推导、去重与节流规则见 `PIXEL-EVENT-MAPPING.md`；
- 本轮改动与已知限制见 `PIXEL-CHANGELOG.md`。

### 1.2.0：六款主题（PIXEL-02 → PIXEL-07）

| 外观 | id | 场景 | 角色/主体 | 事件映射 |
| --- | --- | --- | --- | --- |
| 交界地 | `pixel-elden` | 雾锁王城、黄金赐福 | 褪色者骑士 | thinking 微光呼吸；工具开始赐福聚集；完成扩散；失败红闪 |
| 生存协议 | `pixel-resident` | 黑暗实验室、绿色 CRT | 生存者 | 工具开始终端滚动；完成绿灯；失败警报 |
| 罪恶都市夜 | `pixel-neon` | 霓虹海滨、跑车与 GPS | 跑车 + 驾驶员 | thinking 怠速；工具开始起步；完成落地；失败双闪 |
| 西游神话 | `pixel-myth` | 雾锁群山、古寺孤灯 | 持杖行者 | thinking 云气；工具开始金光；完成钟声波纹；失败暗红 |
| 魔法学院 | `pixel-wizard` | 烛光图书馆、翻开的魔法书 | 学徒 | thinking 书页微光；工具开始魔杖亮起；完成星屑；失败暗紫 |
| 复仇者指挥中心 | `pixel-avengers` | 全息战术地图、能量核心 | 值守指挥官 | thinking 地图扫描；工具开始核心增亮；完成环扩散；失败红警 |

六款主题与两个 Demo 共用 `PIXEL_CLIPS`、`PIXEL_EVENT_MAP` 与 118px 骨架；`themes/<slug>/` 里的 `manifest.json`、`fragment.js`、`mount.js` 记录接入方式，`tools/integrate-theme.mjs` 负责把素材与注册片段注入主线。主题分支仍在 `../dsh-thinking-viz-themes/<slug>` 保留。

## 结构

| 文件 | 作用 |
| --- | --- |
| `client.js` | Client 半边：dock 组件、详情页设置区块、十四种皮肤、像素主题引擎、累积/分桶/工具状态与样式 |
| `index.js` | Host 半边，空实现（无服务/工具/路由） |
| `cordis.patch.yml` | bundle 补丁，插入 `@local/dsh-thinking-viz` 一行 |
| `locale/*.json` | 插件市场里显示的名称与描述 |
| `test/smoke.mjs` | 纯逻辑与注册测试（`node --test`，94 项） |
| `test/integration.mjs` | 集成验收：四档宽度、rail、皮肤明暗、折叠高度、reduced-motion、切换（Playwright，102 项，覆盖 11 个皮肤） |
| `test/pixel-engine.mjs` | 像素引擎专项：渲染、动画推进、680px、浅色、760/920 文本避让角色、reduced-motion、14 卡设置（Playwright，12 项） |
| `preview/` | 视觉预览工装（真实 React + 假数据），只用于排版自查 |
| `VISUAL-SPEC.md` | 所有皮肤共用的卡片骨架、断点、主题、性能与数据真实性契约 |
| `VISUAL-CHANGELOG.md` | 视觉迭代的改动、测试与验收状态 |
| `PIXEL-02-07-INTEGRATION-REPORT.md` | 六款主题的开发、集成、测试与验收记录 |
| `themes/pixel-*/` | 六款主题的素材、manifest、注册片段与主题测试（开发态，不随 npm 包发布） |
| `PIXEL-*.md` | 像素引擎规格、素材规范、事件映射与变更记录 |
| `assets/` | 像素素材：`dino-santa.webp` / `dino-runner.png`（恐龙跑者）、`cars/*.png`（911 / F40 / Diablo）、`pixel/*.png`（引擎 Demo 角色/道具/背景） |

## 验证

```bash
node --check client.js
node --test test/smoke.mjs
node test/pixel-engine.mjs   # 需要 preview/build.mjs 先构建
```

测试覆盖：默认展开（忽略旧版折叠键）、千分位、尾部截断、跨段拼接、快照重放去重、节奏分桶、真实到达时间记账、阶段判定、轮次归属、工具开始/结束耗时、块拆分、设置归一化/持久化/发布、详情页归属判断、皮肤明暗判定、十四种皮肤注册、折叠读取、两个插槽的注册、缺 `useChat` 时安全降级；工作活动层另测工具分类（含 bash 命令判定）、参数摘要、settled 节点解析、失败标记、callId 去重、跨 turn 清空、当前工作优先级；动画层另测矩阵能量、极光调色、按序取字、工位映射、深潜动作映射与 activeActivity。共 94 项（PIXEL-01 另测注册表校验、主题校验、六层顺序、帧表、11 类事件去重、PixelSkin 单循环与 reduced 静态；VISUAL-01 另测 Matrix 单一定义、事件 extras 传递、中文尾截、英文不拆、真实/装饰隔离、跨 Step 累积、完成/失败、命令列、740 隐藏、CPS 封顶与动画限幅；VISUAL-02 另测 `raceProject` 地平线/底部与宽度缩放、三车道对称、障碍尺寸连续、速度封顶、车辆不越路面且保持 110:87、玩家/对手不重叠、空闲车道、1.55s 提前变道、统一投影与 reduced-motion/障碍上限）。

集成测试（VISUAL-04，需要 Playwright 与本机 Chromium）：

```bash
node preview/build.mjs
node test/integration.mjs
```

它会在 920/800/680/520 下逐皮肤（含两个 Demo 与六款主题）检查 `root/head/body/rail = 118/32/64/22` 与无横向溢出、rail 的 3/+3 与 2/+4、皮肤明暗与 32px 折叠高度、reduced-motion 静止、连续切皮肤只保留一个 Canvas；共 102 项。像素专项另跑 `node test/pixel-engine.mjs`（12 项）。`preview/` 的截图**不是**运行时验证：它用假会话喂真实组件，只检查版式与动效方向。真实 GUI 的页面截图在 1.0.x 曾成功捕获过一次（`preview/out/real-gui-1.0.0.png`）；1.2.0 的六款主题仍待重启 DSH 后在真实会话里逐款验收。

## 边界

- 只注册 `conversation.input.dock`（运行面板）与 `plugins.detail.section`（详情页设置）；不改 Chat 的折叠摘要、不替换 reasoning 预览、不碰 `document.body`。
- 只在模型工作时出现；会话空闲、本轮收尾后立即返回 `null`，不占位、不常驻。
- 面板与对话区是同一个 flex 列里的兄弟，面板占用的高度会相应缩小对话可视区；这是 Chat 的 composer 布局决定的，不是浮层遮挡。固定 118px 是为了避免它在生成过程中反复改变对话区高度。
- 窄容器（容器宽度 < 620px，例如侧栏或分屏）隐藏右侧节奏列、把仪表盘文字移到下方；折叠按钮始终可见。
- `prefers-reduced-motion` 下关闭脉冲、闪烁、字符雨与光标动画。
- 样式只使用 `--dsw-*` 主题 token 与插件自定义的 `--tv-*` 变量；卡片明暗由皮肤声明，不跟随系统主题。
