# -*- coding: utf-8 -*-
"""라이브 이슈&뉴스 ARCHIVE 하단을 실제로 스크롤해 띄운 뒤 캡처한다."""
from playwright.sync_api import sync_playwright

URL = "https://kanghwayoung.github.io/michu/news.html?v=20261208m"
OUT = "/workspace/attachments/2026-12-08"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 950, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(800)
        # 모든 지연 이미지가 로드되도록 끝까지 훑는다
        for y in range(0, 6200, 600):
            pg.evaluate(f"window.scrollTo(0, {y})")
            pg.wait_for_timeout(180)
        pg.evaluate("""() => { const u=document.querySelector('#upcoming');
            window.scrollTo(0, u.getBoundingClientRect().top + window.scrollY - 470); }""")
        pg.wait_for_timeout(700)
        pg.screenshot(path=f"{OUT}/news-archive-live-{tag}-뷰포트.png")
        info = pg.evaluate("""() => {
          const imgs=[...document.querySelectorAll('#archive img')];
          return {imgs:imgs.map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0})),
                  notice:document.querySelectorAll('#archive .notice').length};
        }""")
        print(tag, info)
        pg.close()
    b.close()
print("done")
