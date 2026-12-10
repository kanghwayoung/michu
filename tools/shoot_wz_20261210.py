# -*- coding: utf-8 -*-
"""이슈&뉴스 ARCHIVE 대표 웹자보 2×2 배치를 캡처·검증한다.

사용: python3 tools/shoot_wz_20261210.py [file|live]
  file — 작업 폴더의 빌드 결과(test1-8F3K2/news.html)
  live — 배포된 라이브 지면(?v=20261210a)
"""
import sys
from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "file"
URL = ("https://magazine.kanghwayoung.com/test1-8F3K2/news.html?v=20261210a"
       if MODE == "live" else "file:///workspace/work/michu-web/test1-8F3K2/news.html")
OUT = "/workspace/attachments/2026-12-10"

CHECK = """() => {
  const grid = document.querySelector('#archive .wz-grid');
  const imgs = Array.from(document.querySelectorAll('#archive .wz img'));
  const figs = Array.from(document.querySelectorAll('#archive .wz'));
  return {
    count: imgs.length,
    broken: imgs.filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src')),
    notLoaded: imgs.filter(i => !i.complete).map(i => i.getAttribute('src')),
    sizes: imgs.map(i => [i.getAttribute('src'), i.naturalWidth, i.naturalHeight]),
    cols: grid ? getComputedStyle(grid).gridTemplateColumns : null,
    tops: figs.map(f => Math.round(f.getBoundingClientRect().top)),
    overflowPx: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
    wide: Array.from(document.querySelectorAll('#archive *'))
      .filter(e => e.getBoundingClientRect().right > window.innerWidth + 1)
      .slice(0, 5).map(e => e.tagName + '.' + e.className),
  };
}"""

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1200, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(URL, wait_until="networkidle" if MODE == "live" else "load")
        pg.wait_for_timeout(1200)
        el = pg.query_selector("#archive .wz-grid")
        el.scroll_into_view_if_needed()
        pg.wait_for_timeout(900)
        info = pg.evaluate(CHECK)
        print(tag, info)
        el.screenshot(path=f"{OUT}/wz-grid-{MODE}-{tag}.png")
        pg.close()
    b.close()
