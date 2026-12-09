# -*- coding: utf-8 -*-
"""창간 예고(루트) 1440·390 캡처 + 가로 넘침 측정, 작업 중인 1호 표지 1440 캡처.
사용: python3 tools/shoot_teaser_2026-12-09.py [base_url]
"""
import sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8899"
OUT = "/workspace/attachments/2026-12-09"
ENV = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                          "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}

with sync_playwright() as p:
    b = p.chromium.launch(env=ENV)
    for w, name in ((1440, "1440"), (390, "390")):
        pg = b.new_page(viewport={"width": w, "height": 900 if w > 500 else 844},
                        device_scale_factor=2 if w > 500 else 3)
        pg.goto(BASE + "/", wait_until="load")
        pg.wait_for_timeout(1200)
        m = pg.evaluate("""() => ({
          sw: document.documentElement.scrollWidth,
          cw: document.documentElement.clientWidth,
          overflow: [...document.querySelectorAll('body *')]
            .filter(e => e.getBoundingClientRect().right > document.documentElement.clientWidth + 0.5)
            .map(e => e.tagName + '.' + e.className + ' ' + Math.round(e.getBoundingClientRect().right))
        })""")
        print(f"[{name}] scrollWidth={m['sw']} clientWidth={m['cw']} 넘침요소={m['overflow']}")
        pg.screenshot(path=f"{OUT}/미추-창간예고-{name}.png", full_page=True)
        pg.close()

    pg = b.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
    pg.goto(BASE + "/test1-8F3K2/", wait_until="load")
    pg.wait_for_timeout(1200)
    m = pg.evaluate("""() => ({sw: document.documentElement.scrollWidth,
                              cw: document.documentElement.clientWidth})""")
    print(f"[test1 1440] scrollWidth={m['sw']} clientWidth={m['cw']}")
    pg.screenshot(path=f"{OUT}/미추-test1-표지-1440.png", full_page=True)
    b.close()
print("done")
