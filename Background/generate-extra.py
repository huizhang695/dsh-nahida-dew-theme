"""生成纳西妲主题的补充背景图（原创，Pillow 绘制，不含第三方素材）。

输出三张 2560x1440 WebP：
  04-moonlit-glow   月夜萤火：深绿夜空 + 柔月 + 萤火 + 林影
  05-mushroom-grove 蘑菇林：晨光 + 柔和蘑菇群 + 草坡
  06-rain-mist     雨林晨雾：层叠树冠 + 光柱 + 露珠光斑
"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2560, 1440
OUT = os.path.dirname(os.path.abspath(__file__))

random.seed(20261201)
np.random.seed(20261201)


def vertical_gradient(stops):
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


def add_vignette(img, strength=0.12, power=2.4):
    arr = np.asarray(img.convert("RGB"), dtype=np.float64)
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xs - W / 2) / (W * 0.62)) ** 2 + ((ys - H / 2) / (H * 0.62)) ** 2)
    arr = arr * (1.0 - np.clip(d, 0, 1) ** power * strength)[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def base_rgba(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


def canopy_band(base, pos, color, blur, alpha, rx_range=(240, 520), ry_range=(90, 200), jitter=80):
    l = layer()
    d = ImageDraw.Draw(l)
    y = H * pos
    x = -400
    while x < W + 400:
        rx = random.uniform(*rx_range)
        ry = random.uniform(*ry_range)
        cy = y + random.uniform(-jitter, jitter * 0.5)
        d.ellipse([x - rx, cy - ry, x + rx, cy + ry], fill=color)
        x += rx * random.uniform(0.55, 0.9)
    d.rectangle([0, y + 140, W, H], fill=color)
    l = l.filter(ImageFilter.GaussianBlur(blur))
    return composite(base, l, alpha)


# ---------------------------------------------------------- 04 moonlit glow
def moonlit_glow():
    arr = vertical_gradient([
        (0.00, (10, 22, 16)),
        (0.30, (16, 34, 24)),
        (0.55, (24, 48, 34)),
        (0.75, (18, 36, 26)),
        (1.00, (8, 16, 12)),
    ])
    soft_disc(arr, int(W * 0.72), int(H * 0.18), int(H * 0.055), (246, 240, 206), 0.95, 2.6)
    soft_disc(arr, int(W * 0.72), int(H * 0.18), int(H * 0.16), (240, 230, 190), 0.55, 2.0)
    radial_glow(arr, int(W * 0.72), int(H * 0.18), int(H * 0.85), (200, 220, 170), 0.30)
    base = base_rgba(arr)

    # 远林剪影
    base = canopy_band(base, 0.76, (10, 20, 14, 255), 16, 1.0)
    base = canopy_band(base, 0.86, (6, 12, 8, 255), 22, 1.0)

    # 萤火
    flies = layer()
    fd = ImageDraw.Draw(flies)
    for _ in range(48):
        x = random.uniform(0, W)
        y = random.uniform(H * 0.18, H * 0.88)
        r = random.uniform(1.6, 6.5)
        a = random.randint(130, 230)
        fd.ellipse([x - r * 2.6, y - r * 2.6, x + r * 2.6, y + r * 2.6], fill=(255, 236, 150, int(a * 0.22)))
        fd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 242, 176, a))
    flies = flies.filter(ImageFilter.GaussianBlur(1.4))
    base = composite(base, flies)

    # 薄雾
    mist = vertical_gradient([
        (0.42, (200, 230, 190, 0)),
        (0.56, (200, 230, 190, 26)),
        (0.68, (200, 230, 190, 0)),
    ])
    m = Image.fromarray(np.clip(mist, 0, 255).astype(np.uint8)).convert("RGBA")
    base = composite(base, m.filter(ImageFilter.GaussianBlur(40)))

    return add_vignette(add_grain(base.convert("RGB"), 2.0), 0.18)


# ---------------------------------------------------------- 05 mushroom grove
def misty_bloom():
    arr = vertical_gradient([
        (0.00, (250, 246, 232)),
        (0.35, (244, 242, 220)),
        (0.60, (228, 234, 200)),
        (0.82, (206, 220, 176)),
        (1.00, (176, 198, 148)),
    ])
    radial_glow(arr, int(W * 0.30), int(H * 0.12), int(H * 0.85), (255, 248, 220), 0.70)
    radial_glow(arr, int(W * 0.82), int(H * 0.18), int(H * 0.60), (255, 236, 200), 0.50)
    base = base_rgba(arr)

    palette = [(255, 250, 236), (255, 240, 214), (246, 214, 196), (240, 226, 202), (255, 252, 240)]

    # 远景花海：大量柔焦光斑
    blooms = layer()
    bd = ImageDraw.Draw(blooms)
    for _ in range(110):
        x = random.uniform(0, W)
        y = random.uniform(H * 0.28, H * 1.02)
        r = random.uniform(20, 96)
        col = random.choice(palette) + (random.randint(50, 120),)
        bd.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=col)
    blooms = blooms.filter(ImageFilter.GaussianBlur(28))
    base = composite(base, blooms)

    # 近景花点：半虚，带一点亮心
    near = layer()
    nd = ImageDraw.Draw(near)
    for _ in range(48):
        x = random.uniform(0, W)
        y = random.uniform(H * 0.55, H * 1.02)
        r = random.uniform(10, 42)
        a = random.randint(90, 170)
        col = random.choice(palette)
        nd.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=col + (a,))
        nd.ellipse([x - r * 0.45, y - r * 0.35, x + r * 0.45, y + r * 0.35], fill=(255, 252, 238, min(255, a + 40)))
    near = near.filter(ImageFilter.GaussianBlur(6))
    base = composite(base, near)

    # 薄雾
    mist = vertical_gradient([
        (0.18, (255, 255, 255, 0)),
        (0.34, (255, 253, 246, 30)),
        (0.50, (255, 253, 246, 40)),
        (0.66, (255, 255, 255, 0)),
    ])
    m = Image.fromarray(np.clip(mist, 0, 255).astype(np.uint8)).convert("RGBA")
    base = composite(base, m.filter(ImageFilter.GaussianBlur(34)))

    return add_vignette(add_grain(base.convert("RGB"), 2.0), 0.10)


# ---------------------------------------------------------- 06 rain mist
def rain_mist():
    arr = vertical_gradient([
        (0.00, (234, 244, 226)),
        (0.24, (216, 234, 208)),
        (0.50, (190, 216, 182)),
        (0.72, (164, 196, 158)),
        (1.00, (128, 164, 126)),
    ])
    radial_glow(arr, int(W * 0.48), int(H * 0.10), int(H * 0.95), (255, 250, 230), 0.65)
    radial_glow(arr, int(W * 0.86), int(H * 0.22), int(H * 0.55), (222, 240, 190), 0.45)
    base = base_rgba(arr)

    # 光柱
    rays = layer()
    rd = ImageDraw.Draw(rays)
    sx, sy = W * 0.48, H * 0.06
    for i in range(9):
        x = sx + (i - 4) * 140 + random.uniform(-30, 30)
        w = random.uniform(24, 70)
        rd.polygon([(sx, sy), (x - w, H), (x + w, H), (sx + 50, sy)],
                   fill=(255, 248, 214, random.randint(8, 20)))
    rays = rays.filter(ImageFilter.GaussianBlur(28))
    base = composite(base, rays)

    # 层叠树冠
    base = canopy_band(base, 0.30, (150, 180, 150, 255), 26, 0.45)
    base = canopy_band(base, 0.46, (120, 154, 120, 255), 30, 0.65)
    base = canopy_band(base, 0.62, (96, 134, 98, 255), 36, 0.85)
    base = canopy_band(base, 0.80, (74, 110, 80, 255), 40, 1.0)

    # 露珠光斑
    dew = layer()
    dd = ImageDraw.Draw(dew)
    for _ in range(120):
        x = random.uniform(0, W)
        y = random.uniform(H * 0.12, H * 0.9)
        r = random.choice([random.uniform(2, 6), random.uniform(6, 14)])
        a = random.randint(60, 150)
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 253, 236, a))
    dew = dew.filter(ImageFilter.GaussianBlur(2))
    base = composite(base, dew)

    # 薄雾
    mist = vertical_gradient([
        (0.18, (255, 255, 255, 0)),
        (0.32, (255, 253, 246, 30)),
        (0.46, (255, 253, 246, 46)),
        (0.60, (255, 255, 255, 0)),
    ])
    m = Image.fromarray(np.clip(mist, 0, 255).astype(np.uint8)).convert("RGBA")
    base = composite(base, m.filter(ImageFilter.GaussianBlur(34)))

    return add_vignette(add_grain(base.convert("RGB"), 2.0), 0.10)


def main():
    jobs = {
        "04-moonlit-glow.webp": moonlit_glow,
        "05-misty-bloom.webp": misty_bloom,
        "06-rain-mist.webp": rain_mist,
    }
    for name, fn in jobs.items():
        img = fn()
        path = os.path.join(OUT, name)
        img.save(path, "WEBP", quality=88, method=6)
        print(f"{name}: {img.size[0]}x{img.size[1]}, {os.path.getsize(path) // 1024} KB")


if __name__ == "__main__":
    main()
