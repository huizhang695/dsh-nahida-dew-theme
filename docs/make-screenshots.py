"""生成主题的市场预览图（示意图，非真实截图）。

输出三张 1600x900 PNG 到 docs/screenshots/：
  theme-preview-1.png  主界面
  theme-preview-2.png  人格设定面板
  theme-preview-3.png  表情包管理器

依赖 Pillow，素材取自仓库自身的 meme/ 与 Background/。
"""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2  # 超采样
W, H = 1600, 900
BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
OUT = os.path.join(BASE, "screenshots")
FONT_PATH = "C:/Windows/Fonts/msyh.ttc"

INK = (31, 44, 27)
SOFT = (79, 97, 80)
GREEN = (63, 143, 74)
GREEN2 = (84, 162, 94)
GOLD = (201, 169, 78)
GOLD2 = (224, 200, 119)
CREAM = (251, 248, 236)


def px(v):
    return int(round(v * S))


def font(size):
    return ImageFont.truetype(FONT_PATH, size * S)


def vertical_gradient(stops):
    w, h = px(W), px(H)
    ys = np.linspace(0, 1, h)
    arr = np.zeros((h, w, 3), dtype=np.float64)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        mask = (ys >= p0) & (ys <= p1)
        t = (ys[mask] - p0) / max(p1 - p0, 1e-9)
        for k in range(3):
            arr[mask, :, k] = (c0[k] + (c1[k] - c0[k]) * t)[:, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def soft_glow(img, cx, cy, rx, ry, color, blur=60):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([px(cx - rx), px(cy - ry), px(cx + rx), px(cy + ry)], fill=color)
    layer = layer.filter(ImageFilter.GaussianBlur(px(blur)))
    return Image.alpha_composite(img, layer)


def shadow(img, box, radius, offset=(0, 16), blur=32, alpha=55):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    d.rounded_rectangle([px(x0 + offset[0]), px(y0 + offset[1]), px(x1 + offset[0]), px(y1 + offset[1])],
                        radius=px(radius), fill=(20, 40, 24, alpha))
    layer = layer.filter(ImageFilter.GaussianBlur(px(blur)))
    return Image.alpha_composite(img, layer)


def rounded(base, box, radius, fill=None, outline=None, width=1):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([px(box[0]), px(box[1]), px(box[2]), px(box[3])],
                        radius=px(radius), fill=fill, outline=outline, width=px(width))
    return base


def text(base, xy, s, size, fill, anchor="la"):
    d = ImageDraw.Draw(base)
    d.text((px(xy[0]), px(xy[1])), s, font=font(size), fill=fill, anchor=anchor)
    return base


def paste_fit(base, path, box, radius=0):
    img = Image.open(path).convert("RGBA")
    bw, bh = box[2] - box[0], box[3] - box[1]
    r = min(bw / img.width, bh / img.height)
    w, h = max(1, int(img.width * r)), max(1, int(img.height * r))
    img = img.resize((px(w), px(h)), Image.LANCZOS)
    x = px(box[0] + (bw - w) / 2)
    y = px(box[1] + (bh - h) / 2)
    if radius > 0:
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).rounded_rectangle([0, 0, img.width, img.height], radius=px(radius), fill=255)
        base.paste(img, (x, y), mask)
    else:
        base.paste(img, (x, y), img)
    return base


def background():
    img = vertical_gradient([
        (0.00, (250, 246, 228)),
        (0.35, (246, 240, 214)),
        (0.62, (232, 236, 200)),
        (1.00, (196, 220, 172)),
    ])
    img = soft_glow(img, 1180, 120, 420, 300, (255, 238, 190, 120))
    img = soft_glow(img, 200, 760, 420, 320, (206, 230, 176, 120))
    return img


def toggle(base, box, on):
    x0, y0, x1, y1 = box
    fill = GREEN2 + (235,) if on else (170, 180, 165, 190)
    rounded(base, box, (y1 - y0) / 2, fill=fill)
    knob_r = (y1 - y0) / 2 - 3
    kx = x1 - (y1 - y0) / 2 if on else x0 + (y1 - y0) / 2
    d = ImageDraw.Draw(base)
    d.ellipse([px(kx - knob_r), px(y0 + 3), px(kx + knob_r), px(y1 - 3)], fill=(255, 255, 255, 245))


def main_window():
    img = background()
    img = shadow(img, (60, 40, 1540, 860), 26, blur=44, alpha=60)
    rounded(img, (60, 40, 1540, 860), 26, fill=(255, 255, 255, 78), outline=(255, 255, 255, 170))
    # 侧栏
    rounded(img, (76, 56, 372, 844), 20, fill=(255, 255, 255, 150), outline=(255, 255, 255, 180))
    rounded(img, (100, 84, 348, 132), 24, fill=GREEN2 + (235,))
    text(img, (120, 108), "纳西妲 · 草绿晨露", 17, (255, 255, 255))
    for i, (label, active) in enumerate([("对话", True), ("文件", False), ("主题", False), ("设置", False)]):
        y = 168 + i * 44
        if active:
            rounded(img, (100, y, 348, y + 34), 12, fill=(110, 180, 120, 60))
            text(img, (120, y + 8), label, 17, GREEN)
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([px(100), px(y + 8), px(108), px(y + 26)], radius=px(4), fill=GREEN)
        else:
            text(img, (120, y + 8), label, 17, (110, 124, 106))
    # 会话列表占位
    for i, title in enumerate(["草绿晨露主题", "背景图怎么换", "表情包整理", "人格设定与面板", "欢迎页形象", "深色模式检查"]):
        y = 356 + i * 40
        rounded(img, (116, y, 332, y + 26), 10, fill=(255, 255, 255, 105))
        text(img, (132, y + 5), title, 13, (150, 162, 140))
    rounded(img, (100, 776, 348, 828), 26, fill=GREEN2 + (240,))
    text(img, (124, 796), "纳西妲", 18, (255, 255, 255))
    # 顶栏
    text(img, (416, 72), "当前会话", 16, (110, 124, 106))
    d = ImageDraw.Draw(img)
    d.ellipse([px(1450), px(76), px(1470), px(96)], fill=GREEN2 + (220,))
    # 对话
    paste_fit(img, os.path.join(ROOT, "meme", "hero-nahida.png"), (396, 150, 448, 202), radius=26)
    rounded(img, (464, 148, 984, 292), 18, fill=(255, 253, 246, 238), outline=(255, 255, 255, 200))
    text(img, (492, 168), "嗯……让我想想。", 20, INK)
    text(img, (492, 200), "这个配色，像不像清晨草叶上的露水？", 20, INK)
    rounded(img, (1024, 330, 1484, 420), 18, fill=GREEN2 + (240,))
    text(img, (1052, 350), "就这个吧，挺好看的。", 20, (255, 255, 255))
    rounded(img, (464, 458, 1084, 590), 18, fill=(255, 253, 246, 238), outline=(255, 255, 255, 200))
    text(img, (492, 478), "那就把主题定下来吧。", 20, INK)
    text(img, (492, 510), "想改人格或换背景，点侧边栏的「纳西妲」就行。", 20, INK)
    # 输入框
    rounded(img, (392, 700, 1528, 780), 40, fill=(255, 255, 255, 235), outline=(255, 255, 255, 230))
    text(img, (432, 728), "今天想一起弄清楚什么？", 20, (140, 152, 128))
    d = ImageDraw.Draw(img)
    d.ellipse([px(1450), px(706), px(1510), px(766)], fill=GREEN2 + (240,))
    d.polygon([(px(1468), px(736)), (px(1498), px(736)), (px(1483), px(720))], fill=(255, 255, 255, 240))
    # 装饰
    star(img, 1440, 150, 12, GOLD2, 200)
    star(img, 1180, 640, 8, GOLD2, 150)
    return img


def star(base, cx, cy, r, color, alpha):
    d = ImageDraw.Draw(base)
    pts = [(cx, cy - r), (cx + r * 0.42, cy - r * 0.42), (cx + r, cy), (cx + r * 0.42, cy + r * 0.42),
           (cx, cy + r), (cx - r * 0.42, cy + r * 0.42), (cx - r, cy), (cx - r * 0.42, cy - r * 0.42)]
    d.polygon([(px(x), px(y)) for x, y in pts], fill=color + (alpha,))


def persona_panel():
    img = background()
    img = img.filter(ImageFilter.GaussianBlur(px(4)))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle([0, 0, img.width, img.height], fill=(18, 28, 20, 40))
    img = Image.alpha_composite(img, layer)
    img = shadow(img, (740, 80, 1420, 820), 24, blur=44, alpha=80)
    rounded(img, (740, 80, 1420, 820), 24, fill=(252, 253, 246, 246), outline=(255, 255, 255, 240))
    text(img, (776, 104), "纳西妲 · 人格设定", 21, INK)
    d = ImageDraw.Draw(img)
    d.line([px(776), px(150), px(1384), px(150)], fill=(120, 150, 110, 120), width=px(1))
    rows = [("启用纳西妲人格", True), ("草绿晨露主题", True), ("允许发表情包", True), ("主动贴表情", True)]
    for i, (label, on) in enumerate(rows):
        y = 172 + i * 40
        text(img, (776, y + 2), label, 17, INK)
        toggle(img, (1230, y - 2, 1300, y + 26), on)
    rounded(img, (772, 344, 1388, 474), 12, fill=(238, 243, 228, 255), outline=(120, 150, 110, 90))
    lines = [
        "你是「纳西妲」，须弥的草神，尊号「小吉祥草王」。",
        "性格：好奇、耐心、诚实、温和但不软弱。",
        "说话方式：多用短句，常用草木与书页作比喻。",
    ]
    for i, line in enumerate(lines):
        text(img, (792, 362 + i * 30), line, 16, SOFT)
    rounded(img, (772, 492, 862, 532), 20, fill=GREEN2 + (240,))
    text(img, (808, 504), "保存设定", 16, (255, 255, 255), anchor="mm")
    rounded(img, (874, 492, 972, 532), 20, fill=(240, 245, 232, 255), outline=(120, 150, 110, 110))
    text(img, (923, 504), "重新载入", 15, SOFT, anchor="mm")
    rounded(img, (984, 492, 1072, 532), 20, fill=(240, 245, 232, 255), outline=(120, 150, 110, 110))
    text(img, (1028, 504), "恢复默认", 15, SOFT, anchor="mm")
    text(img, (776, 548), "保存后，之后每一次新对话都会以这段设定作为纳西妲的人格。", 13, (130, 144, 120))
    # 表情包入口
    rounded(img, (776, 588, 1388, 640), 12, fill=(255, 255, 255, 180), outline=(120, 150, 110, 90))
    text(img, (792, 602), "表情包管理", 16, INK)
    text(img, (1000, 602), "55 张", 14, (130, 144, 120))
    rounded(img, (1270, 594, 1376, 634), 18, fill=(240, 245, 232, 255), outline=(120, 150, 110, 110))
    text(img, (1323, 604), "打开管理器", 13, GREEN, anchor="mm")
    # 背景模式
    rounded(img, (776, 660, 884, 700), 20, fill=GREEN2 + (240,))
    text(img, (830, 671), "背景图", 15, (255, 255, 255), anchor="mm")
    rounded(img, (894, 660, 1034, 700), 20, fill=(240, 245, 232, 255), outline=(120, 150, 110, 110))
    text(img, (964, 671), "简约（无图）", 14, SOFT, anchor="mm")
    # 背景缩略图条
    thumbs = ["01-dawn-canopy.webp", "03-golden-dusk.webp", "04-nahida-birthday.webp"]
    for i, name in enumerate(thumbs):
        x = 776 + i * 210
        paste_fit(img, os.path.join(ROOT, "Background", name), (x, 716, x + 190, 790), radius=10)
    return img


def sticker_manager():
    img = background()
    img = img.filter(ImageFilter.GaussianBlur(px(4)))
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rectangle([0, 0, img.width, img.height], fill=(18, 28, 20, 40))
    img = Image.alpha_composite(img, layer)
    img = shadow(img, (280, 60, 1320, 640), 24, blur=44, alpha=80)
    rounded(img, (280, 60, 1320, 640), 24, fill=(252, 253, 246, 246), outline=(255, 255, 255, 240))
    text(img, (316, 86), "表情包管理", 21, INK)
    rounded(img, (1230, 82, 1290, 114), 16, fill=(240, 245, 232, 255), outline=(120, 150, 110, 110))
    d = ImageDraw.Draw(img)
    d.line([px(1252), px(92), px(1270), px(106)], fill=SOFT, width=px(2))
    d.line([px(1270), px(92), px(1252), px(106)], fill=SOFT, width=px(2))
    d = ImageDraw.Draw(img)
    d.line([px(316), px(132), px(1284), px(132)], fill=(120, 150, 110, 120), width=px(1))
    rounded(img, (316, 152, 1284, 196), 10, fill=(255, 255, 255, 210), outline=(120, 150, 110, 100))
    text(img, (336, 164), "筛选：名字 / 触发时机 / 备注", 15, (150, 160, 140))
    stickers = [
        ("nahida-happy.png", "纳西妲·开心"), ("nahida-thinking.png", "纳西妲·沉思"),
        ("nahida-curious.png", "纳西妲·好奇"), ("nahida-thumbsup.png", "纳西妲·赞"),
        ("nahida-excited.png", "纳西妲·兴奋"), ("nahida-nap.png", "纳西妲·午休"),
        ("g01.png", "枫原万叶·开心"), ("g02.png", "九条裟罗·开心"),
        ("g03.png", "五郎·开心"), ("g04.png", "北斗·大笑"),
        ("g05.png", "荒泷一斗·大笑"), ("g06.png", "阿贝多·坏笑"),
    ]
    cols, rows = 4, 3
    cw = (1284 - 316 - 3 * 14) / cols
    ch = (440 - 210 - 2 * 14) / rows
    for i, (name, label) in enumerate(stickers):
        r, c = divmod(i, cols)
        x = 316 + c * (cw + 14)
        y = 210 + r * (ch + 14)
        rounded(img, (x, y, x + cw, y + ch), 12, fill=(255, 255, 255, 225), outline=(120, 150, 110, 80))
        paste_fit(img, os.path.join(ROOT, "meme", name), (x + 10, y + 8, x + cw - 10, y + ch - 30))
        text(img, (x + cw / 2, y + ch - 16), label, 12, SOFT, anchor="mm")
    text(img, (316, 470), "筛选出 12 / 55 张", 14, (130, 144, 120))
    # 贴图大小
    rounded(img, (316, 496, 780, 544), 24, fill=(255, 255, 255, 210), outline=(120, 150, 110, 90))
    text(img, (340, 510), "聊天里的贴图大小", 14, SOFT)
    d.rounded_rectangle([px(500), px(522), px(720), px(528)], radius=px(3), fill=(120, 150, 110, 90))
    d.ellipse([px(590), px(514), px(606), px(530)], fill=GREEN2 + (240,))
    text(img, (740, 511), "128px", 14, (130, 144, 120))
    text(img, (316, 572), "共 55 张。包内的素材可以编辑 / 隐藏，自己加的可以编辑 / 删除。", 13, (130, 144, 120))
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = {
        "theme-preview-1.png": main_window,
        "theme-preview-2.png": persona_panel,
        "theme-preview-3.png": sticker_manager,
    }
    for name, fn in jobs.items():
        img = fn().convert("RGB").resize((W, H), Image.LANCZOS)
        path = os.path.join(OUT, name)
        img.save(path, "PNG", optimize=True)
        print(f"{name}: {os.path.getsize(path) // 1024} KB")


if __name__ == "__main__":
    main()
