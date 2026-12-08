# -*- coding: utf-8 -*-
"""표지 '우리의 활동' 2×2 썸네일을 PC 1440·모바일 390 폭에서 캡처한다.

사용: python3 tools/shoot_act_mini.py <out_prefix> [file|live] [cache_buster]
"""
import sys
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "actmini"
MODE = sys.argv[2] if len(sys.argv) > 2 else "file"
CB = sys.argv[3] if len(sys.argv) > 3 else "20261208m"
OUT = "/workspace/attachments/2026-12-08"

if MODE == "live":
    URL = f"https://kanghwayoung.github.io/michu/index.html?v={CB}"
else:
    URL = "file:///workspace/work/michu-web/index.html"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1200, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle" if MODE == "live" else "load")
        pg.wait_for_timeout(900)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(200)
        pg.screenshot(path=f"{OUT}/{PREFIX}-{tag}-표지.png", full_page=True)
        m = pg.evaluate("""() => {
          const q=s=>document.querySelector(s); const r=e=>e?e.getBoundingClientRect():null;
          const box=e=>e?[Math.round(e.width),Math.round(e.height)]:null;
          const cov=r(q('.cover .ph')), mini=r(q('.act-mini')), th=r(q('.act-mini-thumb'));
          const sec=q('.act-sec');
          return {coverPhoto:box(cov), miniGrid:box(mini), thumb:box(th),
                  sectionHeight:sec&&Math.round(sec.getBoundingClientRect().height),
                  caps:[...document.querySelectorAll('.act-mini-cap')].map(e=>Math.round(e.getBoundingClientRect().height)),
                  thumbs:document.querySelectorAll('.act-mini-thumb').length};
        }""")
        print(tag, m)
        pg.close()
    b.close()
print("done")
