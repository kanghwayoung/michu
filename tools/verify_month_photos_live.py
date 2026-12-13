# -*- coding: utf-8 -*-
"""라이브(/test1-8F3K2/) 표지·포토 갤러리 검증 캡처.

사용: python3 tools/verify_month_photos_live.py [prefix]
확인: HTTP 200 · noindex · 이미지 로드 · 가로 넘침 0 — 스크린샷은 .verify/에 남긴다.
"""
import sys
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "live-month"
OUT = "/workspace/work/michu-web/.verify"
BASE = "https://magazine.kanghwayoung.com/test1-8F3K2"


def clip_of(pg, sel, pad=10):
    return pg.evaluate(
        """([sel, pad]) => {
            const el = document.querySelector(sel);
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return {x: Math.max(0, r.left - pad), y: Math.max(0, r.top + window.scrollY - pad),
                    width: r.width + pad * 2, height: r.height + pad * 2};
        }""",
        [sel, pad],
    )


def shoot(pg, name, sel, pad=10):
    c = clip_of(pg, sel, pad)
    if not c:
        print("  MISSING", sel)
        return
    pg.screenshot(path=f"{OUT}/{PREFIX}-{name}.png", clip=c, full_page=True)


def state(pg):
    return pg.evaluate(
        """() => ({
            robots: (document.querySelector('meta[name=robots]') || {}).content,
            overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            imgs: Array.from(document.querySelectorAll('.shot img')).map(i => ({
                src: i.currentSrc.split('/').pop(), w: i.naturalWidth, h: i.naturalHeight,
                cw: Math.round(i.getBoundingClientRect().width),
                ch: Math.round(i.getBoundingClientRect().height) })),
        })"""
    )


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h in ((1440, 900), (390, 844)):
        print(f"== {w}px ==")
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        resp = pg.goto(f"{BASE}/index.html", wait_until="load")
        pg.wait_for_timeout(1500)
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        pg.wait_for_timeout(1200)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        print(" index", resp.status, state(pg))
        shoot(pg, f"{w}-표지", ".cover", 12)
        # 표지 사진 서명부
        for i in (1, 2):
            box = pg.evaluate(
                """(i) => {
                    const img = document.querySelectorAll('.cover-shots .shot img')[i-1];
                    const r = img.getBoundingClientRect();
                    return {x: r.right - r.width * 0.55, y: r.top + window.scrollY + r.height * 0.76,
                            width: r.width * 0.55, height: r.height * 0.24};
                }""", i)
            pg.screenshot(path=f"{OUT}/{PREFIX}-{w}-표지서명{i}.png", clip=box, full_page=True)

        resp = pg.goto(f"{BASE}/gallery.html", wait_until="load")
        pg.wait_for_timeout(1200)
        pg.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        pg.wait_for_timeout(1200)
        pg.evaluate("window.scrollTo(0, 0)")
        pg.wait_for_timeout(400)
        print(" gallery", resp.status, state(pg))
        shoot(pg, f"{w}-갤러리사진", ".gallery-pair", 12)
        shoot(pg, f"{w}-한줄생각", ".note-box", 12)
        for i in (1, 2):
            box = pg.evaluate(
                """(i) => {
                    const img = document.querySelectorAll('.gallery-pair .shot img')[i-1];
                    const r = img.getBoundingClientRect();
                    return {x: r.right - r.width * 0.55, y: r.top + window.scrollY + r.height * 0.76,
                            width: r.width * 0.55, height: r.height * 0.24};
                }""", i)
            pg.screenshot(path=f"{OUT}/{PREFIX}-{w}-갤러리서명{i}.png", clip=box, full_page=True)

        pg.close()
    b.close()
print("done")
