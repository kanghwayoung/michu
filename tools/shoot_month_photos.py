# -*- coding: utf-8 -*-
"""표지·포토 갤러리 '이달의 사진' 로컬 캡처.

사용: python3 tools/shoot_month_photos.py <prefix> <outdir>
"""
import sys
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "month"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/workspace/work/michu-web/.verify"
ROOT = "/workspace/work/michu-web/test1-8F3K2"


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
        print("MISSING", sel)
        return
    pg.screenshot(path=f"{OUT}/{PREFIX}-{name}.png", clip=c, full_page=True)
    print(name, c)


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)

    for w, tag in ((1440, "1440"), (390, "390")):
        h = 900 if w == 1440 else 844
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(f"file://{ROOT}/index.html", wait_until="load")
        pg.wait_for_timeout(1200)
        print(tag, "overflow", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        shoot(pg, f"{tag}-표지", ".cover", 12)
        pg.goto(f"file://{ROOT}/gallery.html", wait_until="load")
        pg.wait_for_timeout(1200)
        print(tag, "overflow", pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth"))
        shoot(pg, f"{tag}-갤러리사진", ".gallery-pair", 12)
        shoot(pg, f"{tag}-한줄생각", ".note-box", 12)
        # 서명부 확인용: 각 사진 오른쪽 아래 모서리 확대
        for i in (1, 2):
            box = pg.evaluate(
                """(i) => {
                    const img = document.querySelectorAll('.gallery-pair .shot img')[i-1];
                    const r = img.getBoundingClientRect();
                    return {x: r.right - r.width * 0.55, y: r.top + window.scrollY + r.height * 0.78,
                            width: r.width * 0.55, height: r.height * 0.22};
                }""", i)
            pg.screenshot(path=f"{OUT}/{PREFIX}-{tag}-서명{i}.png", clip=box, full_page=True)
        pg.close()

    # 라이트박스 동작 확인(1440)
    pg = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    pg.goto(f"file://{ROOT}/index.html", wait_until="load")
    pg.wait_for_timeout(900)
    pg.click(".cover-shots .shot button")
    pg.wait_for_timeout(700)
    print("lightbox on:", pg.evaluate("document.getElementById('lightbox').classList.contains('on')"),
          "src:", pg.evaluate("document.querySelector('#lightbox img').getAttribute('src')"),
          "count:", pg.evaluate("document.querySelector('.lb-count').textContent"))
    pg.screenshot(path=f"{OUT}/{PREFIX}-1440-라이트박스1.png")
    pg.click(".lb-next")
    pg.wait_for_timeout(600)
    print("after next:", pg.evaluate("document.querySelector('#lightbox img').getAttribute('src')"),
          "count:", pg.evaluate("document.querySelector('.lb-count').textContent"))
    pg.screenshot(path=f"{OUT}/{PREFIX}-1440-라이트박스2.png")
    pg.close()
    b.close()
print("done")
