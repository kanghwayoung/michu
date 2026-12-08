# -*- coding: utf-8 -*-
"""라이브 지면을 PC(1440)·모바일(390) 폭으로 캡처하고 레이아웃을 점검한다.

점검 항목
  - 가로 스크롤(문서 폭이 화면 폭을 넘는지)
  - 표가 .tbl-wrap 안에서만 스크롤되는지
  - 회차 목록의 제2편 링크가 #ep2로 이동하는지
  - 접이식 자료 블록(details)이 열리는지
"""
import sys
from playwright.sync_api import sync_playwright

BASE = "https://kanghwayoung.github.io/michu"
OUT = "/workspace/attachments/2026-12-08"


def check(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const tables = [...document.querySelectorAll('#ep2 table')].map(t => {
        const w = t.closest('.tbl-wrap');
        return {key: t.className, wrapScroll: w.scrollWidth > w.clientWidth + 1,
                wrapW: w.clientWidth, tblW: Math.round(t.getBoundingClientRect().width)};
      });
      return {docScroll: d.scrollWidth, winW: window.innerWidth, tables};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{'있음' if m['docScroll'] > m['winW'] + 1 else '없음'}")
    for t in m['tables']:
        print(f"   표 {t['key']}: 표 폭 {t['tblW']}px, 감싼 상자 {t['wrapW']}px, "
              f"상자 안 스크롤 {'필요' if t['wrapScroll'] else '없음'}")
    return m


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)

    # ---------- PC 1440 ----------
    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(f"{BASE}/history.html?cb=20261208b", wait_until="networkidle")
    pc.wait_for_timeout(1200)
    check(pc, "1440")
    pc.screenshot(path=f"{OUT}/yeosu2-1440-1-머리와-회차목록.png")

    pc.locator("#ep2").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -60)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/yeosu2-1440-2-제2편-머리.png")

    pc.locator("#ep2 .tbl--names13").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -120)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/yeosu2-1440-3-이름-표.png")

    pc.locator("#ep2 .tbl--grades").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -120)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/yeosu2-1440-4-기록-등급-표.png")

    # 접이식 자료 블록 두 개를 열고 캡처
    for i, name in enumerate(["yeosu2-1440-5-첨부1-연표.png", "yeosu2-1440-6-첨부2-호칭.png",
                              "yeosu2-1440-7-출처표.png"]):
        det = pc.locator("#ep2 details.data-block").nth([0, 1, 3][i])
        if not det.get_attribute("open") is not None:
            det.locator("summary").click()
        pc.wait_for_timeout(400)
        det.scroll_into_view_if_needed()
        pc.evaluate("window.scrollBy(0, -80)")
        pc.wait_for_timeout(300)
        pc.screenshot(path=f"{OUT}/{name}")

    opened = pc.evaluate("() => [...document.querySelectorAll('#ep2 details.data-block')].map(d => d.open)")
    print("1440 details 열림 상태", opened)
    rows = pc.evaluate("() => [...document.querySelectorAll('#ep2 tbody tr')].length")
    print("1440 제2편 표 본문 행 합계", rows)

    # 회차 목록 링크 동작
    pc.locator(".ep-toc a.ep-name").nth(1).click()
    pc.wait_for_timeout(600)
    print("1440 회차 목록 클릭 후 주소", pc.url, "· #ep2 위치",
          pc.evaluate("() => Math.round(document.getElementById('ep2').getBoundingClientRect().top)"))

    # 표지
    pc.goto(f"{BASE}/index.html?cb=20261208b", wait_until="networkidle")
    pc.wait_for_timeout(800)
    pc.locator("a.row[href='history.html']").scroll_into_view_if_needed()
    pc.evaluate("window.scrollBy(0, -120)")
    pc.wait_for_timeout(300)
    pc.screenshot(path=f"{OUT}/yeosu2-1440-8-표지-이달의-지면.png")
    print("표지 역사 연재 줄:", pc.locator("a.row[href='history.html'] .row-body").inner_text().replace("\n", " | "))

    # ---------- 모바일 390 ----------
    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    mo.goto(f"{BASE}/history.html?cb=20261208b", wait_until="networkidle")
    mo.wait_for_timeout(1200)
    check(mo, "390")
    mo.screenshot(path=f"{OUT}/yeosu2-390-1-머리와-회차목록.png")

    mo.locator("#ep2").scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -40)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/yeosu2-390-2-제2편-머리.png")

    mo.locator("#ep2 .tbl--names13").scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -100)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/yeosu2-390-3-이름-표.png")

    # 표를 옆으로 밀어 끝까지 볼 수 있는지
    mo.evaluate("() => {const w=document.querySelector('#ep2 .tbl--names13').closest('.tbl-wrap'); w.scrollLeft=w.scrollWidth;}")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/yeosu2-390-4-이름-표-오른쪽.png")

    det = mo.locator("#ep2 details.data-block").nth(3)
    if det.get_attribute("open") is None:
        det.locator("summary").click()
    mo.wait_for_timeout(400)
    det.scroll_into_view_if_needed()
    mo.evaluate("window.scrollBy(0, -60)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=f"{OUT}/yeosu2-390-5-출처표.png")
    check(mo, "390(출처표 펼친 뒤)")

    b.close()
print("done")
