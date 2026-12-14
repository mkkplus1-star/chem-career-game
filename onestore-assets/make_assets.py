#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""원스토어 판매정보용 이미지 — 아이콘 512×512 · 그래픽 1024×578 (《화학 전공 인생 시뮬레이션》)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
FONT = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
if not os.path.exists(FONT):
    FONT = "/usr/share/fonts/truetype/noto/NotoSansCJKkr-Regular.ttf"

# 1) 아이콘: 저장소의 512 아이콘을 그대로 쓴다
icon = Image.open(os.path.join(ROOT, "icons", "icon-512.png")).convert("RGB")
if icon.size != (512, 512):
    icon = icon.resize((512, 512), Image.LANCZOS)
icon.save(os.path.join(HERE, "icon-512x512.png"), optimize=True)

# 2) 그래픽 1024×578: 아이콘 + 제목/부제
W, H = 1024, 578
bg = Image.new("RGB", (W, H), (12, 36, 54))
d = ImageDraw.Draw(bg)
for y in range(H):
    t = y / (H - 1)
    d.line([(0, y), (W, y)], fill=(int(12 + 14 * t), int(36 + 20 * t), int(54 + 22 * t)))

ic = icon.crop((86, 86, 426, 426)).resize((340, 340), Image.LANCZOS).convert("RGBA")
mask = Image.new("L", (340, 340), 0)
md = ImageDraw.Draw(mask)
cx = cy = 169
for r in range(170, 0, -1):
    a = 255 if r <= 102 else int(255 * ((170 - r) / 68.0) ** 1.2)
    md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=max(0, min(255, a)))
ic.putalpha(mask)
bg.paste(ic, (80, 109), ic)

f_big = ImageFont.truetype(FONT, 48)
f_mid = ImageFont.truetype(FONT, 30)
f_small = ImageFont.truetype(FONT, 24)

x = 470
d.text((x, 104), "화학 전공", font=f_big, fill=(255, 255, 255))
d.text((x, 164), "인생 시뮬레이션", font=f_big, fill=(255, 255, 255))
d.text((x, 246), "입학부터 은퇴까지 46년", font=f_mid, fill=(103, 232, 249))
d.text((x, 302), "화학·토익 퀴즈로 학점·스펙을 쌓고", font=f_small, fill=(203, 213, 225))
d.text((x, 340), "취업·전문직·CEO·석좌교수까지", font=f_small, fill=(203, 213, 225))
d.text((x, 400), "퀴즈 522문항 · 진로 16루트 · 엔딩 34종", font=f_small, fill=(148, 163, 184))
d.text((x, 438), "무료 · 광고 시청은 선택", font=f_small, fill=(148, 163, 184))

bg.save(os.path.join(HERE, "graphic-1024x578.png"), optimize=True)

for name in ("icon-512x512.png", "graphic-1024x578.png"):
    p = os.path.join(HERE, name)
    im = Image.open(p)
    print(name, im.size, os.path.getsize(p), "bytes")
