# PIXEL-01 完成情况调查与后续迭代就绪度复核

- 项目：`/Users/fuwenbo/Documents/Default Project/dsh-thinking-viz`
- 复核日期：2026-11-27
- 复核对象：`main` @ `fbeaaae`（PIXEL-01 合并后），包版本 `1.1.0`
- 复核方式：只读代码与 Git + 实际运行测试；**本轮未修改源代码、配置或依赖，未执行任何 Git 写操作**
- 说明：本文只记录实际执行过的检查。未执行的检查一律标为「未执行 / 未验证」，不做通过推断。

---

## 0. 结论摘要

| 问题 | 结论 | 依据 |
|---|---|---|
| PIXEL-01 核心是否完成 | **是** | 引擎 5 个模块、两个 Demo、注册表、事件映射、四份文档均已落地 |
| 是否可合并 `main` | **可以**（且已合并） | 工作区干净；`pixel-01-engine` 仅领先 1 个提交；快进合并无冲突；合并后测试全过 |
| 是否可开始后续六个主题开发 | **可以开始**，接口已具备 | 主题定义、六层、4 段动画、11 类事件、素材与注册表均可复用 |
| 是否建议先做基础补充迭代 | **建议做一轮 F1**（非阻塞） | 真实 DSH 未验证、success/error 无视觉演示、无现有皮肤视觉基线、素材仍需手工转 base64、token 统计缺口未决 |

**一句话**：引擎本身达到可合并、可接入主题的状态；先用一个短迭代补齐「真实验证 + 视觉基线 + 素材流水线」，再批量做六款主题，返工风险最低。

---

## 1. 调查执行状态（回答四个问题）

1. **调查是否完成？** 已完成。范围包括 Git 状态、PIXEL-01 实际代码、测试与构建、已有皮肤影响面、真实 DSH 加载状态。
2. **是否检查了实际代码、Git、测试、构建？** 是。代码为源码逐段核对；Git 为仓库实际状态；测试与构建为本机实际执行（见 §4、§9）。
3. **是否形成完整调查结论？** 是，结论见 §6、§7。
4. **是否只输出在对话、没有生成文件？** 是。此前结果只在对话中，未落盘；本文件为首次落盘的正式报告。

> 关于合并：`main` 与 `pixel-01-engine` 当前都指向 `fbeaaae`。这是上一轮按明确指令执行的 fast-forward 合并结果。**本轮没有执行 `git merge`、`git checkout`、`git reset` 等任何写操作。**

---

## 2. Git 状态

| 项目 | 实际值 |
|---|---|
| 当前分支 | `main` |
| HEAD | `fbeaaae feat(pixel): PIXEL-01 theme engine and two demo skins` |
| 工作区 | 干净（`git status --porcelain` 无输出） |
| `pixel-01-engine` | `fbeaaae`（保留，未删除） |
| `visual-02-racing` | `7de93e0` |
| `visual-03-aurora` | `32bbd4a` |
| 合并前关系 | `main` = `f736154`；分支领先 1 个提交；merge-base 即 `main` HEAD |
| 合并方式 | `git merge --ff-only pixel-01-engine`，无冲突 |
| 合并差异 | 22 文件，+1512 / −37 |

---

## 3. 代码结构与实现核查（源码审阅）

引擎段位于 `client.js` 的 `/* ==== pixel theme engine (PIXEL-01) ==== */`：

| 能力 | 位置 | 说明 |
|---|---|---|
| 六层常量 | `client.js:2630` | `background / environment / character / props / effects / foreground` |
| 视口与缩放 | `client.js:2632` | 逻辑分辨率 → 整数缩放 → 物理画布；DPR 上限 2；居中偏移 |
| 主题校验 | `client.js:2684` | 必填 id/name/logical/layers/idle 动画/帧参数/eventMap/assets/colors |
| 注册表 | `client.js:2727` | `register / get / has / list / validate / createState`，重复 id 抛错，状态隔离 |
| 动画器 | `client.js:2755` | `play / update / pause / resume / setSpeed / current / reset`；loop/once、优先级、结束回 idle |
| 事件映射 | `client.js:2821` | 11 类事件；首帧不伪造工具事件；工具按 `callId` 去重；换轮重置 |
| 渲染器 | `client.js:2917` | `resize / clear / load / image / sprite / rect / present`；图片缓存、关闭平滑、离屏逻辑 buffer |
| 事件表 | `client.js:3005` | `PIXEL_EVENT_MAP` |
| 主题工厂 | `client.js:3130` | `definePixelTheme()` |
| 两个 Demo | `client.js:3153` | `pixel-lab`、`pixel-grove`，逻辑分辨率 448×32，24×32 四行 sprite sheet |

**11 类标准事件**（源码实测）：

`thinking_start / thinking_update / step_change / tool_start / tool_update / tool_complete / tool_error / answer_start / answer_update / waiting / completed`

**与现有代码的耦合面**（`git diff main^..main` 审阅）：

- `STYLES`、`STYLE_KEYS`、`SKINS`、locale：新增 2 项，无改写
- 设置网格：`repeat(3, …)` → `repeat(4, …)`，仅为容纳 8 张外观卡
- `useCanvasLoop`：新增 `document.hidden` 早退（对全部皮肤生效的降载保护）
- 新增 `.tv-pixel*` CSS 与 `PixelSkin`；Aurora / Matrix / Racing / Dino / Factory / Deep Sea 的绘制函数未被改写

---

## 4. 验收执行结果（实际运行）

| # | 验收项 | 方法 | 实际结果 | 状态 |
|---|---|---|---|---|
| 1 | 语法 | `node --check client.js` | 通过 | ✅ 已验证 |
| 2 | 冒烟与引擎单测 | `node --test test/smoke.mjs` | **92/92 通过**（含视口、图层、帧表、主题校验、注册表、动画器、事件映射、Demo 注册、reduced-motion） | ✅ 已验证 |
| 3 | 像素浏览器检查 | `node test/pixel-engine.mjs` | **10/10 通过**：两主题无 pageerror；canvas 有内容；idle 两帧不同；680px 下 118/64 且文本存在；浅色宿主可读；reduced-motion 冻结；设置 8 卡 | ✅ 已验证 |
| 4 | 跨皮肤集成 | `node test/integration.mjs` | **48/48 通过**：5 皮肤 × 920/800/680/520 的 118/32/64/22、无横向溢出、rail 截断、主题重绘、reduced-motion、切换后单 Canvas | ✅ 已验证 |
| 5 | 预览构建 | `node preview/build.mjs` | 成功，`preview/bundle.js` 1.3 MB | ✅ 已验证 |
| 6 | 包完整性 | `npm pack --dry-run` | 成功：15 文件、143.1 kB、unpacked 343.3 kB | ✅ 已验证 |
| 7 | 合并后回归 | 上述 1–5 在 `main` 上重跑 | 全部通过（92 / 10 / 48 / build / check） | ✅ 已验证 |
| 8 | 真实 DSH 中加载 1.1.0 | 对比进程启动时间与 `client.js` mtime | DSH 主进程启动于 **08:48:33**；`client.js` 修改于 **10:44:16** → 运行中的会话**没有**加载 1.1.0 | ❌ 未验证 |
| 9 | success / error 动画的视觉演示 | 截图或录屏 | 只有单测覆盖事件到动画的映射；**没有**成功/失败片段的视觉截图 | ❌ 未执行 |
| 10 | 原有皮肤视觉回归 | 基线截图逐像素对比 | 只做了结构/行为检查（高度、溢出、主题重绘、循环唯一），**没有**像素级对比 | ⚠️ 部分验证 |
| 11 | token 用量展示 | 检查 `signals` 字段 | `signals` 无 token / usage 字段（`client.js:5296` 起逐字段核对） | ❌ 数据缺口 |

**构建说明**：`package.json` 没有 `scripts`；本项目的“构建”指 `node preview/build.mjs`（esbuild 打包 harness），不是发布构建。`npm pack --dry-run` 只验证包内容，未发布。

---

## 5. 未验证项与风险

| 风险 | 级别 | 说明 | 建议处理 |
|---|---|---|---|
| 1.1.0 未在真实 DSH 会话跑过 | **中** | 运行中的 DSH 仍是旧 bundle；两个像素皮肤、8 卡设置、事件驱动均只在 harness 中验证 | 完全退出重开 DSH，跑一次真实会话并截图 |
| success/error 无视觉证据 | 中 | `completed` 时面板随轮次收尾卸载，展示窗口极短；目前只有事件映射单测 | 提供测试入口或延长收尾展示，补两张截图 |
| 现有皮肤没有视觉基线 | 中 | 结构检查通过，但无法证明像素级无回归 | 用 `preview/out` 现有图建立基线，后续对比 |
| token 统计缺口 | 低 | `signals` 不含 token；规格中“token 统计”无法兑现 | 明确是否扩展数据源，或在文档标注不支持 |
| 素材仍是手工内嵌 base64 | 低 | 新增主题需手工裁图、拼 sheet、转 base64，易出错 | 写一个 `scripts/build-pixel-assets.mjs` 生成注册片段 |
| 只有两个 Demo 作为消费者 | 低 | 引擎抽象只被两个同构主题验证 | 第三个主题（哪怕最小）用来验证接口通用性 |
| 包名 `@local/…` 且 `private` | 低 | 不能直接 npm 发布 | 分享走仓库/zip；发布前再改名与配置 |
| 无 npm scripts | 低 | 新人需要知道命令 | 在 README 或 package scripts 中固化 check/test |

---

## 6. 合并就绪度结论

**结论：满足合并条件。**

- 工作区干净，无未提交修改，无其他分支工作被覆盖
- `pixel-01-engine` 仅领先 `main` 一个提交，merge-base 就是 `main` HEAD，可安全快进
- 合并前测试与构建全部通过
- 合并无冲突，未使用强制覆盖
- 合并后回归全部通过
- `pixel-01-engine` 分支保留

**唯一保留意见**：合并验证的是代码与测试层；真实 DSH 运行验证尚未完成，但这不构成合并阻塞（合并前 `main` 同样未在真实会话验证新版本）。

---

## 7. 后续主题开发就绪度

**结论：可以开始，接口已够用；建议先做 F1 基础补强。**

已具备的能力：

- 主题定义与校验、注册表、实例状态隔离
- 六层场景与可见性/顺序/透明度
- 4 段 sprite 动画（idle/action/success/error），loop/once、优先级、结束回 idle
- 11 类真实事件到动画的映射，带 callId 去重与换轮重置
- 逻辑分辨率与整数缩放、DPR≤2、图片缓存、关闭平滑
- 单 Canvas、单循环、30fps、页面隐藏降载、reduced-motion 冻结
- 118px 骨架内运行，四档宽度与现有皮肤共存
- 接入文档四份：`PIXEL-ENGINE-SPEC.md`、`PIXEL-ASSET-GUIDE.md`、`PIXEL-EVENT-MAPPING.md`、`PIXEL-CHANGELOG.md`

尚不足以支撑“批量六主题”的点：

- 没有真实主题作为第二个独立消费者，接口边界只被两个同构 Demo 验证
- 素材生产靠手工，六套主题会放大成本与错误率
- 成功/失败反馈与完成态展示窗口没有产品级方案
- 没有视觉回归网，改引擎时无法快速发现对老主题的影响

---

## 8. 建议的 F1 基础补充迭代（非阻塞，建议 1 个迭代）

| 任务 | 内容 | 验收 |
|---|---|---|
| F1-1 真实运行验证 | 重启 DSH，跑真实会话；切到两个像素主题；覆盖 thinking / tool start / tool done / waiting；截图 | 真实 GUI 中可见、事件与动画对应、无报错 |
| F1-2 完成/失败可视演示 | 在 Demo 里提供测试入口或短时展示窗口；补 success/error 截图 | 四段动画都有视觉证据 |
| F1-3 视觉基线 | 固定 mock 数据，把现有 8 皮肤的 920/680 截图入库并加对比脚本 | 改动前后可 diff |
| F1-4 素材流水线 | 写 `scripts/build-pixel-assets.mjs`：裁图、拼 sheet、校验尺寸、输出 base64 片段 | 新主题素材 5 分钟内产出 |
| F1-5 第三个最小主题 | 用一个最小主题验证注册、切换、事件、销毁，不追求美术 | 不改引擎即可接入 |
| F1-6 token 决策 | 确认是否扩展 `signals`；若不扩展，在规格与 Demo 中明确“不支持” | 文档与实现一致 |

F1 可与第一款正式主题并行；F1-1 与 F1-2 建议先行。

---

## 9. 命令与证据附录

```text
node --check client.js                 → 通过
node --test test/smoke.mjs            → 92 pass / 0 fail
node test/pixel-engine.mjs            → 10 passed / 0 failed
node test/integration.mjs             → 48 integration checks passed
node preview/build.mjs                → 成功
npm pack --dry-run                    → 15 files / 143.1 kB
git status --porcelain                → 空
git log --oneline -1                  → fbeaaae
```

**相关文件**

- `client.js`（引擎 + 两个 Demo，+771 行）
- `test/smoke.mjs`、`test/pixel-engine.mjs`、`test/integration.mjs`
- `assets/pixel/{lab,grove}-{bg,char,prop}.png`
- `PIXEL-ENGINE-SPEC.md`、`PIXEL-ASSET-GUIDE.md`、`PIXEL-EVENT-MAPPING.md`、`PIXEL-CHANGELOG.md`
- `preview/out/pixel-lab*.png`、`pixel-grove*.png`（mock 数据，非真实会话）

---

## 10. 报告边界

- 本报告没有修改任何源代码、配置、依赖或 Git 分支
- 所有“通过”均对应本机实际执行的命令
- 真实 DSH 会话、success/error 视觉、像素级视觉回归均未验证，已在 §4、§5 明示
- 本报告生成后，`main` 与 `pixel-01-engine` 仍均为 `fbeaaae`
