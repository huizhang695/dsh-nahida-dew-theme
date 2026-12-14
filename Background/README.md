# 背景图目录

本项目自己用 PIL 绘制的原创景观（不含任何第三方图片）：

- `01-dawn-canopy.webp` 晨雾树冠
- `02-leaf-dapple.webp` 叶影光斑
- `03-golden-dusk.webp` 金色黄昏
- `04-moonlit-glow.webp` 月夜萤火
- `05-misty-bloom.webp` 雾中花海
- `06-rain-mist.webp` 雨林晨雾

另有两张第三方素材，**不在 MIT 范围内**：

- `04-nahida-birthday.webp` 纳西妲生日庆生图（居中裁切、压缩）。来源：米游社（miyoushe.com）社区图片，2024-03-01 上传，原图地址 `https://upload-bbs.miyoushe.com/upload/2024/03/01/292762008/77e7ba8137b54a086d3ae14122d78fb1_5766235570565481539.jpg`。版权归原画作者 / miHoYo / HoYoverse，仅用于非商业同人界面展示。
- `09-nahida-lotus.jpeg` 月下蝶光（深色壁纸）。来源：HoYoLAB 帖子 `https://www.hoyolab.com/article/20586872` 的原图，未核实公开再分发许可。版权归原画作者 / miHoYo / HoYoverse，仅用于非商业同人界面展示；如权利人要求可移除。

想重新生成原创景观：运行同目录的 `generate.py`（生成 01–03）或 `generate-extra.py`（生成 04–06），需要 Pillow，会覆盖同名文件。

## 怎么换

把图片直接放进本目录：

- 支持：`png` / `jpg` / `jpeg` / `gif` / `webp` / `avif`
- 单张上限：24 MB
- 推荐尺寸：**2560×1440 或更大，16:9**
- 文件名只用于排序和显示；按文件名排序，第一张是默认起点。

插件用 CSS `background-size: cover` 自动铺满窗口，不需要手动裁切。换图/加图后刷新页面，就能在「设置 → 纳西妲 · 主题」的缩略图条里看到。

没有图片时，主题会使用自带的米白 → 草绿渐变底，人格、表情包、欢迎页都不受影响。

## 版权

你放进去的图片请自行确认来源与授权。
