# NOTICE / 版权与素材说明

## 代码

本包的源代码（`lib/`、`cordis.patch.yml`、`package.json` 等）以 **MIT** 发布，派生自 [**dsh-columbina-theme**](https://github.com/Columbina-sn/dsh-columbina-theme)；后者又基于 [**berhbro/dsh-cyrene-theme**](https://github.com/berhbro/dsh-cyrene-theme) 改造。原版权声明保留在 `LICENSE`。

派生方式：保留上游的架构（宿主半 / 客户端半、fenced 路由、`rev` 乐观并发、槽位注册），把主题配色、角色内容、路由前缀、状态文件名、素材与默认人格改为纳西妲版本。没有重新实现架构。

## 制作方式

本包的**全部代码改动**（人格文本、样式、客户端半 / 宿主半、测试与文档）由 **DeepSeek Harness 内的 AI 助手**编写；需求、素材与验收由仓库作者负责。架构沿用上游 `dsh-columbina-theme`（MIT）。

## 素材（不在 MIT 范围内）

- `meme/nahida-*.png`：来自 **miHoYo / HoYoverse** 官方《原神》表情包，经 [asadahimeka/mys_stickers](https://github.com/asadahimeka/mys_stickers) 整理分发，本包只做改名与尺寸适配。版权归 miHoYo / HoYoverse。
- `meme/hero-nahida.png`：上一条中「开心」的 4 倍放大版，用作欢迎页形象。
- `Background/01-*`～`06-*.webp`：由本项目用 PIL 生成的原创景观，不含第三方图片；生成脚本 `Background/generate.py`、`generate-extra.py` 一并提供。
- `Background/04-nahida-birthday.webp`：纳西妲生日庆生图，来自 **米游社（miyoushe.com）** 社区图片（2024-03-01 上传，用户 292762008；原图地址 `https://upload-bbs.miyoushe.com/upload/2024/03/01/292762008/77e7ba8137b54a086d3ae14122d78fb1_5766235570565481539.jpg`）。版权归原画作者 / miHoYo / HoYoverse；本包仅做居中裁切与压缩，用于非商业同人界面展示，不随 MIT 许可授权。
- `Background/09-nahida-lotus.jpeg`（月下蝶光，深色壁纸）：来自 **HoYoLAB 帖子** <https://www.hoyolab.com/article/20586872> 的原图（<https://upload-os-bbs.hoyolab.com/upload/2023/08/03/141960285/ebbd3446430fd3c3bf1b1e2b5031ed01_5014653914657200574.jpeg>），未核实公开再分发许可。版权归原画作者 / miHoYo / HoYoverse；本包仅作深色壁纸使用，用于非商业同人界面展示，不随 MIT 许可授权；如权利人要求可移除。
- `icon.svg`、`assets/icon-180.png`：本项目绘制的原创图标。
- 默认人格文本为本项目重写，不含官方文本。

以上素材仅用于非商业同人界面美化，不是官方素材发布，也不代表官方立场。

## 非官方

本项目与米哈游（miHoYo）、HoYoverse、DeepSeek 及其关联方没有隶属、合作或背书关系。

## 安装前

安装第三方插件等于在本机运行第三方代码，权限与用户本人相同。请先审阅 `lib/index.js` 与 `lib/client.js`；本插件不修改 DSH 安装目录，不读取用户文档。
