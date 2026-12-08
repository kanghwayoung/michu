# -*- coding: utf-8 -*-
"""이슈&뉴스 지면(라이브)을 PC 1440·모바일 390 폭으로 캡처하고 레이아웃을 점검한다.

점검 항목
  - 문서 폭이 창 폭을 넘지 않는지(가로 스크롤)
  - 섹션 머리(#ongoing-title, #archive-title)가 정상 크기로 그려지는지
  - 후속 약속 문구를 뺀 자리에 빈 칸·깨진 상자가 남지 않았는지(요소 존재 확인)
"""
import sys
from playwright.sync_api import sync_playwright

BASE = "https://kanghwayoung.github.io/michu"
CB = sys.argv[1] if len(sys.argv) > 1 else "20261208f"
OUT = "/workspace/attachments/2026-12-08"


def check(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const t = (sel) => {
        const el = document.querySelector(sel);
        if (!el) return null;
        const r = el.getBoundingClientRect();
        const cs = getComputedStyle(el);
        return {text: el.textContent.trim(), w: Math.round(r.width), h: Math.round(r.height),
                ff: cs.fontFamily.split(',')[0], fs: cs.fontSize};
      };
      const emptyLines = [...document.querySelectorAll('.sec-note, .brief-check, .checks')]
        .map(e => e.className);
      return {winW: window.innerWidth, docScroll: d.scrollWidth,
              ongoing: t('#ongoing-title'), archive: t('#archive-title'),
              firstFollow: t('#ongoing .follow'), cols: t('#ongoing .follow-cols'),
              colsChildren: document.querySelector('#ongoing .follow-cols') ?
                document.querySelector('#ongoing .follow-cols').children.length : 0,
              removedLeft: emptyLines};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{'있음' if m['docScroll'] > m['winW'] + 1 else '없음'}")
    for k in ("ongoing", "archive"):
        v = m[k]
        print(f"   {k}: '{v['text']}' {v['w']}x{v['h']}px · {v['fs']} · {v['ff']}")
    print(f"   follow-cols 자식 {m['colsChildren']}개 · 남은 빈 요소 {m['removedLeft']}")
    return m


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    url = f"{BASE}/news.html?cb={CB}"

    # ---------- PC 1440 ----------
    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(url, wait_until="networkidle")
    pc.wait_for_timeout(1000)
    check(pc, "1440")
    pc.screenshot(path=f"{OUT}/newsfix-1440-1-머리와-갈래.png")

    pc.locator("#ongoing-title").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -90)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/newsfix-1440-2-FOLLOW-UP-머리와-첫꼭지.png")

    pc.locator("#ongoing .follow-cols").first.scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -160)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/newsfix-1440-3-경과와-예정.png")

    pc.locator("#archive-title").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -90)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/newsfix-1440-4-ARCHIVE-머리.png")

    # ---------- 모바일 390 ----------
    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    mo.goto(url, wait_until="networkidle")
    mo.wait_for_timeout(1000)
    check(mo, "390")
    mo.screenshot(path=f"{OUT}/newsfix-390-1-머리와-갈래.png")

    mo.locator("#ongoing-title").scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -70)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/newsfix-390-2-FOLLOW-UP-머리.png")

    mo.locator("#ongoing .follow-cols").first.scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -100)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/newsfix-390-3-경과와-예정.png")

    mo.locator("#archive-title").scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -70)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/newsfix-390-4-ARCHIVE-머리.png")

    b.close()
print("done")
