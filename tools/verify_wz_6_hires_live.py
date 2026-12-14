# -*- coding: utf-8 -*-
"""라이브 이슈&뉴스 첫 웹자보(사법개혁) 고화질 교체 검증. 사용: python3 tools/verify_wz_6_hires_live.py"""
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
        pg.eval_on_selector("#archive", "el => el.scrollIntoView()")
        try:
            pg.wait_for_function(
                "() => { const im = document.querySelector('.wz-grid .wz img'); return im && im.complete && im.naturalWidth > 0; }",
                timeout=15000,
            )
        except Exception as exc:
            print(tag, "이미지 로드 대기 실패:", exc)
        pg.wait_for_timeout(600)
        info = pg.evaluate("""() => {
          const figs = [...document.querySelectorAll('.wz-grid .wz')];
          const first = figs[0];
          const im = first ? first.querySelector('img') : null;
          const r = im ? im.getBoundingClientRect() : null;
          return {
            status: document.readyState,
            figureCount: figs.length,
            caption: first ? first.querySelector('figcaption').innerText.trim() : null,
            imgSrc: im ? im.getAttribute('src') : null,
            natural: im ? [im.naturalWidth, im.naturalHeight] : null,
            complete: im ? im.complete : null,
            box: r ? [Math.round(r.width), Math.round(r.height)] : null,
            overflowX: document.documentElement.scrollWidth - window.innerWidth,
          };
        }""")
        print(tag, resp.status, info)
        # 고화질 파일 자체 응답 확인
        asset = pg.evaluate("""async () => {
          const r = await fetch('/assets/img/wz-6.jpg?v=20261214d', {cache: 'no-store'});
          const b = await r.blob();
          return {status: r.status, type: r.headers.get('content-type'), bytes: b.size};
        }""")
        print(tag, "asset", asset)
        pg.query_selector("#archive").screenshot(path=f"{OUT}/웹자보-1214b-{tag}-archive.png")
        first = pg.query_selector(".wz-grid .wz")
        if first:
            first.screenshot(path=f"{OUT}/웹자보-1214b-{tag}-wz6.png")
            first.query_selector("button").click()
            pg.wait_for_timeout(900)
            print(tag, "lightbox", pg.evaluate("""() => {
              const lb = document.querySelector('.lightbox, #lightbox, [data-lightbox-view]');
              const im = document.querySelector('.lightbox img, #lightbox img, [data-lightbox-view] img');
              return {open: !!lb, src: im ? im.getAttribute('src') : null,
                      natural: im ? [im.naturalWidth, im.naturalHeight] : null};
            }"""))
            pg.screenshot(path=f"{OUT}/웹자보-1214b-{tag}-lightbox.png")
        pg.close()
    b.close()
