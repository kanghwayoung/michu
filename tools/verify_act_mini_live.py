# -*- coding: utf-8 -*-
"""배포된 표지의 '우리의 활동' 2×2와 활동 지면 원형을 검증하고 캡처한다."""
from playwright.sync_api import sync_playwright

OUT = "/workspace/attachments/2026-12-08"
BASE = "https://kanghwayoung.github.io/michu"
CB = "20261208m"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    for w, h, tag in [(1440, 1200, "1440"), (390, 844, "390")]:
        pg = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=2)
        pg.goto(f"{BASE}/index.html?v={CB}", wait_until="networkidle")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => window.scrollTo(0, 0)")
        pg.wait_for_timeout(300)
        pg.screenshot(path=f"{OUT}/live-{tag}-표지.png", full_page=True)
        m = pg.evaluate("""() => {
          const q=s=>document.querySelector(s); const box=e=>e?[Math.round(e.width),Math.round(e.height)]:null;
          const cov=q('.cover .ph'), mini=q('.act-mini'), th=q('.act-mini-thumb');
          const links=[...document.querySelectorAll('.act-mini a')].map(a=>a.getAttribute('href'));
          const caps=[...document.querySelectorAll('.act-mini-cap')].map(c=>c.textContent.trim());
          const imgs=[...document.querySelectorAll('.act-mini img')].map(i=>({src:i.getAttribute('src'),ok:i.complete&&i.naturalWidth>0}));
          const css=getComputedStyle(q('.act-sec')).gridTemplateColumns;
          return {coverPhoto:box(cov), miniGrid:box(mini), thumb:box(th), cols:css,
                  links, caps, imgs, sectionH:Math.round(q('.act-sec').getBoundingClientRect().height)};
        }""")
        print(tag, m)
        # 활동 지면: 사진 5장 그대로인지
        pg.goto(f"{BASE}/activities.html?v={CB}", wait_until="networkidle")
        pg.wait_for_timeout(900)
        a = pg.evaluate("""() => {
          const cards=[...document.querySelectorAll('.act-grid .act-card')];
          return {count:cards.length,
                  caps:[...document.querySelectorAll('.act-grid .act-cap')].map(c=>c.textContent.trim()),
                  imgs:[...document.querySelectorAll('.act-grid img')].map(i=>i.getAttribute('src'))};
        }""")
        print(tag, "activities:", a)
        pg.close()
    b.close()
print("done")
