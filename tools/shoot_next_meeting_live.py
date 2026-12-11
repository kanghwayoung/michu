# -*- coding: utf-8 -*-
"""다음 모임 지면(activities.html#next-meeting) 라이브 점검·캡처 (1440·390).

    python3 tools/shoot_next_meeting_live.py

- 두 장의 .event 카드(12월 송년회 + 2027년 1월 미추홀 당원 모임)가 순서대로 서는지
- 문서 가로 넘침(px)과 화면 밖으로 나간 요소
- 카드 사이 간격
- 캡처: attachments/2026-12-11/다음모임-{1440|390}-*.png
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = "https://magazine.kanghwayoung.com/test1-8F3K2/activities.html"
OUT = Path("/workspace/attachments/2026-12-11")
CB = "20261211a"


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
    m = page.evaluate(
        """() => {
      const d = document.documentElement;
      return {docScroll: d.scrollWidth, winW: window.innerWidth,
              bodyOverflow: d.scrollWidth - window.innerWidth};
    }"""
    )
    m2 = page.evaluate(
        """() => {
      const sec = document.querySelector('section[aria-labelledby="next-meeting"]');
      const cards = [...sec.querySelectorAll('.event')];
      const info = cards.map(c => {
        const r = c.getBoundingClientRect();
        return {left: Math.round(r.left), right: Math.round(r.right),
                w: Math.round(r.width), h: Math.round(r.height),
                label: c.querySelector('.label')?.textContent.trim(),
                title: c.querySelector('h2')?.textContent.trim(),
                rows: [...c.querySelectorAll('dt')].map((dt, i) =>
                  dt.textContent.trim() + ': ' +
                  c.querySelectorAll('dd')[i].textContent.trim().replace(/\\s+/g, ' ')),
                links: [...c.querySelectorAll('.event-links a')].map(a => a.textContent.trim())};
      });
      const gap = cards.length > 1
        ? Math.round(cards[1].getBoundingClientRect().top - cards[0].getBoundingClientRect().bottom)
        : null;
      const notice = sec.querySelector('.notice')?.textContent.trim();
      // 화면 폭을 넘는 요소
      const over = [...document.querySelectorAll('main *')].filter(el => {
        const r = el.getBoundingClientRect();
        return r.width > 0 && (r.right > window.innerWidth + 1 || r.left < -1);
      }).slice(0, 8).map(el => ({
        tag: el.tagName.toLowerCase(),
        cls: (el.className || '').toString().slice(0, 40),
        left: Math.round(el.getBoundingClientRect().left),
        right: Math.round(el.getBoundingClientRect().right)
      }));
      const dlCols = cards.map(c => c.querySelector('dl')
        ? getComputedStyle(c.querySelector('dl')).gridTemplateColumns : null);
      return {cards: info, gap, notice, over, dlCols};
    }"""
    )
    print(
        f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
        f"{max(0, m['bodyOverflow'])}px · 카드 {len(m2['cards'])}장 · 카드 사이 {m2['gap']}px"
    )
    for i, c in enumerate(m2["cards"], 1):
        print(f"   카드{i}: {c['label']} / {c['title']} · 폭 {c['w']}px "
              f"(left {c['left']} ~ right {c['right']}) 높이 {c['h']}px")
        for r in c["rows"]:
            print(f"      - {r}")
        print(f"      링크: {', '.join(c['links']) if c['links'] else '없음'}")
    print(f"   출처 문구: {m2['notice']}")
    print(f"   dl 열 폭: {m2['dlCols']}")
    print(f"   화면 밖 요소: {m2['over'] if m2['over'] else '없음'}")
    return m, m2


with sync_playwright() as p:
    env = {
        "LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
        "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"
    }
    b = p.chromium.launch(env=env)

    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(f"{BASE}?v={CB}#next-meeting", wait_until="networkidle")
    pc.wait_for_timeout(1200)
    check(pc, "1440")
    scroll_to(pc, "#next-meeting", 80)
    pc.screenshot(path=str(OUT / "다음모임-1440-1-제목.png"))
    scroll_to(pc, "section[aria-labelledby='next-meeting'] .event", 60)
    pc.screenshot(path=str(OUT / "다음모임-1440-2-12월카드.png"))
    pc.evaluate("""() => {
      const c = document.querySelectorAll('section[aria-labelledby="next-meeting"] .event')[1];
      window.scrollTo(0, Math.max(0, c.getBoundingClientRect().top + window.scrollY - 60));
    }""")
    pc.wait_for_timeout(400)
    pc.screenshot(path=str(OUT / "다음모임-1440-3-1월카드.png"))
    pc.evaluate("""() => {
      const c = document.querySelectorAll('section[aria-labelledby="next-meeting"] .event')[1];
      window.scrollTo(0, Math.max(0, c.getBoundingClientRect().bottom + window.scrollY - 700));
    }""")
    pc.wait_for_timeout(400)
    pc.screenshot(path=str(OUT / "다음모임-1440-4-출처.png"))

    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
    mo.goto(f"{BASE}?v={CB}#next-meeting", wait_until="networkidle")
    mo.wait_for_timeout(1200)
    check(mo, "390")
    scroll_to(mo, "#next-meeting", 20)
    mo.screenshot(path=str(OUT / "다음모임-390-1-제목.png"))
    scroll_to(mo, "section[aria-labelledby='next-meeting'] .event", 20)
    mo.screenshot(path=str(OUT / "다음모임-390-2-12월카드.png"))
    mo.evaluate("""() => {
      const c = document.querySelectorAll('section[aria-labelledby="next-meeting"] .event')[1];
      window.scrollTo(0, Math.max(0, c.getBoundingClientRect().top + window.scrollY - 20));
    }""")
    mo.wait_for_timeout(400)
    mo.screenshot(path=str(OUT / "다음모임-390-3-1월카드.png"))
    mo.evaluate("""() => {
      const c = document.querySelectorAll('section[aria-labelledby="next-meeting"] .event')[1];
      window.scrollTo(0, Math.max(0, c.getBoundingClientRect().bottom + window.scrollY - 760));
    }""")
    mo.wait_for_timeout(400)
    mo.screenshot(path=str(OUT / "다음모임-390-4-출처.png"))

    b.close()
print("캡처 저장:", OUT)
