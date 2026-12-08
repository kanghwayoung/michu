# -*- coding: utf-8 -*-
"""표지 하단(목소리·포토갤러리 → 공유 버튼 → 푸터)과 카카오 링크 위치를 확인 캡처한다.

사용: python3 tools/verify_kakao_footer.py [file|live]
"""
import sys
from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "file"
URL = ("https://kanghwayoung.github.io/michu/index.html?v=20261208n"
       if MODE == "live" else "file:///workspace/work/michu-web/index.html")
OUT = "/workspace/attachments/2026-12-08"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 950, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle" if MODE == "live" else "load")
        pg.wait_for_timeout(900)
        info = pg.evaluate("""() => {
          const ka=document.querySelectorAll('.kakao-add').length;
          const foot=[...document.querySelectorAll('footer a')].map(a=>({t:a.textContent.trim(),h:a.getAttribute('href')}));
          const dup=document.querySelector('.duo'); const sh=document.querySelector('.share');
          const gap = (dup&&sh)? Math.round(sh.getBoundingClientRect().top - dup.getBoundingClientRect().bottom) : null;
          return {kakaoAdd:ka, footerLinks:foot, duoToShare:gap};
        }""")
        print(tag, info)
        pg.evaluate("""() => { const d=document.querySelector('.duo');
            window.scrollTo(0, d.getBoundingClientRect().top + window.scrollY - 120); }""")
        pg.wait_for_timeout(500)
        pg.screenshot(path=f"{OUT}/kakao-{MODE}-{tag}-하단.png")
        pg.close()
    b.close()
print("done")
