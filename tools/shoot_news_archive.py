# -*- coding: utf-8 -*-
"""이슈&뉴스 ARCHIVE 하단(안내문 삭제 지점)을 캡처한다. 사용: python3 tools/shoot_news_archive.py [file|live]"""
import sys
from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "file"
URL = ("https://kanghwayoung.github.io/michu/news.html?v=20261208m"
       if MODE == "live" else "file:///workspace/work/michu-web/news.html")
OUT = "/workspace/attachments/2026-12-08"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1400, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle" if MODE == "live" else "load")
        pg.wait_for_timeout(900)
        has = pg.evaluate("() => document.body.innerText.includes('이전 9개 카드')")
        box = pg.evaluate("""() => {
          const a=document.querySelector('#archive'), u=document.querySelector('#upcoming');
          return {archiveBottom: a?Math.round(a.getBoundingClientRect().bottom + window.scrollY):null,
                  upcomingTop: u?Math.round(u.getBoundingClientRect().top + window.scrollY):null,
                  noticeCount: document.querySelectorAll('#archive .notice').length};
        }""")
        print(tag, "문구남음:", has, box)
        el = pg.query_selector("#archive")
        el.screenshot(path=f"{OUT}/news-archive-{MODE}-{tag}.png")
        pg.close()
    b.close()
