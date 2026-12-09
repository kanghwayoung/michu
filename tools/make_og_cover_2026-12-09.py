#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""공유 썸네일 og-cover.png(1200x630)를 확정 워드마크로 다시 만든다.

2026-12-07 확정된 벡터 워드마크 assets/img/michu-wordmark.svg(DM Serif Display
외곽선, I만 핫핑크 #D6287B)를 그대로 래스터화하고, 이중 괘선과 종이 바탕
#FCFBF9·잉크 #2E2E34로 마스트헤드만 앉힌다. 새 로고·새 색은 만들지 않는다.

구성(위에서 아래)
- 위 이중 괘선(잉크 1.5px + 핑크 1px, 전체 4px) — 지면 .rule-double-top과 같은 값
- 워드마크 MICHU
- 가운데 이중 괘선(잉크 1.5 + 잉크 1) — .rule-double-mid와 같은 값
- '월간 미추' (명조, 자간 0.22em)
- '발행인 강화영 — 조국혁신당 미추홀구지역위원장' (산스, 웜그레이 #73737A)

make_kakao_images.py와 같은 방식(resvg_py 래스터화 + PIL 조판)이고, 2배로
그린 뒤 LANCZOS로 줄여 괘선과 글자 가장자리를 다듬는다.
"""
from pathlib import Path
import io

import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "img" / "michu-wordmark.svg"
OUT = Path(__file__).resolve().parent / "out" / "og-2026-12-09"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 1200, 630
S = 2  # 작업 배율

PAPER = (252, 251, 249)   # #FCFBF9
INK = (46, 46, 52)        # #2E2E34
GRAY = (115, 115, 122)    # #73737A
PINK = (214, 40, 123)     # #D6287B

SERIF_KR = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"
SANS_KR = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

SVG_STR = SVG.read_text(encoding="utf-8")
SVG_W, SVG_H = 1067.26, 236.64
SS = 4  # 워드마크는 4배로 그린 뒤 줄여 다듬는다


def wordmark(width):
    """확정 워드마크를 지정한 가로 폭(px)의 RGBA 이미지로 래스터화."""
    w = width * SS
    h = int(round(width * SS * SVG_H / SVG_W))
    data = resvg_py.svg_to_bytes(svg_string=SVG_STR, width=w, height=h)
    img = Image.open(io.BytesIO(bytes(data))).convert("RGBA")
    return img.resize((width, int(round(width * SVG_H / SVG_W))), Image.LANCZOS)


def tracked_width(text, font, tracking):
    if not text:
        return 0
    return sum(font.getlength(c) for c in text) + tracking * (len(text) - 1)


def draw_tracked(d, x, y, text, font, fill, tracking):
    cx = x
    for i, ch in enumerate(text):
        d.text((cx, y), ch, font=font, fill=fill, anchor="ls")
        cx += font.getlength(ch)
        if i < len(text) - 1:
            cx += tracking
    return cx


def rule_double(d, x0, x1, y, color_a=INK, color_b=PINK, th_a=1.5, th_b=1.0):
    """전체 4px 이중 괘선: 위 th_a, 아래 th_b (지면 border 값과 같다)."""
    b = 4.0
    d.rectangle([x0, y, x1, y + th_a], fill=color_a)
    d.rectangle([x0, y + b - th_b, x1, y + b], fill=color_b)


def build(path, bottom_rule=False, kr_size=38, pub_size=20, kr_base=496, pub_base=540):
    w, h = W * S, H * S
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)

    def sc(v):
        return v * S

    margin = 100
    x0, x1 = sc(margin), sc(W - margin)

    # 1) 위 이중 괘선
    rule_double(d, x0, x1, sc(70))

    # 2) 워드마크 (가로 760px, 화면 가운데)
    wm_w = 760
    wm = wordmark(wm_w * S)
    wm_top = sc(288) - wm.height // 2
    img.paste(wm, (int((w - wm.width) / 2), int(wm_top)), wm)

    # 3) 가운데 이중 괘선 (잉크 + 잉크)
    rule_double(d, x0, x1, sc(428), color_b=INK)

    # 4) 월간 미추
    f_kr = ImageFont.truetype(SERIF_KR, sc(kr_size))
    kr = "월간 미추"
    tr = kr_size * 0.22
    kw = tracked_width(kr, f_kr, sc(tr))
    draw_tracked(d, (w - kw) / 2 + sc(tr) / 2, sc(kr_base), kr, f_kr, INK, sc(tr))

    # 5) 발행인
    f_pub = ImageFont.truetype(SANS_KR, sc(pub_size))
    pub = "발행인 강화영 — 조국혁신당 미추홀구지역위원장"
    pw = f_pub.getlength(pub)
    d.text(((w - pw) / 2, sc(pub_base)), pub, font=f_pub, fill=GRAY, anchor="ls")

    if bottom_rule:
        rule_double(d, x0, x1, sc(560))

    img = img.resize((W, H), Image.LANCZOS)
    img.save(path, "PNG", optimize=True)
    print(f"{path}  {img.size[0]}x{img.size[1]}  {path.stat().st_size/1024:.1f}KB")
    return path


if __name__ == "__main__":
    # 채택: 위아래 이중 괘선으로 마스트헤드를 닫은 B안
    build(ROOT / "assets" / "img" / "og-cover-2026-12.png", bottom_rule=True)
    # 기록용 시안(괘선 없는 A안)
    build(OUT / "og-cover-A-no-bottom-rule.png")
