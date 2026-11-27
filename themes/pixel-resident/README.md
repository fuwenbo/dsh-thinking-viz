# PIXEL-03 · Survival Protocol / pixel-resident

黑暗实验室控制湾里的生存者与绿色 CRT 终端。全部像素素材由 `make_assets.py`（Pillow）原创绘制，没有外部图片、字体或游戏素材；「Resident Evil」只作为生存恐怖氛围的参考，不复刻任何角色、场景或商标。

- worktree：`resident/`
- 分支：`feature/pixel-resident`
- 基线：`main=bafc0e4`
- 状态：主题文件与 lab 截图已完成；`client.js` 等共享文件未改动，等待集成负责人合并。

| 920 · answer | 920 · tools |
| --- | --- |
| ![answer 920](shots/lab-answer-920.png) | ![tools 920](shots/lab-tools-920.png) |

## 设计

### 场景

逻辑画布为引擎固定的 `448×32`，角色固定在 `x=298`，文本从左侧覆盖。场景从左到右：

- `0..~292`：文本安全区。远景暗走廊门（门缝一条很暗的绿色应急光）、标本柜剪影、死掉的壁挂显示器、竖管与阀门；整体压暗，scrim 之下仍能看出实验室结构。
- `318..423`：主控制台 `station.png`，放在 `(318, 4)`。CRT 玻璃为 `SCREEN = {x:325, y:10, w:55, h:12}`；右侧服务列有钥匙卡槽、诊断小屏、通风格栅和红色警报按钮；控制条上有三色 LED 和标签板。
- `400,16`：钥匙卡读卡器 `prop.png`，LED 在 `(410,25)`。
- `437,4`：墙面警报灯。静置时只有一颗暗红芯；`tool_error` 时才亮起并脉冲，避免“红色常亮”削弱警报语义。
- 地板 `y=28..31`：暗色地砖与 CRT 绿色反光；屏幕下方有一条压暗的投影。

调色板（主要值）：

| 用途 | 颜色 |
| --- | --- |
| 墨黑背景 | `#05080a` |
| 墙面 | `#080c0d` / `#0c1212` / `#121b19` / `#1b2622` |
| 管道 / 金属 | `#0a1213` / `#2e3a36` / `#5b6a63` |
| 终端绿 | `#6dffa8` / `#c9ffdd` / 暗绿 `#0f3b22` |
| 琥珀（工具态） | `#f0c060` |
| 警报红 | `#ff4b47` / `#ffd0c8` / 暗红 `#3a0b0d` |
| 皮肤 | `#be8a62` / `#865a3c` / `#d8a474` |
| 夹克 / 背心 | `#374633` / `#4f6042` / `#232823` |
| 战术靴 | `#151813` |

### 角色

`char.png` 是 `96×128` 的 4×4 精灵表，每格 `24×32`，行序 `idle / action / success / error`。原创生存者面向右：深色短发、额头灯、橄榄绿夹克与战术背心、背包、肩灯、腰刀、战术靴。

- `idle`：呼吸起伏；第 2/3 帧转头看屏幕。
- `action`：身体前倾，右手在终端上移动（四帧不同手位）；指尖到 `x=22`，不碰 station 的边框。
- `success`：抬臂侧举竖拇指（拳在 `21..22, y=5..7`，拇指 `22,4`），右缘 1–2px 绿色轮廓光；与 `action` 的水平手位明显不同。
- `error`：身体后仰、右手护脸、头灯熄灭、左缘 1px 红色轮廓光，表情为惊愕眼/张嘴；与 `success` 的抬臂方向相反。

### 图层

复用引擎图层函数，只覆写 `theme.scene.layers`：

| order | layer | id | 内容 |
| --- | --- | --- | --- |
| 0 | background | `bg` | `pixelBackgroundLayer` 铺 `bg.png` |
| 10 | environment | `resident-environment` | `station.png`、每帧重绘 CRT、卡槽/警报钮光、beacon、LED、尘埃、真实 step 变化的 wipe |
| 20 | character | `char` | `pixelActorLayer()`，由引擎 animator 驱动 |
| 30 | props | `resident-props` | `prop.png` + success/error 状态条 |
| 40 | effects | `resident-effects` | success 绿环/扫光；error 红 wash/火花；action 绿色数据点；waiting 压暗 |
| 50 | foreground | `resident-foreground` | 1px 扫描线、左右暗角、右侧前景线缆 |

禁止自建动画循环：主题只实现 `draw(api, frame)`，帧推进全部由 `PixelSkin` 的单一 `useCanvasLoop` 和 `PIXEL_CLIPS` animator 完成；`reduced` 时引擎冻结帧，主题的所有时间函数都退回静态值。

### CRT 信息区（不伪造进度）

屏幕每帧重绘，信息都来自真实信号：

- 左上 `Sxx` 是真实 step 数字（3×5 像素字），只用 0–99 两位。
- 波形高度由 `signals.animCps` 驱动；没有输出时幅度很低，不表示完成度。
- 右上相位块按 `thinking/tools/answer/waiting` 取色（绿/琥珀/亮绿/暗绿）。
- 工具运行时的 spinner 与底部 pips 来自 `signals.activities` 的 `status`；失败行会变红。
- 成功时画对勾和绿色底边；等待时屏幕压暗并逐颗显示三点。
- 没有任何百分比/时间进度条；扫描带和光标只是终端装饰。

## 事件映射

使用引擎固定的 `PIXEL_EVENT_MAP`（没有在 fragment 里重定义），四段 clip 来自 `PIXEL_CLIPS`：

| 事件 | clip / 行 | 画面 |
| --- | --- | --- |
| `thinking_start` | idle / 0 | 呼吸；低幅波形；LED 慢闪 |
| `thinking_update` | idle / 0 | 同上，波形随 `animCps` |
| `step_change` | action / 1 | 手在终端；真实 step 更新；260ms 竖向 wipe（只在 step 真变化时） |
| `tool_start` | action / 1 | 手操作终端；spinner 与 pips 出现 |
| `tool_update` | action / 1 | pips 反映真实 running 状态 |
| `tool_complete` | success / 2 | 抬臂竖拇指；屏幕对勾；卡槽与 reader 变亮；绿环 |
| `tool_completed` | success / 2 | 同上 |
| `tool_error` | error / 3 | 屏幕红框 + `ERR` + 噪点；beacon 亮红脉冲；右侧红 wash；火花；reader LED 变红；角色护脸 |
| `answer_start` | action / 1 | 引擎在 `phase==='answer'` 时强制 action；终端波形 |
| `answer_update` | action / 1 | 同上 |
| `waiting` | idle / 0 | 屏幕压暗 + 三点；beacon 静置慢闪；右半轻微压暗 |

## 文件

| 文件 | 说明 |
| --- | --- |
| `manifest.json` | 前缀 `PIXEL_RESIDENT_ART`，四个 PNG 资源 |
| `assets/bg.png` | 448×32 背景 |
| `assets/char.png` | 96×128 四行精灵表 |
| `assets/station.png` | 96×28 控制台 |
| `assets/prop.png` | 16×16 读卡器 |
| `art.js` | `tools/embed-art.mjs` 生成的 base64，禁止手改 |
| `fragment.js` | 主题定义、自定义图层、`PIXEL_THEMES.push` |
| `mount.js` | `STYLES` / `STYLE_KEYS` / `SKINS` 注册 |
| `locale.json` | 设置卡中英文文案 |
| `make_assets.py` | Pillow 原创素材脚本，可重跑 |
| `test.mjs` | 无新依赖的结构与绘制路径测试 |
| `shots/` | lab 截图（answer/tools × 920/680/520） |

## 重新生成素材

```bash
/opt/anaconda3/bin/python3 themes/pixel-resident/make_assets.py
node tools/embed-art.mjs pixel-resident
```

`make_assets.py` 只依赖 Pillow；`--preview /tmp/resident-assets.png` 可生成 4×/8× 放大检查图。脚本是确定性的，重复运行得到相同 PNG；素材全部由矩形、圆、线和小块 dither 组成，单张远小于 400KB。

## 验证

```bash
node --test themes/pixel-resident/test.mjs     # 7 pass
node --test test/smoke.mjs                     # 93 pass（基线，主题未注入 client.js）
node --check client.js                         # ok
node tools/theme-lab.mjs pixel-resident --states answer,tools --panels 920,680,520
```

- 主题测试：manifest 前缀/资源、art.js 解码后的 PNG 尺寸、fragment 的 id/push/四 clip 名/四个 art 键、mount 恰好各注册一次、locale 双语、无 `requestAnimationFrame`/`setInterval`/`setTimeout`/`useCanvasLoop`、无 `client.js` 耦合、无弹窗；另有一个 `node:vm` 绘制路径测试，跑四段 clip 和 waiting/reduced，断言 error 时 beacon 红芯与屏幕红框、success 时对勾、waiting 时右半压暗。
- lab：6 张截图，无页面错误；脚本结束后会恢复 `client.js` 并重建 preview bundle。截图路径为 `shots/lab-{answer,tools}-{920,680,520}.png`。

### 截图说明

| 截图 | 说明 |
| --- | --- |
| `lab-answer-920.png` | 920 宽，answer 阶段；文本两行，角色与终端在右侧；屏幕 `S06` |
| `lab-tools-920.png` | 920 宽，工具运行/完成；屏幕 `S04`、对勾、波形；抬臂竖拇指 |
| `lab-answer-680.png` | 680 宽；文本右缘约 CSS 390，角色约 425，间隙约 35px |
| `lab-tools-680.png` | 680 宽；卡槽/reader 亮起 |
| `lab-answer-520.png` | 520 宽；屏幕 `S05` 仍可读，角色约在 334 |
| `lab-tools-520.png` | 520 宽；成功态与工具卡片 |

680/520 下场景右侧出现一段空底色，是引擎把 `448` 逻辑宽居中后的留白，不是主题图层的缺口；520 下文本第二行被 harness 截断也是既有共享行为。按约束不改共享 CSS。

## 集成步骤

1. 保留 `themes/pixel-resident/` 整个目录。
2. 在 `client.js` 的 `const PIXEL_REGISTRY = createPixelRegistry();` **之前**插入 `art.js` 和 `fragment.js`。
3. 在 `client.js` 的 `/* ==== dock ==== */` **之前**插入 `mount.js`。
4. 把 `locale.json` 的两个键合并进 `locale/en.json`、`locale/zh.json`。运行时设置文案来自 `client.js` 内联的 `DICTS`，所以还需要把同样的 `style.pixel-resident` 与 `.hint` 加到 `DICTS`（共享文件改动，由集成负责人完成）。
5. 重建 preview bundle / 打包；mount 已经负责 `STYLES`、`STYLE_KEYS`、`SKINS`，不要再手改这三处。
6. 运行 `node --test test/smoke.mjs`、`node --check client.js`，并做一次真实 DSH 会话检查（本 worktree 只做了 lab 预览，未在真实 DSH 会话验证）。

## 已知限制

- 共享 harness 没有“失败的 settled tool”场景，因此没有截 `tool_error` 的图；错误路径由固定 `PIXEL_EVENT_MAP`、error 精灵行和 `test.mjs` 的绘制路径测试覆盖（红灯芯/屏幕红框/红 wash 均断言）。真实 DSH 的失败工具事件可直接触发。
- 680/520 的右侧底色带、520 的文本截断均为引擎/harness 行为，按约束不在本主题修。
- 角色只有 24×32；在 1×（520/680）下细节会收成色块，这是像素尺寸的预期效果。

## 变更记录

- 2026-11-27：初版主题、四张 PNG、layers、mount、locale、test、6 张 lab 截图；beacon 静置暗红、success 抬臂、皮肤与 LED 修正。
