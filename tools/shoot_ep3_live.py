# -*- coding: utf-8 -*-
"""제3편 라이브 지면 캡처·점검 (1440·390).

    python3 tools/shoot_ep3_live.py

- 문서 가로 넘침(px), 표가 .tbl-wrap 안에서만 스크롤되는지
- 주의 문구 2곳이 링크보다 앞에 보이는지
- 캡처: attachments/2026-12-09/여순3편-{1440|390}-*.png
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "https://magazine.kanghwayoung.com/test1-8F3K2/history.html"
OUT = Path("/workspace/attachments/2026-12-09")


def scroll_to(page, selector, offset=90):
    page.evaluate(
        """([sel, off]) => {
          const el = document.querySelector(sel);
          if (!el) return;
          window.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + window.scrollY - off));
        }""",
        [selector, offset],
    )
    page.wait_for_timeout(400)


def check(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const tables = [...document.querySelectorAll('#ep3 table')].map(t => {
        const w = t.closest('.tbl-wrap');
        return {key: t.className.replace('tbl ',''), wrapScroll: w.scrollWidth > w.clientWidth + 1,
                wrapW: w.clientWidth, tblW: Math.round(t.getBoundingClientRect().width)};
      });
      const callouts = [...document.querySelectorAll('#ep3 .callout')];
      const firstLink = document.querySelector('#ep3 .tbl--ep3_records a');
      return {docScroll: d.scrollWidth, winW: window.innerWidth, tables,
              callouts: callouts.length,
              warnBeforeLinks: callouts.length === 2 &&
                !!(callouts[1].compareDocumentPosition(firstLink) & Node.DOCUMENT_POSITION_FOLLOWING)};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{max(0, m['docScroll'] - m['winW'])}px · 주의 문구 {m['callouts']}곳 "
          f"· 표 링크가 주의 문구 뒤에 있음 {m['warnBeforeLinks']}")
    for t in m["tables"]:
        print(f"   {t['key']}: 표 {t['tblW']}px, 감싼 상자 {t['wrapW']}px, "
              f"상자 안 스크롤 {'필요' if t['wrapScroll'] else '없음'}")
    return m


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)

    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(f"{BASE}?cb=20261209d", wait_until="networkidle")
    pc.wait_for_timeout(1200)
    check(pc, "1440")
    scroll_to(pc, "#ep3", 30)
    pc.screenshot(path=str(OUT / "여순3편-1440-1-머리.png"))
    scroll_to(pc, "#ep3 .callout--read", 150)
    pc.screenshot(path=str(OUT / "여순3편-1440-2-주의문구.png"))
    scroll_to(pc, "#ep3 .tbl--ep3_1948", 120)
    pc.screenshot(path=str(OUT / "여순3편-1440-3-연표.png"))
    scroll_to(pc, "#ep3 .callout:not(.callout--read)", 150)
    pc.screenshot(path=str(OUT / "여순3편-1440-4-첨부-링크.png"))

    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mo.goto(f"{BASE}?cb=20261209d", wait_until="networkidle")
    mo.wait_for_timeout(1200)
    check(mo, "390")
    scroll_to(mo, "#ep3", 16)
    mo.screenshot(path=str(OUT / "여순3편-390-1-머리.png"))
    scroll_to(mo, "#ep3 .callout--read", 110)
    mo.screenshot(path=str(OUT / "여순3편-390-2-주의문구.png"))
    scroll_to(mo, "#ep3 .tbl--ep3_1948", 90)
    mo.screenshot(path=str(OUT / "여순3편-390-3-연표.png"))
    scroll_to(mo, "#ep3 .callout:not(.callout--read)", 110)
    mo.screenshot(path=str(OUT / "여순3편-390-4-첨부-링크.png"))

    b.close()
print("캡처 저장:", OUT)
