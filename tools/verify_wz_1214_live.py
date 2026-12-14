# -*- coding: utf-8 -*-
"""라이브 이슈&뉴스 웹자보 5건(12.14 신규 1건) 검증. 사용: python3 tools/verify_wz_1214_live.py"""
from playwright.sync_api import sync_playwright

URL = "https://magazine.kanghwayoung.com/test1-8F3K2/news.html"
OUT = "/workspace/attachments/2026-12-14"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1400, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        resp = pg.goto(URL, wait_until="networkidle")
        pg.wait_for_timeout(1200)
        # lazy 이미지 로드 유도
        pg.eval_on_selector("#archive", "el => el.scrollIntoView()")
        try:
            pg.wait_for_function("() => { const im = document.querySelector('.wz-grid .wz img'); return im && im.complete && im.naturalWidth > 0; }", timeout=15000)
        except Exception as exc:
            print(tag, "이미지 로드 대기 실패:", exc)
        pg.wait_for_timeout(600)
        info = pg.evaluate("""() => {
          const imgs = [...document.querySelectorAll('.wz-grid .wz')];
          const first = imgs[0];
          const im = first ? first.querySelector('img') : null;
          const r = im ? im.getBoundingClientRect() : null;
          return {
            status: document.readyState,
            figureCount: imgs.length,
            lead: document.querySelector('#archive .sec-lead')?.innerText.trim(),
            caption: first ? first.querySelector('figcaption').innerText.trim() : null,
            captionIsLink: first ? !!first.querySelector('figcaption a') : null,
            imgSrc: im ? im.getAttribute('src') : null,
            natural: im ? [im.naturalWidth, im.naturalHeight] : null,
            complete: im ? im.complete : null,
            box: r ? [Math.round(r.width), Math.round(r.height)] : null,
            overflowX: document.documentElement.scrollWidth - window.innerWidth,
            bodyOverflow: document.body.scrollWidth - window.innerWidth,
          };
        }""")
        print(tag, resp.status, info)
        # 웹자보 그리드 전체
        pg.query_selector("#archive").screenshot(path=f"{OUT}/웹자보-1214-{tag}-archive.png")
        # 새 웹자보 한 장
        first = pg.query_selector(".wz-grid .wz")
        if first:
            first.screenshot(path=f"{OUT}/웹자보-1214-{tag}-wz6.png")
        pg.close()
    b.close()
