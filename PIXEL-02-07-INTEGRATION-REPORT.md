# PIXEL-02 → PIXEL-07 六主题集成验收报告

- 日期：2026-11-27
- 版本：1.2.0
- 主线提交：`a6f2494 feat(pixel): integrate six pixel themes`
- 基线：`bafc0e4 chore: add pixel theme contract and lab tooling`（main）
- 结论：六款主题已完成开发、独立测试与主线集成；全部自动化测试通过。真实 DSH 会话的逐款验收需重启客户端后由用户确认，本报告不把预览图当作运行时验证。

## 1. 主题清单

| 主题 | id | 场景 | 主体 | 素材 | 分支 | 提交 | 主题测试 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 交界地 | `pixel-elden` | 雾锁王城、黄金赐福 | 褪色者骑士 | 5 | `feature/pixel-elden` | `d847af5` | 6/6 |
| 生存协议 | `pixel-resident` | 黑暗实验室、绿色 CRT | 生存者 | 4 | `feature/pixel-resident` | `4861158` | 7/7 |
| 罪恶都市夜 | `pixel-neon` | 霓虹海滨、跑车与 GPS | 跑车 + 驾驶员 | 6 | `feature/pixel-neon` | `4ca24a1` | 8/8 |
| 西游神话 | `pixel-myth` | 雾锁群山、古寺孤灯 | 持杖行者 | 3 | `feature/pixel-myth` | `f170938` | 7/7 |
| 魔法学院 | `pixel-wizard` | 烛光图书馆、魔法书 | 学徒 | 4 | `feature/pixel-wizard` | `094f56a` | 6/6 |
| 复仇者指挥中心 | `pixel-avengers` | 全息战术地图、能量核心 | 值守指挥官 | 3 | `feature/pixel-avengers` | `e01ec9f` | 6/6 |

六款主题均保留在独立 worktree：`../dsh-thinking-viz-themes/{elden,resident,neon,myth,wizard,avengers}`，分支未合并、未推送。

## 2. 接入方式

- 每套主题位于 `themes/pixel-<slug>/`：`manifest.json`、`assets/`、`art.js`、`fragment.js`、`mount.js`、`locale.json`、`test.mjs`、`README.md`、`make_assets.py`、`shots/`。
- `tools/embed-art.mjs` 把 `assets/` 转成 base64 data URL 写入 `art.js`，避免手工堆 base64。
- `tools/integrate-theme.mjs` 做锚点校验和幂等注入：
  - `art.js + fragment.js` 注入到 `const PIXEL_REGISTRY = createPixelRegistry();` 之前；
  - `mount.js` 注入到 `/* ==== dock ==== */` 之前；
  - locale 合并进 `locale/en.json`、`locale/zh.json`，并在 `const CSS = \`` 前注入 `Object.assign(DICTS.en/zh, …)`。
- 六款主题全部复用 `createPixelRenderer / createPixelAnimator / mapPixelEvents / createPixelRegistry`，未改引擎核心、事件协议与其它皮肤绘制函数。
- 设置页外观从 8 项扩到 14 项（4 列网格），详情页入口与运行面板齿轮共用同一份设置。

## 3. 布局与视觉

- 骨架保持 118px：Header 32 + Body 64 + Rail 22；14 个皮肤在 920/800/680/520 下均为 118/32/64/22，无横向溢出。
- 680–760px 的 letterbox 修复：`pixelViewport` 改为半档缩放（1× / 1.5× / 2×），DPR 2 时 1.5× 对应 3 个设备像素，画面仍清晰；920px 仍为 2×。
- 文本避让：`pixelTextInset` 按实际 `offsetX + characterX × scale` 计算右边界，760px 从重叠 47.6px 修到留出 6px 间距。
- 真实数据：场景只由 `signals` 驱动；11 类事件经 `mapPixelEvents` 去重/节流；思考文本、工具名、状态、耗时、CPS 均来自会话，无伪造。
- 预览图（假会话，仅版式自查）：
  - 总览：`docs/themes-board.png`
  - 每款：`preview/out/<slug>-920.png`、`-680.png`、`-520.png`、`-tools.png`
  - 设置页：`preview/out/settings-fourteen.png`

## 4. 测试证据

执行命令与结果：

```text
node --check client.js                         OK
node --test test/smoke.mjs                     93/93 pass
node --test test/pixel-engine.mjs              12 passed / 0 failed
node --test test/integration.mjs               96 integration checks passed
node --test themes/pixel-elden/test.mjs        6/6
node --test themes/pixel-resident/test.mjs     7/7
node --test themes/pixel-neon/test.mjs         8/8
node --test themes/pixel-myth/test.mjs         7/7
node --test themes/pixel-wizard/test.mjs       6/6
node --test themes/pixel-avengers/test.mjs     6/6
```

集成测试覆盖 11 个皮肤 × 920/800/680/520、rail 3/+3 与 2/+4、主题切换重绘、reduced-motion 静止、连续切换仅保留一个 Canvas。像素引擎专项覆盖注册表、主题校验、六层顺序、帧表、事件去重、单循环、760/920 文本避让与 reduced-motion 静态。

## 5. 已知限制

1. `completed` 事件出现时 Dock 会随会话收尾立即卸载，完成动画可见窗口极短；六款主题的完成反馈主要通过 `tool_complete` 与进入回答验证。
2. 520px 极窄档使用 1× 缩放，448px 场景居中后两侧有留白，细节会被裁到中心；核心文字仍可读。
3. 罪恶都市夜是「跑车 + 站在车旁的驾驶员」构图，不是驾驶舱视角。
4. 真实 DSH 会话中的逐款观感尚未验证（见第 6 节）。

## 6. 真实 DSH 验收状态

- 当前 DSH 进程启动时间：2026-11-27 10:57:30；`client.js` 最后修改：12:40。GUI 里仍是 1.1.0（只有两个 Demo 主题），尚未装配 1.2.0。
- 需要在 GUI 中完全退出 DSH 后重新打开，再按以下步骤验收：
  1. 打开插件详情页，确认设置区有 14 张外观卡；
  2. 依次切换六款主题，观察场景、角色、事件反馈；
  3. 在真实会话里各看一次正常思考、连续工具、等待回答；
  4. 缩窄窗口到 680、520，确认文字与面板高度正常。
- 重启后可用系统截图补真实会话证据；在此之前不声称六款主题已在真实会话中验证。

## 7. 复现

```bash
cd /Users/fuwenbo/Documents/Default Project/dsh-thinking-viz
node preview/build.mjs
node preview/shoot.mjs            # 生成 preview/out 全部预览
node test/smoke.mjs               # 纯逻辑
node test/pixel-engine.mjs        # 像素引擎专项
node test/integration.mjs         # 集成验收
```

## 8. 结论

六款主题均已接入同一 Pixel Theme Engine，主线 `main` 工作区干净，自动化测试全绿，提交 `a6f2494` 可回滚。剩余唯一外部动作是重启 DSH 做真实会话验收；通过后即可对外发布 1.2.0。
