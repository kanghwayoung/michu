# -*- coding: utf-8 -*-
"""표지 '우리의 활동' 섹션만 확대 캡처한다(머리 잘림 확인용).

사용: python3 tools/shoot_act_section.py <out_prefix>
"""
import sys
from playwright.sync_api import sync_playwright

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "actsec"
OUT = "/workspace/attachments/2026-12-08"
URL = "file:///workspace/work/michu-web/index.html"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1000, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=3)
        pg.goto(URL, wait_until="load")
        pg.wait_for_timeout(700)
        sec = pg.query_selector(".act-sec")
        sec.screenshot(path=f"{OUT}/{PREFIX}-{tag}-섹션.png")
        print("captured", tag)
        pg.close()
    b.close()
