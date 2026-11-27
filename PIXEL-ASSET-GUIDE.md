# PIXEL-ASSET-GUIDE

像素主题素材规范。目标是“一眼能看懂的小场景”，不是把原作画面搬进 64px 条带。

## 1. 风格

- 16-bit 像素风：有限调色板（建议主色 6–10 个，加 2–3 个高光/警示色）。
- 边缘要有 1px 深色描边或暗部，避免在复杂底图上糊成一团。
- 角色和道具都要有明确的地面接触：底部 1–2px 深色阴影。
- 不用抗锯齿缩放、不用照片、不用 3D 渲染后缩小；导入前先按逻辑尺寸对齐像素网格。
- 只使用原创或已授权素材；不要复制原作截图、立绘、Logo、UI 图标。

## 2. 尺寸

| 类型 | 建议尺寸（逻辑像素） | 备注 |
| --- | --- | --- |
| 角色 | 24×32 或 32×40 | Demo 用 24×32；在 448×32 场景里占 1 格高 |
| 道具 / 障碍 | 8–24 | Demo 的火堆/服务器是 16×16 |
| 图标 / 状态灯 | 8–16 | 不放在 1px 以下，缩放后会消失 |
| 特效 | 8–32 | 火花、扩散环可以程序绘制，不必出图 |
| 背景 | 等于逻辑分辨率 448×32；也可以 2× 导出后缩回，但 Demo 使用 1× 以保证像素对齐 | `lab-bg.png` / `grove-bg.png` 都是 448×32 |

逻辑高度固定 32，角色 32 高刚好顶到上下边界；如果角色更高，需要在场景里
预留额外的垂直空间，否则会被裁切。

## 3. Sprite Sheet

- 每帧等宽等高，按行排列；同一行放同一动作。
- 帧与帧之间不留间距、不加边距，靠 `columns` 和 `row` 定位。
- 透明背景，导出 PNG（不要 JPG，边缘会出现脏色）。
- 当前 Demo：`lab-char.png` / `grove-char.png` 96×128，4 列 × 4 行，单元格 24×32：
  - row 0 idle、row 1 action、row 2 success、row 3 error。
- `lab-prop.png` / `grove-prop.png` 16×16，单帧；背景 448×32（1×）。

配置示例：

```js
idle: { frameWidth: 24, frameHeight: 32, columns: 4, row: 0, frameCount: 4, frameDuration: 220, loop: true }
```

`frameCount` 是实际使用的帧数，不要求等于 `columns`；`pixelFrameRect` 会根据
`columns` 自动换行。

## 4. 命名与目录

```
assets/pixel/
  lab-char.png      # 实验室角色 sheet（96×128）
  grove-char.png    # 森林角色 sheet（96×128）
  lab-prop.png      # 实验室道具（16×16）
  grove-prop.png    # 森林道具（16×16）
  lab-bg.png        # 实验室背景（448×32）
  grove-bg.png      # 森林背景（448×32）
```

发布时不需要带上 `assets/`：运行时用 base64 内嵌在 `client.js` 的 `PIXEL_ART`
里，插件包只包含代码与文档。

## 5. 嵌入与缓存

```js
const PIXEL_ART = {
  labBg: 'data:image/png;base64,...',
  char: 'data:image/png;base64,...',
  prop: 'data:image/png;base64,...'
};
```

`createPixelRenderer.load(key, src)` 会创建一次 `Image`，之后 `image(key)` 直接
复用；切换主题时旧 renderer 被回收，不会持有旧图片。不要在 `draw()` 里 `new Image()`。

## 6. 制作流程（本次 Demo）

1. 用 Python + Pillow 在逻辑分辨率上逐像素绘制（角色 24×32、道具 16×16）。
2. 背景直接按 448×32 绘制，保证每个像素都落在逻辑网格上。
3. 导出 PNG，检查 alpha 边缘没有半透明灰边。
4. 用 `python3 -c "import base64..."` 转 base64，替换 `PIXEL_ART`。
5. `node --check client.js`，再跑 `node test/pixel-engine.mjs` 看渲染是否正常。

## 7. 检查清单

- [ ] 逻辑尺寸与 `scene.logical` 一致；
- [ ] 角色脚底有阴影，站在地面线上；
- [ ] 背景不会在 680px 下产生摩尔纹；
- [ ] 浅色宿主下角色仍有描边，不糊在白底上；
- [ ] 所有素材原创/授权，不含第三方 IP 画面。
