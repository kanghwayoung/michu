# -*- coding: utf-8 -*-
"""현안 카드뉴스 7장 — 라이브 확인 캡처.

사용: python3 tools/verify_issue_live.py
"""
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://magazine.kanghwayoung.com/test1-8F3K2/policy.html#cat-issue"
OUT = Path("/workspace/attachments/2026-12-14")
OUT.mkdir(parents=True, exist_ok=True)
PHRASE = "발행인이 직접 만든"


def read_gallery(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const btns = [...document.querySelectorAll('.card-gallery[data-cards="issue"] button')];
      const imgs = btns.map(b => {
        const i = b.querySelector('img');
        const r = i.getBoundingClientRect();
        return {src: i.getAttribute('src'), w: i.naturalWidth, h: i.naturalHeight,
                box: [Math.round(r.width), Math.round(r.height)],
                complete: i.complete, gnum: b.querySelector('.gnum').textContent.trim()};
      });
      return {docScroll: d.scrollWidth, winW: window.innerWidth, count: btns.length,
              imgs: imgs,
              tab: document.querySelector('[data-cat-tab="issue"] .tab-name').textContent.trim(),
              cssv: (document.querySelector('link[rel=stylesheet]').href.match(/v=([0-9a-z]+)/) || [])[1] || null,
              phrase: document.body.innerText.includes('발행인이 직접 만든')};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{max(0, m['docScroll'] - m['winW'])}px · 카드 {m['count']}장 · "
          f"현안 탭 '{m['tab']}' · css v={m['cssv']} · 문구 {m['phrase']}")
    ok = m["count"] == 7 and not m["phrase"] and max(0, m["docScroll"] - m["winW"]) == 0
    for i in m["imgs"]:
        state = "OK" if (i["complete"] and i["w"] == 1080 and i["h"] == 1080) else "FAIL"
        if state == "FAIL":
            ok = False
        print(f"   {i['gnum']:>5}  {i['src']}  {i['w']}x{i['h']}  표시 {i['box'][0]}x{i['box'][1]}  {state}")
    return ok


def open_issue(page):
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(800)
    page.click('[data-cat-tab="issue"]')
    page.wait_for_timeout(600)


def main():
    all_ok = True
    with sync_playwright() as p:
        env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                                "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
        b = p.chromium.launch(env=env)

        pc = b.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        resp = pc.goto(URL, wait_until="domcontentloaded")
        print(f"HTTP {resp.status} {resp.url}")
        all_ok &= resp.status == 200
        pc.wait_for_timeout(900)
        pc.click('[data-cat-tab="issue"]')
        pc.wait_for_timeout(600)
        pc.evaluate("() => { const y=document.querySelector('.cat-tabs').getBoundingClientRect().top + window.scrollY - 20; window.scrollTo(0,y); }")
        pc.wait_for_timeout(400)
        pc.screenshot(path=str(OUT / "현안탭-1440-1-탭과-제목.png"))
        pc.evaluate("() => document.querySelector('.card-gallery[data-cards=\"issue\"]').scrollIntoView()")
        pc.wait_for_timeout(1500)
        all_ok &= read_gallery(pc, "1440")
        pc.screenshot(path=str(OUT / "현안탭-1440-2-갤러리.png"))
        pc.evaluate("() => document.querySelector('.card-gallery[data-cards=\"issue\"] button:nth-child(5)').scrollIntoView()")
        pc.wait_for_timeout(600)
        pc.screenshot(path=str(OUT / "현안탭-1440-3-갤러리-아래.png"))
        pc.evaluate("() => document.querySelector('.card-gallery[data-cards=\"issue\"]').scrollIntoView()")
        pc.wait_for_timeout(400)
        pc.click('.card-gallery[data-cards="issue"] button:nth-child(1)')
        pc.wait_for_timeout(800)
        src1 = pc.evaluate("() => document.querySelector('.lb img').getAttribute('src')")
        pc.screenshot(path=str(OUT / "현안탭-1440-4-라이트박스1.png"))
        pc.click(".lb-next")
        pc.wait_for_timeout(700)
        src2 = pc.evaluate("() => document.querySelector('.lb img').getAttribute('src')")
        pc.screenshot(path=str(OUT / "현안탭-1440-5-라이트박스2.png"))
        pc.keyboard.press("Escape")
        pc.wait_for_timeout(300)
        print(f"[1440] 라이트박스 1장 {src1} → 다음 {src2}")
        all_ok &= bool(src1) and src2 != src1
        pc.evaluate("() => { const d=document.querySelector('#cat-issue .story-text'); d.open=true; d.scrollIntoView(); }")
        pc.wait_for_timeout(500)
        pc.screenshot(path=str(OUT / "현안탭-1440-6-글전문.png"))
        all_ok &= not pc.evaluate("() => document.body.innerText.includes('발행인이 직접 만든')")

        mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        mo.goto(URL, wait_until="networkidle")
        mo.wait_for_timeout(900)
        mo.click('[data-cat-tab="issue"]')
        mo.wait_for_timeout(600)
        mo.evaluate("() => { const y=document.querySelector('.cat-tabs').getBoundingClientRect().top + window.scrollY - 12; window.scrollTo(0,y); }")
        mo.wait_for_timeout(400)
        mo.screenshot(path=str(OUT / "현안탭-390-1-탭과-제목.png"))
        mo.evaluate("() => document.querySelector('.card-gallery[data-cards=\"issue\"]').scrollIntoView()")
        mo.wait_for_timeout(1500)
        all_ok &= read_gallery(mo, "390")
        mo.screenshot(path=str(OUT / "현안탭-390-2-갤러리.png"))

        # 안전·문화예술 탭에도 문구가 없고, 출처줄이 무엇인지 남긴다.
        for tag, name in [("safety", "안전"), ("culture", "문화예술")]:
            v = b.new_page(viewport={"width": 1440, "height": 900})
            v.goto(f"https://magazine.kanghwayoung.com/test1-8F3K2/policy.html#cat-{tag}", wait_until="networkidle")
            v.wait_for_timeout(700)
            v.click(f'[data-cat-tab="{tag}"]')
            v.wait_for_timeout(500)
            res = v.evaluate("""() => {
              const panel = document.querySelector('#cat-' + document.querySelector('[data-cat-tab].is-active').dataset.catTab);
              const srcs = [...panel.querySelectorAll('.source')].map(e => e.textContent.replace(/\\s+/g,' ').trim());
              return {phrase: document.body.innerText.includes('발행인이 직접 만든'), srcs};
            }""")
            print(f"[{name}] 문구 {res['phrase']}")
            for s in res["srcs"]:
                print("   출처줄:", s)
            all_ok &= not res["phrase"]
            v.screenshot(path=str(OUT / f"현안탭-확인-{name}-출처줄.png"), full_page=False)
            v.close()
        b.close()
    print("결과:", "OK" if all_ok else "FAIL")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
