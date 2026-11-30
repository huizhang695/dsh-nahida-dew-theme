"""生成纳西妲主题背景图（原创，Pillow 绘制，不含第三方素材）。

输出三张 2560x1440 WebP：
  01-dawn-canopy  晨曦树冠：暖金天空 + 层叠树冠 + 光柱 + 薄雾
  02-leaf-dapple  叶影光斑：暖米绿底 + 叶形投影 + 柔和光斑
  03-golden-dusk  金色黄昏：暖金天空 + 雾化落日 + 远林剪影
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2560, 1440
OUT = os.path.dirname(os.path.abspath(__file__))

random.seed(20261130)
np.random.seed(20261130)


def vertical_gradient(stops):
    """stops: [(pos, (r,g,b[,a])), ...]，返回 HxWxC float 数组。"""
    ch = len(stops[0][1])
    ys = np.linspace(0, 1, H)
    cols = np.zeros((H, W, ch), dtype=np.float64)
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        mask = (ys >= p0) & (ys <= p1)
        t = (ys[mask] - p0) / max(p1 - p0, 1e-9)
        for k in range(ch):
            cols[mask, :, k] = (c0[k] + (c1[k] - c0[k]) * t)[:, None]
    cols[ys < stops[0][0]] = stops[0][1]
    cols[ys > stops[-1][0]] = stops[-1][1]
    return cols


def radial_glow(img, cx, cy, radius, color, strength=1.0, power=2.2):
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / radius
    a = np.clip(1.0 - d, 0, 1) ** power * strength
    for ch in range(3):
        img[:, :, ch] += (color[ch] - img[:, :, ch]) * a


def soft_disc(img, cx, cy, radius, color, strength=0.9, falloff=2.2):
    """高斯衰减的柔光盘（没有硬边，也就不会出现环）。"""
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / radius
    a = np.exp(-(d * falloff) ** 2) * strength
    for ch in range(3):
        img[:, :, ch] += (color[ch] - img[:, :, ch]) * a


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def composite(base, overlay, alpha=1.0):
    if alpha < 1.0:
        a = overlay.getchannel("A").point(lambda v: int(v * alpha))
        overlay = overlay.copy()
        overlay.putalpha(a)
    return Image.alpha_composite(base, overlay)


def add_grain(img, amount=2.0):
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    noise = np.random.normal(0, amount, arr.shape[:2])[:, :, None]
    return Image.fromarray(np.clip(arr + noise, 0, 255).astype(np.uint8))


def add_vignette(img, strength=0.10, power=2.4):
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xs - W / 2) / (W * 0.62)) ** 2 + ((ys - H / 2) / (H * 0.62)) ** 2)
    arr = arr * (1.0 - np.clip(d, 0, 1) ** power * strength)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def base_rgba(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def leaf_points(cx, cy, length, width, angle):
    """叶形轮廓：两端收尖的纺锤形，按角度旋转。"""
    pts = []
    n = 28
    for i in range(n):
        t = math.pi * i / (n - 1)
        x = length / 2 * math.cos(t)
        y = width / 2 * math.sin(t) * (math.sin(t) ** 0.45)
        pts.append((x, y))
    for i in range(n):
        t = math.pi * i / (n - 1)
        x = length / 2 * math.cos(t) * -1 + length / 2
        y = -width / 2 * math.sin(t) * (math.sin(t) ** 0.45)
        pts.append((x, y))
    ca, sa = math.cos(angle), math.sin(angle)
    out = []
    for x, y in pts:
        out.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return out


# ---------------------------------------------------------------- 01 dawn
def dawn_canopy():
    arr = vertical_gradient([
        (0.00, (250, 245, 229)),
        (0.28, (248, 239, 212)),
        (0.48, (238, 231, 196)),
        (0.64, (214, 220, 172)),
        (0.80, (176, 196, 142)),
        (1.00, (132, 160, 112)),
    ])
    radial_glow(arr, int(W * 0.68), int(H * 0.22), int(H * 0.90), (255, 232, 172), 0.9)
    radial_glow(arr, int(W * 0.20), int(H * 0.06), int(H * 0.50), (255, 250, 226), 0.5)
    base = base_rgba(arr)

    # 光柱
    rays = layer()
    rd = ImageDraw.Draw(rays)
    sx, sy = W * 0.68, H * 0.20
    for i in range(10):
        x = sx + (i - 4.5) * 130 + random.uniform(-40, 40)
        w = random.uniform(26, 80)
        rd.polygon([(sx, sy), (x - w, H), (x + w, H), (sx + 60, sy)],
                   fill=(255, 244, 202, random.randint(10, 24)))
    rays = rays.filter(ImageFilter.GaussianBlur(30))
    base = composite(base, rays)

    # 层叠树冠：远→近，每层铺满整个宽度
    layers = [
        (0.42, (172, 196, 146, 255), 12, 0.30),
        (0.50, (148, 176, 124, 255), 16, 0.45),
        (0.58, (120, 150, 102, 255), 20, 0.70),
        (0.68, (94, 124, 82, 255), 26, 0.90),
        (0.80, (72, 100, 64, 255), 32, 1.00),
    ]
    for pos, color, blur_radius, alpha in layers:
        l = layer()
        d = ImageDraw.Draw(l)
        y0 = H * pos
        # 主冠层：大椭圆连环，保证覆盖
        x = -400
        while x < W + 400:
            rx = random.uniform(260, 520)
            ry = random.uniform(130, 260)
            cy = y0 + random.uniform(-110, 70)
            d.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=color)
            x += rx * random.uniform(0.55, 0.9)
        # 冠层顶部的小叶团
        x = -200
        while x < W + 200:
            rx = random.uniform(60, 150)
            ry = random.uniform(40, 100)
            cy = y0 - random.uniform(60, 190)
            d.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=color)
            x += random.uniform(120, 260)
        # 底部填满：避免漏出天光
        d.rectangle([0, y0 + 160, W, H], fill=color)
        l = l.filter(ImageFilter.GaussianBlur(blur_radius))
        base = composite(base, l, alpha)

    # 薄雾
    mist = vertical_gradient([
        (0.26, (255, 255, 255, 0)),
        (0.44, (255, 253, 246, 52)),
        (0.56, (255, 253, 246, 88)),
        (0.68, (255, 255, 255, 0)),
    ])
    m = Image.fromarray(np.clip(mist, 0, 255).astype(np.uint8)).convert("RGBA")
    m = m.filter(ImageFilter.GaussianBlur(46))
    base = Image.alpha_composite(base, m)

    out = add_vignette(add_grain(base.convert("RGB"), 2.0), 0.10)
    return out


# ---------------------------------------------------------- 02 leaf dapple
def leaf_dapple():
    arr = vertical_gradient([
        (0.00, (252, 248, 232)),
        (0.34, (246, 243, 220)),
        (0.62, (228, 236, 202)),
        (0.82, (204, 220, 176)),
        (1.00, (182, 202, 154)),
    ])
    radial_glow(arr, int(W * 0.26), int(H * 0.16), int(H * 0.85), (255, 250, 224), 0.8)
    radial_glow(arr, int(W * 0.84), int(H * 0.12), int(H * 0.55), (252, 238, 192), 0.5)
    base = base_rgba(arr)

    # 叶影：真正的叶形，深绿半透明
    shadows = layer()
    shd = ImageDraw.Draw(shadows)
    for _ in range(24):
        cx = random.uniform(-100, W + 100)
        cy = random.uniform(H * 0.18, H * 1.05)
        length = random.uniform(260, 560)
        width = length * random.uniform(0.42, 0.6)
        angle = random.uniform(-1.4, 1.4)
        col = random.choice([(78, 102, 64, 58), (70, 94, 58, 46), (92, 116, 76, 40)])
        shd.polygon(leaf_points(cx, cy, length, width, angle), fill=col)
    shadows = shadows.filter(ImageFilter.GaussianBlur(16))
    base = composite(base, shadows)

    # 光斑：暖白柔光，少量大块
    spots = layer()
    sd = ImageDraw.Draw(spots)
    for _ in range(22):
        cx = random.uniform(0, W)
        cy = random.uniform(0, H * 0.9)
        r = random.uniform(80, 240)
        a = random.randint(30, 64)
        sd.ellipse([cx - r, cy - r * 0.85, cx + r, cy + r * 0.85], fill=(255, 249, 222, a))
    spots = spots.filter(ImageFilter.GaussianBlur(26))
    base = composite(base, spots)

    # 几片清晰的叶形高光，增加层次
    highlights = layer()
    hd = ImageDraw.Draw(highlights)
    for _ in range(9):
        cx = random.uniform(0, W)
        cy = random.uniform(H * 0.1, H * 0.75)
        length = random.uniform(120, 260)
        width = length * random.uniform(0.45, 0.6)
        angle = random.uniform(-1.2, 1.2)
        hd.polygon(leaf_points(cx, cy, length, width, angle), fill=(255, 247, 214, 22))
    highlights = highlights.filter(ImageFilter.GaussianBlur(14))
    base = composite(base, highlights)

    out = add_vignette(add_grain(base.convert("RGB"), 2.0), 0.10)
    return out


# ---------------------------------------------------------- 03 golden dusk
def golden_dusk():
    arr = vertical_gradient([
        (0.00, (247, 231, 198)),
        (0.26, (250, 226, 174)),
        (0.46, (248, 212, 150)),
        (0.60, (242, 194, 128)),
        (0.70, (222, 180, 120)),
        (0.84, (176, 156, 110)),
        (1.00, (132, 128, 92)),
    ])
    sun_x, sun_y = int(W * 0.72), int(H * 0.58)
    radial_glow(arr, sun_x, sun_y, int(H * 0.95), (255, 208, 132), 1.0, power=1.8)
    radial_glow(arr, sun_x, sun_y, int(H * 0.34), (255, 240, 198), 0.9, power=1.4)
    soft_disc(arr, sun_x, sun_y, int(H * 0.16), (255, 246, 214), 0.95, falloff=2.6)
    soft_disc(arr, sun_x, sun_y, int(H * 0.07), (255, 250, 232), 0.95, falloff=2.0)
    base = base_rgba(arr)

    # 暖色云带
    clouds = layer()
    cd = ImageDraw.Draw(clouds)
    for _ in range(12):
        cx = random.uniform(-300, W + 300)
        cy = random.uniform(H * 0.08, H * 0.50)
        rx = random.uniform(300, 780)
        ry = random.uniform(36, 96)
        col = random.choice([(255, 236, 194, 46), (255, 224, 172, 40), (248, 212, 158, 34)])
        cd.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col)
    clouds = clouds.filter(ImageFilter.GaussianBlur(42))
    base = composite(base, clouds)

    # 远林剪影：连续的山脊 + 树冠
    forest = layer()
    fd = ImageDraw.Draw(forest)
    ridges = [
        (0.66, (186, 174, 126, 150)),
        (0.72, (156, 152, 108, 190)),
        (0.80, (120, 126, 88, 225)),
        (0.88, (86, 96, 68, 255)),
    ]
    for pos, col in ridges:
        y = H * pos
        fd.rectangle([0, y + 130, W, H], fill=col)
        x = -300
        while x < W + 300:
            rx = random.uniform(150, 360)
            ry = random.uniform(36, 96)
            fd.ellipse([x - rx, y - ry, x + rx, y + ry], fill=col)
            x += rx * random.uniform(0.7, 1.1)
    forest = forest.filter(ImageFilter.GaussianBlur(14))
    base = composite(base, forest)

    # 雾中落日：一层极淡的暖纱压在山脊上
    haze = vertical_gradient([
        (0.52, (255, 236, 196, 0)),
        (0.60, (255, 236, 196, 30)),
        (0.68, (255, 232, 186, 46)),
        (0.76, (255, 236, 196, 0)),
    ])
    hm = Image.fromarray(np.clip(haze, 0, 255).astype(np.uint8)).convert("RGBA")
    hm = hm.filter(ImageFilter.GaussianBlur(30))
    base = composite(base, hm)

    out = add_vignette(add_grain(base.convert("RGB"), 2.0), 0.12)
    return out


def main():
    jobs = {
        "01-dawn-canopy.webp": dawn_canopy,
        "02-leaf-dapple.webp": leaf_dapple,
        "03-golden-dusk.webp": golden_dusk,
    }
    for name, fn in jobs.items():
        img = fn()
        path = os.path.join(OUT, name)
        img.save(path, "WEBP", quality=88, method=6)
        print(f"{name}: {img.size[0]}x{img.size[1]}, {os.path.getsize(path) // 1024} KB")


if __name__ == "__main__":
    main()
