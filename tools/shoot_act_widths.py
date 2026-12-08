# -*- coding: utf-8 -*-
"""중간 폭(768·1024)에서 표지 활동 섹션이 깨지지 않는지 확인 캡처."""
from playwright.sync_api import sync_playwright

OUT = "/workspace/attachments/2026-12-08"
URL = "file:///workspace/work/michu-web/index.html"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w in (768, 1024):
        pg = b.new_page(viewport={"width": w, "height": 900}, device_scale_factor=2)
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(600)
        pg.query_selector(".act-sec").screenshot(path=f"{OUT}/v2-{w}-섹션.png")
        m = pg.evaluate("""() => {
          const s=document.querySelector('.act-sec'), g=document.querySelector('.act-mini');
          const cs=getComputedStyle(s);
          return {sec:Math.round(s.getBoundingClientRect().width), cols:cs.gridTemplateColumns,
                  grid:Math.round(g.getBoundingClientRect().width),
                  scrollW:document.documentElement.scrollWidth};
        }""")
        print(w, m)
        pg.close()
    b.close()
