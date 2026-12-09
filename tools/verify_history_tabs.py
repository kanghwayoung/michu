# -*- coding: utf-8 -*-
"""역사 연재 회차 탭 지면 점검·캡처 (1440·390).

    python3 tools/verify_history_tabs.py [기준 주소]

기본 주소는 라이브 지면이다. 로컬에서 볼 때는 http://127.0.0.1:8000/test1-8F3K2/history.html 처럼 넘긴다.

확인하는 것
  1) 처음 열면 제1편만 보이고 2·3편은 감춰지는가
  2) 제2편·제3편 탭을 누르면 그 편만 보이고 주소가 #ep2/#ep3 로 바뀌는가
  3) #ep3 로 바로 들어오면 제3편이 열려 있는가
  4) 편 끝의 다음 편·이전 편 버튼이 그 편으로 넘기는가
  5) 문서 가로 넘침(scrollWidth > clientWidth)이 없는가, 탭 바가 한 줄로 서는가
  6) 캡처: attachments/2026-12-09/여순-탭-{1440|390}.png, 여순-탭-3편전환-1440.png
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else (
    "https://magazine.kanghwayoung.com/test1-8F3K2/history.html"
)
OUT = Path("/workspace/attachments/2026-12-09")
OUT.mkdir(parents=True, exist_ok=True)

STATE_JS = """() => {
  const panels = [...document.querySelectorAll('main .episode[id]')].map(p => ({
    id: p.id,
    active: p.classList.contains('is-active'),
    display: getComputedStyle(p).display,
    top: Math.round(p.getBoundingClientRect().top),
    h: Math.round(p.getBoundingClientRect().height)
  }));
  const tabs = [...document.querySelectorAll('[data-ep-tab]')].map(t => ({
    ep: t.getAttribute('data-ep-tab'),
    current: t.getAttribute('aria-current'),
    cls: t.classList.contains('is-active'),
    w: Math.round(t.getBoundingClientRect().width),
    h: Math.round(t.getBoundingClientRect().height)
  }));
  const bar = document.querySelector('.ep-tab-row');
  const d = document.documentElement;
  return {
    hash: location.hash,
    panels,
    tabs,
    bar: bar ? {w: Math.round(bar.getBoundingClientRect().width),
                h: Math.round(bar.getBoundingClientRect().height),
                rows: new Set(tabs.map(t => Math.round(t.h))).size} : null,
    docW: d.scrollWidth, winW: window.innerWidth,
    scrollY: Math.round(window.scrollY)
  };
}"""


def brief(s):
    shown = [p["id"] for p in s["panels"] if p["display"] != "none"]
    cur = [t["ep"] for t in s["tabs"] if t["current"] == "true"]
    over = max(0, s["docW"] - s["winW"])
    return (f"보이는 편 {shown} · aria-current {cur} · 해시 {s['hash'] or '(없음)'} · "
            f"문서 폭 {s['docW']}/{s['winW']} (넘침 {over}px) · "
            f"탭 바 {s['bar']['w']}×{s['bar']['h']}px")


ok = True


def expect(cond, label):
    global ok
    print(("  OK   " if cond else "  FAIL ") + label)
    ok &= bool(cond)


def shots_for(page, tag, offset=110):
    """탭 바가 화면 위쪽에 오도록 맞춘 뒤 그 아래 첫 편까지 함께 담는다."""
    page.evaluate(
        """(off) => {
          const el = document.querySelector('.ep-tabs');
          if (el) window.scrollTo(0, Math.max(0, el.getBoundingClientRect().top + window.scrollY - off));
        }""",
        offset,
    )
    page.wait_for_timeout(400)
    page.screenshot(path=str(OUT / f"여순-탭-{tag}.png"))


with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)

    url = f"{BASE}?cb=20261209e"

    # ---------- PC 1440 ----------
    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(url, wait_until="networkidle")
    pc.wait_for_timeout(900)
    s = pc.evaluate(STATE_JS)
    print("[1440] 첫 화면:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep1"], "처음에는 제1편만 보인다")
    expect(s["tabs"][0]["current"] == "true", "제1편 탭이 선택 상태")
    expect(s["docW"] <= s["winW"], "1440 문서 가로 넘침 없음")
    shots_for(pc, "1440")

    # 제2편 탭
    pc.locator('[data-ep-tab="2"]').click()
    pc.wait_for_timeout(700)
    s = pc.evaluate(STATE_JS)
    print("[1440] 제2편 탭 클릭:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep2"], "제2편만 보인다")
    expect(s["hash"] == "#ep2", "주소가 #ep2")
    expect(s["tabs"][1]["current"] == "true", "제2편 탭이 선택 상태")
    expect(0 <= s["panels"][1]["top"] <= 400, "제2편 시작이 화면 위쪽에 맞춰짐")

    # 제3편 탭
    pc.locator('[data-ep-tab="3"]').click()
    pc.wait_for_timeout(700)
    s = pc.evaluate(STATE_JS)
    print("[1440] 제3편 탭 클릭:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep3"], "제3편만 보인다")
    expect(s["hash"] == "#ep3", "주소가 #ep3")
    expect(s["docW"] <= s["winW"], "1440 제3편 문서 가로 넘침 없음")
    shots_for(pc, "3편전환-1440")

    # 제1편 끝 '다음 편' 버튼 (아래에서 위로 훑지 않고 한 번에)
    pc.locator('[data-ep-tab="1"]').click()
    pc.wait_for_timeout(800)
    pc.locator('#ep1 .ep-next').scroll_into_view_if_needed()
    pc.wait_for_timeout(300)
    pc.locator('#ep1 .ep-step--next').click()
    pc.wait_for_timeout(600)
    s = pc.evaluate(STATE_JS)
    print("[1440] 제1편 끝 '다음 편' 클릭:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep2"], "다음 편 버튼으로 제2편이 열린다")
    expect(0 <= s["panels"][0]["top"] <= 400, "다음 편 버튼 뒤 제2편이 화면 위쪽에 온다")
    print("      초점:", pc.evaluate("() => document.activeElement && document.activeElement.textContent"))

    # 제3편 끝 '이전 편' 버튼
    pc.locator('[data-ep-tab="3"]').click()
    pc.wait_for_timeout(800)
    pc.evaluate("() => window.scrollTo(0, document.body.scrollHeight - 1200)")
    pc.wait_for_timeout(300)
    pc.locator('#ep3 .ep-step--prev').click()
    pc.wait_for_timeout(700)
    s = pc.evaluate(STATE_JS)
    print("[1440] 제3편 끝 '이전 편' 클릭:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep2"], "이전 편 버튼으로 제2편이 열린다")

    # ---------- #ep3 해시로 바로 들어오기 ----------
    pc2 = b.new_page(viewport={"width": 1440, "height": 900})
    pc2.goto(url + "#ep3", wait_until="networkidle")
    pc2.wait_for_timeout(900)
    s = pc2.evaluate(STATE_JS)
    print("[1440] #ep3 주소로 진입:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep3"], "#ep3 진입 시 제3편이 열린다")
    expect(s["tabs"][2]["current"] == "true", "제3편 탭이 선택 상태")
    expect(0 <= s["panels"][2]["top"] <= 500, "#ep3 진입 시 제3편 위치로 이동")

    # ---------- 모바일 390 ----------
    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mo.goto(url, wait_until="networkidle")
    mo.wait_for_timeout(900)
    s = mo.evaluate(STATE_JS)
    print("[390] 첫 화면:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep1"], "390에서도 처음엔 제1편만")
    expect(s["docW"] <= s["winW"], "390 문서 가로 넘침 없음")
    expect(s["bar"] and s["bar"]["rows"] == 1, "탭 세 칸이 한 줄에 선다")
    expect(s["bar"]["h"] <= 120, f"탭 바 높이 {s['bar']['h']}px (≤120)")
    shots_for(mo, "390")

    mo.locator('[data-ep-tab="3"]').click()
    mo.wait_for_timeout(800)
    s = mo.evaluate(STATE_JS)
    print("[390] 제3편 탭 클릭:", brief(s))
    expect([p["id"] for p in s["panels"] if p["display"] != "none"] == ["ep3"], "390에서 제3편만 보인다")
    expect(s["docW"] <= s["winW"], "390 제3편 문서 가로 넘침 없음")
    mo.evaluate("() => window.scrollTo(0, document.body.scrollHeight - 900)")
    mo.wait_for_timeout(300)
    mo.screenshot(path=str(OUT / "여순-탭-390-3편끝.png"))

    # ---------- 스크립트가 없을 때: 세 편이 모두 펼쳐진다 ----------
    ctx = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844})
    pg = ctx.new_page()
    pg.goto(url, wait_until="load")
    pg.wait_for_timeout(400)
    seen = [ep for ep in ("#ep1", "#ep2", "#ep3") if pg.locator(ep).is_visible()]
    print("[JS 끔] 보이는 편:", seen)
    expect(seen == ["#ep1", "#ep2", "#ep3"], "스크립트가 없으면 세 편이 모두 보인다")

    b.close()

print("\n결과:", "통과" if ok else "실패")
sys.exit(0 if ok else 1)
