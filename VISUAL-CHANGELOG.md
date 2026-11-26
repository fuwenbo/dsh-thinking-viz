# VISUAL-CHANGELOG

按迭代记录外观改动、验收状态与版本。数据层与插件机制不在本文件里重复。

## VISUAL-01 — 矩阵：终端回廊

- 分支：`visual-02-racing` 之前的基线提交 `a817648` 内已包含（Matrix 改动早于 `git init`）。
- 删除重复的 `MatrixSkin`（旧实现自带 rAF、不接收事件 extras，覆盖了新实现），只保留一份。
- 真实文本从 Canvas 字符雨里移出，进入 DOM 终端窗：自然字距、最近三行、最新最亮、末 6 字近白；装饰雨退到窗外。
- 右侧命令列 168px：真实工具活动的 `$ / ✓ / x`、名称、摘要、耗时；≤740px 隐藏。
- 测试：45 → 55 项。

## VISUAL-02 — 赛车：街机追尾

- 分支：`visual-02-racing`，提交 `06aff1a`（重构）、`7de93e0`（同屏障碍上限 2 + 文档）。
- `drawRace` 重写为 `drawRace(canvas, signals, cars)`；新增 `raceProject / raceLaneX / raceObstacleSize / raceSpeed / raceCarRect / raceFreeLane` 并导出 `__test`。
- 60/40 分栏：左追尾赛道（玩家 44px、对手 26px、真实字符路障、HUD 真实 cps），右真实思考两行。
- 同屏障碍从 3 降到 2，保证始终一条空车道；`pickRaceLane` 提前到 1.55s 决策；弹簧变道。
- 测试：55 → 65 项。

## VISUAL-03 — 极光：天幕

- 分支：`visual-03-aurora`，提交 `351863a`。
- 四条正弦曲线 → 三层离屏光幕（蓝主/青副/紫远）+ 星空 + 暗角；DPR≤2，尺寸/主题/DPR 变化才重建纹理。
- 左侧 68% 两行真实文本（line-clamp 2），右侧 150px 真实统计 + 12 根节拍柱。
- 真实 cps 驱动能量，阶段色平滑过渡；Step/工具开始/完成/失败/回答各有独立包络。
- 浅色主题单独设计（背景 `#e5eefc → #c9daf3`、multiply 合成、深色文字渐变）。
- 测试：65 → 75 项。

## VISUAL-04 — 集成与统一

- 分支：`visual-03-aurora`（集成提交，随后合入 `main`）。
- 统一骨架：`--tv-h-card:118 / --tv-h-head:32 / --tv-h-body:64 / --tv-h-rail:22`；Header 从 34 收到 32，`box-sizing: border-box`。
- Activity Rail：最新 3 条，窄屏 2 条，`+N` 由真实总数计算；failed 增加虚线边框与 `!` 前缀，避免与红色皮肤的 running 混淆。
- 断点统一为容器查询 700 / 560：≤700 隐藏 cps、实时点、第三条活动；≤560 隐藏耗时。520 仍保留阶段与轮次·步数。
- 六皮肤共用 30fps 绘制门限；Aurora reduced-motion 改为无缓动的静态帧。
- 新增 `test/integration.mjs`（Playwright + harness，32 项）：三皮肤 × 920/800/680/520 的 DOM 高度与溢出、rail 3/+3 与 2/+4、主题切换重绘、reduced-motion 静止、连续切皮肤只留一个 Canvas。
- 文档：`VISUAL-SPEC.md`、本文件、README/VERIFICATION 增补。
- 测试：75 smoke + 32 integration。
- 版本：1.0.0。

### 未完成 / 环境限制

- 真实 DSH 会话的四状态截图（思考 / 连续工具 / 等待 / 最终回答）仍需要在已重启、已登录的窗口里补；当前环境 GUI 返回 401，窗口截图被 macOS 屏幕录制权限挡住。
- 真实会话里的 CPU/内存只能在用户机器上观察；自动性能数据来自 headless Chromium + 假数据。
