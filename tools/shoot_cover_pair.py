# -*- coding: utf-8 -*-
"""표지(이달의 사진) + 우리의 활동 구간만 잘라 비교 캡처. 사용: python3 tools/shoot_cover_pair.py <prefix>"""
import sys
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "pair"
OUT = "/workspace/attachments/2026-12-08"
URL = "file:///workspace/work/michu-web/index.html"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    pg = b.new_page(viewport={"width": 1440, "height": 1600}, device_scale_factor=2)
    pg.goto(URL, wait_until="load")
    pg.wait_for_timeout(800)
    y = pg.evaluate("""() => {
      const c=document.querySelector('.cover').getBoundingClientRect();
      const s=document.querySelector('#activities-title').closest('section').getBoundingClientRect();
      return {top: c.top + window.scrollY - 10, bottom: s.bottom + window.scrollY + 10,
              left: c.left - 10, width: c.width + 20};
    }""")
    print(y)
    pg.screenshot(path=f"{OUT}/{PREFIX}-표지와활동.png",
                  clip={"x": y["left"], "y": y["top"],
                        "width": y["width"], "height": y["bottom"] - y["top"]})
    b.close()
print("done")
