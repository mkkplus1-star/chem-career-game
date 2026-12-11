#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""화학 전공 커리어 키우기 — PWA / MS 스토어 아이콘 생성기.

    python3 ms-store/make_icons.py

아트: 남색 배경 + 청록 삼각플라스크(액체·기포). 화학 테마.
출력: icons/            (manifest 아이콘·maskable·파비콘·애플터치)
      ms-store/icon-1024.png        (원본)
      ms-store/listing/app-icon-300x300.png (파트너 센터 스토어 로고)
      ms-store/listing/package-logo-1024.png (MSIX 패키지 로고 원본)
"""
import math
import pathlib

from PIL import Image, ImageDraw, ImageFilter

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / 'icons'
LISTING = HERE / 'listing'

S = 1024
SS = 2
W = S * SS

BG_TOP = (18, 29, 48)       # #121D30
BG_BOTTOM = (8, 12, 21)     # #080C15
CYAN_TOP = (103, 232, 249)  # #67E8F9
CYAN_BOTTOM = (6, 148, 162) # #0694A2
WHITE = (232, 240, 249)


def _lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def background(size=W):
    img = Image.new('RGB', (size, size), BG_BOTTOM)
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=_lerp(BG_TOP, BG_BOTTOM, y / (size - 1)))
    glow = Image.new('L', (size, size), 0)
    gd = ImageDraw.Draw(glow)
    r = int(size * 0.35)
    gd.ellipse([size // 2 - r, int(size * 0.55) - r,
                size // 2 + r, int(size * 0.55) + r], fill=55)
    glow = glow.filter(ImageFilter.GaussianBlur(size * 0.085))
    img.paste(Image.new('RGB', (size, size), (34, 211, 238)), (0, 0), glow)
    return img


def gradient_fill(size, top, bottom):
    img = Image.new('RGB', (size, size), bottom)
    d = ImageDraw.Draw(img)
    for y in range(size):
        d.line([(0, y), (size, y)], fill=_lerp(top, bottom, y / (size - 1)))
    return img


def flask_polygon(size, inset=0.0):
    """목이 달린 삼각플라스크 실루엣. inset>0 이면 중심으로 축소."""
    cx, cy = size * 0.5, size * 0.56
    pts = [
        (0.448, 0.250), (0.448, 0.395), (0.250, 0.762), (0.238, 0.800),
        (0.248, 0.840), (0.286, 0.862), (0.714, 0.862), (0.752, 0.840),
        (0.762, 0.800), (0.750, 0.762), (0.552, 0.395), (0.552, 0.250),
    ]
    if inset:
        pts = [(size * px, size * py) for px, py in pts]
        pts = [(cx + (x - cx) * (1 - inset), cy + (y - cy) * (1 - inset)) for x, y in pts]
    else:
        pts = [(size * px, size * py) for px, py in pts]
    return pts


def rounded_mask(size, points, radius):
    m = Image.new('L', (size, size), 0)
    ImageDraw.Draw(m).polygon(points, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(radius))
    return m.point(lambda v: 255 if v > 127 else 0)


def body_width(size, y):
    """y(0~1) 높이에서 플라스크 몸통의 안쪽 좌·우 x(px)."""
    t = (y - 0.395) / (0.800 - 0.395)
    t = max(0.0, min(1.0, t))
    lx = 0.448 + (0.238 - 0.448) * t
    rx = 0.552 + (0.762 - 0.552) * t
    return size * lx, size * rx


def art(size=S):
    k = size / S
    img = background(size)

    outer = rounded_mask(size, flask_polygon(S), size * 0.012)
    # 플라스크 그림자
    sh = outer.filter(ImageFilter.GaussianBlur(size * 0.025))
    img.paste(Image.new('RGB', (size, size), (0, 0, 0)),
              (0, int(size * 0.012)), sh.point(lambda v: int(v * 0.5)))

    # 흰 외곽선
    img.paste(Image.new('RGB', (size, size), WHITE), (0, 0), outer)

    # 안쪽을 배경 그라데이션으로 되돌려 테두리만 남긴다
    inner_mask = rounded_mask(size, flask_polygon(S, inset=0.055), size * 0.010)
    bg = background(size)
    img.paste(bg, (0, 0), inner_mask)

    # 액체 (바닥에서 y=0.655 까지, 살짝 물결)
    liquid = Image.new('L', (size, size), 0)
    ld = ImageDraw.Draw(liquid)
    top = size * 0.655
    wave = [(0, size * 1.0)]
    steps = 80
    for i in range(steps + 1):
        x = size * i / steps
        y = top + math.sin(i / steps * math.pi * 2.2) * size * 0.012
        wave.append((x, y))
    wave.append((size, size * 1.0))
    ld.polygon(wave, fill=255)
    liquid = Image.composite(liquid, Image.new('L', (size, size), 0), inner_mask)
    liq_fill = gradient_fill(size, CYAN_TOP, CYAN_BOTTOM)
    img.paste(liq_fill, (0, 0), liquid)

    # 기포 3개 (액체 안)
    bubbles = Image.new('L', (size, size), 0)
    bd = ImageDraw.Draw(bubbles)
    for cx, cy, r in ((0.395, 0.760, 0.040), (0.560, 0.710, 0.027), (0.475, 0.822, 0.021)):
        bd.ellipse([size * cx - size * r, size * cy - size * r,
                    size * cx + size * r, size * cy + size * r], fill=190)
    bubbles = Image.composite(bubbles, Image.new('L', (size, size), 0), inner_mask)
    img.paste(Image.new('RGB', (size, size), (236, 254, 255)), (0, 0), bubbles)

    # 목 위쪽 입구(테두리 링)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([size * 0.398, size * 0.183, size * 0.602, size * 0.246],
                        radius=size * 0.031, fill=WHITE)
    d.ellipse([size * 0.438, size * 0.199, size * 0.562, size * 0.225],
              fill=(12, 19, 32))

    # 올라가는 기포(플라스크 밖, 연한 점)
    d = ImageDraw.Draw(img)
    for cx, cy, r, a in ((0.678, 0.372, 0.011, 95), (0.714, 0.306, 0.007, 70)):
        dot = Image.new('L', (size, size), 0)
        ImageDraw.Draw(dot).ellipse([size * cx - size * r, size * cy - size * r,
                                     size * cx + size * r, size * cy + size * r], fill=a)
        img.paste(Image.new('RGB', (size, size), (165, 243, 252)), (0, 0), dot)
    return img


def square(img: Image.Image, size: int, scale: float = 1.0) -> Image.Image:
    canvas = img.resize((size, size), Image.LANCZOS)
    if scale >= 0.999:
        return canvas
    bg = canvas.getpixel((1, 1))
    out = Image.new('RGB', (size, size), bg)
    inner = int(round(size * scale))
    off = (size - inner) // 2
    out.paste(canvas.resize((inner, inner), Image.LANCZOS), (off, off))
    return out


def main() -> None:
    base = art(S)
    OUT.mkdir(parents=True, exist_ok=True)
    LISTING.mkdir(parents=True, exist_ok=True)

    base.save(HERE / 'icon-1024.png', optimize=True)
    for size in (192, 512, 1024):
        square(base, size).save(OUT / f'icon-{size}.png', optimize=True)
    for size in (192, 512):
        square(base, size, 0.78).save(OUT / f'icon-maskable-{size}.png', optimize=True)
    square(base, 180).save(OUT / 'apple-touch-icon-180.png', optimize=True)
    for size in (16, 32, 48):
        square(base, size).save(OUT / f'favicon-{size}.png', optimize=True)

    square(base, 300).save(LISTING / 'app-icon-300x300.png', optimize=True)
    square(base, 1024).save(LISTING / 'package-logo-1024.png', optimize=True)

    for p in sorted(OUT.iterdir()):
        print(p.name, Image.open(p).size, p.stat().st_size)
    print('listing:', sorted(x.name for x in LISTING.iterdir()))


if __name__ == '__main__':
    main()
