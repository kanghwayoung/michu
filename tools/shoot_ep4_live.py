# -*- coding: utf-8 -*-
"""제4편 라이브 지면 캡처·점검 (1440·390).

    python3 tools/shoot_ep4_live.py

- 회차 탭 4개 전환(제1·2·3·4편) 확인
- 문서 가로 넘침(px), 표가 .tbl-wrap 안에서만 스크롤되는지
- 주의 문구 2곳(읽기 전에 아래·첨부 표 앞)이 링크보다 앞에 보이는지
- 캡처: attachments/2026-12-10/여순4편-{1440|390}-*.png
"""
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "https://magazine.kanghwayoung.com/test1-8F3K2/history.html"
OUT = Path("/workspace/attachments/2026-12-10")
CB = "20261210d"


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


def tab_cycle(page, label):
    """탭을 차례로 눌러 그 편만 보이는지 확인한다."""
    ok = []
    for n in (1, 2, 3, 4, 1):
        page.click(f'[data-ep-tab="{n}"]')
        page.wait_for_timeout(250)
        state = page.evaluate(
            """(n) => {
              const eps = [...document.querySelectorAll('main .episode[id]')];
              const visible = eps.filter(e => e.offsetParent !== null).map(e => e.id);
              const active = [...document.querySelectorAll('[data-ep-tab].is-active')]
                .map(a => a.getAttribute('data-ep-tab'));
              return {visible, active, hash: location.hash};
            }""",
            n,
        )
        ok.append(state["visible"] == [f"ep{n}"] and state["active"] == [str(n)])
    print(f"[{label}] 탭 전환 1→2→3→4→1 정상: {all(ok)}")
    # 제4편으로 돌려 둔다.
    page.click('[data-ep-tab="4"]')
    page.wait_for_timeout(300)


def check(page, label):
    m = page.evaluate(
        """() => {
      const d = document.documentElement;
      const tables = [...document.querySelectorAll('#ep4 table')].map(t => {
        const w = t.closest('.tbl-wrap');
        return {key: t.className.replace('tbl ',''), wrapScroll: w.scrollWidth > w.clientWidth + 1,
                wrapW: w.clientWidth, tblW: Math.round(t.getBoundingClientRect().width)};
      });
      const callouts = [...document.querySelectorAll('#ep4 .callout')];
      const firstTableLink = document.querySelector('#ep4 .tbl--ep4_records a');
      const readCallout = document.querySelector('#ep4 .callout--read');
      const boxLink = document.querySelector('#ep4 .readbox');
      return {docScroll: d.scrollWidth, winW: window.innerWidth, tables,
              callouts: callouts.length,
              warnUnderReadbox: !!readCallout && !!boxLink &&
                !!(boxLink.compareDocumentPosition(readCallout) & Node.DOCUMENT_POSITION_FOLLOWING),
              warnBeforeLinks: callouts.length === 2 &&
                !!(callouts[1].compareDocumentPosition(firstTableLink) & Node.DOCUMENT_POSITION_FOLLOWING),
              bodyOverflow: d.scrollWidth - window.innerWidth};
    }"""
    )
    print(
        f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
        f"{max(0, m['bodyOverflow'])}px · 주의 문구 {m['callouts']}곳 "
        f"· 읽기 전에 아래 {m['warnUnderReadbox']} · 표 링크가 주의 문구 뒤 {m['warnBeforeLinks']}"
    )
    for t in m["tables"]:
        print(
            f"   {t['key']}: 표 {t['tblW']}px, 감싼 상자 {t['wrapW']}px, "
            f"상자 안 스크롤 {'필요' if t['wrapScroll'] else '없음'}"
        )
    return m


with sync_playwright() as p:
    env = {
        "LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
        "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"
    }
    b = p.chromium.launch(env=env)

    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(f"{BASE}?v={CB}#ep4", wait_until="networkidle")
    pc.wait_for_timeout(1200)
    tab_cycle(pc, "1440")
    check(pc, "1440")
    scroll_to(pc, "#ep4", 30)
    pc.screenshot(path=str(OUT / "여순4편-1440-1-머리.png"))
    scroll_to(pc, "#ep4 .callout--read", 150)
    pc.screenshot(path=str(OUT / "여순4편-1440-2-주의문구.png"))
    scroll_to(pc, "#ep4 .tbl--ep4_records", 120)
    pc.screenshot(path=str(OUT / "여순4편-1440-3-첨부표.png"))
    scroll_to(pc, "#ep4 .tbl--ep4_sources", 120)
    pc.screenshot(path=str(OUT / "여순4편-1440-4-출처표.png"))
    scroll_to(pc, "#ep4 .ep-next", 300)
    pc.screenshot(path=str(OUT / "여순4편-1440-5-이전편.png"))

    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mo.goto(f"{BASE}?v={CB}#ep4", wait_until="networkidle")
    mo.wait_for_timeout(1200)
    tab_cycle(mo, "390")
    check(mo, "390")
    scroll_to(mo, "#ep4", 16)
    mo.screenshot(path=str(OUT / "여순4편-390-1-머리.png"))
    scroll_to(mo, "#ep4 .callout--read", 110)
    mo.screenshot(path=str(OUT / "여순4편-390-2-주의문구.png"))
    scroll_to(mo, "#ep4 .tbl--ep4_records", 90)
    mo.screenshot(path=str(OUT / "여순4편-390-3-첨부표.png"))
    scroll_to(mo, "#ep4 .tbl--ep4_sources", 90)
    mo.screenshot(path=str(OUT / "여순4편-390-4-출처표.png"))
    scroll_to(mo, "#ep4 .ep-next", 250)
    mo.screenshot(path=str(OUT / "여순4편-390-5-이전편.png"))

    b.close()
print("캡처 저장:", OUT)
