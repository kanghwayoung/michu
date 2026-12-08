#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""카카오톡 채널 프로필·커버 이미지를 만든다.

로고는 새로 그리지 않고 확정된 워드마크 assets/img/michu-wordmark.svg
(DM Serif Display 외곽선, I만 핫핑크 #D6287B)를 그대로 래스터화해 쓴다.
바탕은 매거진 크림 #FDFBF7, 글자는 다크그레이 #2E2E34 / 웜그레이 #73737A.

규격 근거(2026-12-08 확인)
- 프로필 사진: 640x640 권장, 최대 10MB, jpg/jpeg/png
  (카카오비즈니스 파트너센터 가이드 '채널 정보 입력' / '프로필 카드')
- 채널홈 배경(커버) 사진: 800x346 권장, 최대 10MB
  텍스트는 상하 55px·좌우 80px 안쪽에 둔다
  (카카오톡채널 관리자센터 이용가이드 '채널 홈 꾸미기')
- 브랜드 카드: 16:9 / 1:1 / 3:4 권장 → 정사각 1080x1080으로 만든다
"""
from pathlib import Path
import io

import resvg_py
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SVG = ROOT / "assets" / "img" / "michu-wordmark.svg"
OUT = ROOT.parent.parent / "downloads"
OUT.mkdir(parents=True, exist_ok=True)

CREAM = (253, 251, 247)
INK = (46, 46, 52)
GRAY = (115, 115, 122)

SERIF_KR = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.otf"
SANS_KR = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf"

SVG_STR = SVG.read_text(encoding="utf-8")
SVG_W, SVG_H = 1067.26, 236.64
SS = 4  # 워드마크는 4배로 그린 뒤 줄여 가장자리를 다듬는다


def wordmark(width: int) -> Image.Image:
    """확정 워드마크를 지정한 가로 폭의 RGBA 이미지로 래스터화."""
    w, h = width * SS, int(round(width * SS * SVG_H / SVG_W))
    data = resvg_py.svg_to_bytes(svg_string=SVG_STR, width=w, height=h)
    img = Image.open(io.BytesIO(bytes(data))).convert("RGBA")
    return img.resize((width, int(round(width * SVG_H / SVG_W))), Image.LANCZOS)


def tracked_width(text, font, tracking):
    if not text:
        return 0
    return sum(font.getlength(c) for c in text) + tracking * (len(text) - 1)


def draw_tracked(d, x, y, text, font, fill, tracking, anchor="ls"):
    cx = x
    for i, ch in enumerate(text):
        d.text((cx, y), ch, font=font, fill=fill, anchor=anchor)
        cx += font.getlength(ch)
        if i < len(text) - 1:
            cx += tracking
    return cx


def caption_line(img, cx, baseline, kr_size, en_size):
    """'월간 미추' (세리프) + '· VOL. 01 · DECEMBER 2026' (산스).

    자간은 지면의 .masthead-kr / .head-vol 과 같은 0.22em 으로 맞춘다.
    """
    d = ImageDraw.Draw(img)
    f_kr = ImageFont.truetype(SERIF_KR, kr_size)
    f_en = ImageFont.truetype(SANS_KR, en_size)
    gap_kr, gap_en = kr_size * 0.22, en_size * 0.22
    kr = "월간 미추"
    en = "·  VOL. 01  ·  DECEMBER 2026"
    w_kr = tracked_width(kr, f_kr, gap_kr)
    w_en = tracked_width(en, f_en, gap_en)
    total = w_kr + kr_size * 0.5 + w_en
    x = cx - total / 2
    draw_tracked(d, x, baseline, kr, f_kr, INK, gap_kr)
    draw_tracked(d, x + w_kr + kr_size * 0.5, baseline, en, f_en, GRAY, gap_en)
    return total


def build(size, word_width, word_center_y, cap_baseline=None):
    W, H = size
    img = Image.new("RGB", (W, H), CREAM)
    wm = wordmark(word_width)
    img.paste(wm, (int(round((W - wm.width) / 2)),
                   int(round(word_center_y - wm.height / 2))), wm)
    if cap_baseline:
        caption_line(img, W / 2, cap_baseline,
                     kr_size=max(13, int(W * 0.030)),
                     en_size=max(10, int(W * 0.017)))
    return img


def save_png(img, name, limit=1_000_000):
    path = OUT / name
    img.save(path, "PNG", optimize=True)
    assert path.stat().st_size <= limit, (name, path.stat().st_size)
    print(f"{path}  {img.size[0]}x{img.size[1]}  {path.stat().st_size/1024:.0f}KB")


# 1) 프로필 — 500x500(작업 지시) / 640x640(카카오 권장)
save_png(build((500, 500), 400, 250), "michu-kakao-profile.png")
save_png(build((640, 640), 512, 320), "michu-kakao-profile-640.png")

# 2) 커버 — 정사각 1080x1080(브랜드 카드 1:1)
save_png(build((1080, 1080), 670, 502, cap_baseline=644), "michu-kakao-cover.png")

# 3) 채널홈 배경 사진 — 800x346, 텍스트는 안전영역(상하 55·좌우 80) 안
wide = build((800, 346), 420, 148, cap_baseline=238)
save_png(wide, "michu-kakao-cover-800x346.png")
jpg = OUT / "michu-kakao-cover-800x346.jpg"
wide.save(jpg, "JPEG", quality=92, optimize=True, subsampling=0)
print(f"{jpg}  {wide.size[0]}x{wide.size[1]}  {jpg.stat().st_size/1024:.0f}KB")
