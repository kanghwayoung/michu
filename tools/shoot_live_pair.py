# -*- coding: utf-8 -*-
"""라이브 표지의 '이달의 사진'과 '우리의 활동' 2×2를 한 장에 담아 캡처한다."""
from playwright.sync_api import sync_playwright

URL = "https://kanghwayoung.github.io/michu/index.html?v=20261208n"
OUT = "/workspace/attachments/2026-12-08"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, vh, tag in [(1440, 1700, "1440"), (430, 1700, "430")]:
        pg = b.new_page(viewport={"width": w, "height": vh}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        y = pg.evaluate("""() => {
          const c=document.querySelector('.cover').getBoundingClientRect();
          const s=document.querySelector('#activities-title').closest('section').getBoundingClientRect();
          return {top: c.top + window.scrollY - 12, bottom: s.bottom + window.scrollY + 12,
                  left: Math.max(c.left - 12, 0), width: Math.min(c.width + 24, document.documentElement.clientWidth)};
        }""")
        print(tag, y)
        pg.screenshot(path=f"{OUT}/final-pair-{tag}.png",
                      clip={"x": y["left"], "y": y["top"], "width": y["width"],
                            "height": y["bottom"] - y["top"]})
        pg.close()
    b.close()
print("done")
