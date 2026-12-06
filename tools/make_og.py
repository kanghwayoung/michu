#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""og-cover.png(1200x630)와 파비콘을 만든다.

카카오톡·문자로 링크를 보낼 때 뜨는 대표 이미지. 글꼴은 이 작업 환경에 있는
DM Serif Display / Noto Serif CJK KR / Noto Sans CJK KR 를 쓴다(구글 폰트 OFL).
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

PAPER = (252, 251, 249)
INK = (38, 38, 43)
GRAY = (115, 115, 122)
RULE = (216, 214, 210)
PINK = (214, 40, 123)

DM = "/workspace/work/magazine-logo/fonts/DMSerifDisplay-Regular.ttf"
SERIF_KR = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"
SANS_KR = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

W, H = 1200, 630
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def tracked_width(text, font, tracking):
    w = 0
    for i, ch in enumerate(text):
        w += font.getlength(ch)
        if i < len(text) - 1:
            w += tracking
    return w


def draw_tracked(x, y, text, font, fill, tracking, anchor="ls"):
    """글자 사이를 띄워 그린다. anchor 'ls'=왼쪽 기준선."""
    cx = x
    for i, ch in enumerate(text):
        d.text((cx, y), ch, font=font, fill=fill, anchor=anchor)
        cx += font.getlength(ch) + tracking
    return cx


# 괘선 (위 이중선, 아래 실선)
d.line([(64, 46), (1136, 46)], fill=INK, width=1)
d.line([(64, 51), (1136, 51)], fill=RULE, width=1)

f_label = ImageFont.truetype(SANS_KR, 15)
draw_tracked(64, 78, "MONTHLY MAGAZINE", f_label, GRAY, 5.2)
vol = "VOL. 01  ·  DECEMBER 2026"
vw = tracked_width(vol, f_label, 3.4)
draw_tracked(1136 - vw, 78, vol, f_label, GRAY, 3.4)

# MICHU — I 만 핑크
f_big = ImageFont.truetype(DM, 170)
parts = [("M", INK), ("I", PINK), ("CHU", INK)]
tracking = 7
total = sum(f_big.getlength(t) for t, _ in parts) + tracking * (len(parts) + 1)
x = (W - total) / 2
base = 342
for i, (t, color) in enumerate(parts):
    cx = x
    for ch in t:
        d.text((cx, base), ch, font=f_big, fill=color, anchor="ls")
        cx += f_big.getlength(ch) + tracking
    x = cx + tracking

# 월간 미추
f_kr = ImageFont.truetype(SERIF_KR, 50)
kr = "월간 미추"
kr_tracking = 26
kw = tracked_width(kr, f_kr, kr_tracking)
draw_tracked((W - kw) / 2, 424, kr, f_kr, INK, kr_tracking)

# 발행인
f_pub = ImageFont.truetype(SANS_KR, 21)
pub = "발행인 강화영 — 조국혁신당 미추홀구지역위원장"
pw = f_pub.getlength(pub)
d.text(((W - pw) / 2, 478), pub, font=f_pub, fill=GRAY, anchor="ls")

# 바닥 괘선과 태그라인
d.line([(64, 552), (1136, 552)], fill=RULE, width=1)
f_tag = ImageFont.truetype(SANS_KR, 14)
draw_tracked(64, 590, "LOCAL  ·  CULTURE  ·  PEOPLE", f_tag, GRAY, 4.2)

tag2 = "WE \u2665 MICHU"
w2 = tracked_width(tag2, f_tag, 4.2)
cx = 1136 - w2
for i, ch in enumerate(tag2):
    d.text((cx, 590), ch, font=f_tag, fill=PINK if ch == "\u2665" else GRAY, anchor="ls")
    cx += f_tag.getlength(ch) + 4.2

img.save(OUT / "og-cover.png", optimize=True)

# 파비콘 — 종이 바탕에 M과 핑크 세로획(I)
fav = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" fill="#FCFBF9"/>
  <rect x="0.5" y="0.5" width="63" height="63" fill="none" stroke="#26262B" stroke-width="1"/>
  <text x="21" y="45" font-family="Georgia, 'Times New Roman', serif" font-size="34" text-anchor="middle" fill="#26262B">M</text>
  <rect x="36" y="21" width="6" height="24" fill="#D6287B"/>
  <rect x="44" y="21" width="2" height="24" fill="#26262B"/>
</svg>
"""
(OUT / "favicon.svg").write_text(fav, encoding="utf-8")
print("saved", OUT / "og-cover.png", Image.open(OUT / "og-cover.png").size)
