# -*- coding: utf-8 -*-
"""표지 미니 캡션과 활동 지면 캡션의 글자 모양을 나란히 비교 캡처."""
from playwright.sync_api import sync_playwright

OUT = "/workspace/attachments/2026-12-08"
base = "file:///workspace/work/michu-web"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    pg = b.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=2)
    pg.goto(f"{base}/index.html", wait_until="load")
    pg.wait_for_timeout(1200)
    info = pg.evaluate("""() => {
      const c=document.querySelector('.act-mini-cap');
      const s=getComputedStyle(c);
      return {font:s.fontFamily, size:s.fontSize, ls:s.letterSpacing, ws:s.wordSpacing,
              align:s.textAlign, variant:s.fontVariantNumeric, text:c.textContent,
              w:Math.round(c.getBoundingClientRect().width)};
    }""")
    print(info)
    # 캡션 하나만 크게
    el = pg.query_selector('.act-mini-cap')
    el.screenshot(path=f"{OUT}/cap-check-mini.png")
    pg.goto(f"{base}/activities.html", wait_until="load")
    pg.wait_for_timeout(1200)
    el2 = pg.query_selector('.act-cap')
    el2.screenshot(path=f"{OUT}/cap-check-act.png")
    b.close()
print("done")
