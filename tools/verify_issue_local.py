# -*- coding: utf-8 -*-
"""현안 카드뉴스 7장 — 로컬 빌드 점검.

    python3 tools/verify_issue_local.py

점검: 현안 탭 이름, 카드 7장이 1/7~7/7 순서로 붙었는지, 이미지가 모두 실제로
      로드됐는지(1080x1080), 가로 넘침이 없는지, 라이트박스 다음 장 넘김,
      '발행인이 직접 만든' 문구가 없는지.
캡처: PC 1440 · 모바일 390.
"""
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / ".verify"
OUT.mkdir(exist_ok=True)
PORT = 8793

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
      return {docScroll: d.scrollWidth, winW: window.innerWidth,
              count: btns.length, imgs: imgs,
              tab: document.querySelector('[data-cat-tab="issue"] .tab-name').textContent.trim(),
              panelOn: document.querySelector('#cat-issue').classList.contains('is-active'),
              phrase: document.body.innerText.includes('발행인이 직접 만든')};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{max(0, m['docScroll'] - m['winW'])}px · 카드 {m['count']}장 · "
          f"현안 탭 '{m['tab']}' · 패널 표시 {m['panelOn']} · 문구 {m['phrase']}")
    ok = (m["count"] == 7 and not m["phrase"] and m["panelOn"]
          and max(0, m["docScroll"] - m["winW"]) == 0)
    for i in m["imgs"]:
        state = "OK" if (i["complete"] and i["w"] == 1080 and i["h"] == 1080) else "FAIL"
        if state == "FAIL":
            ok = False
        print(f"   {i['gnum']:>5}  {i['src']}  {i['w']}x{i['h']}  표시 {i['box'][0]}x{i['box'][1]}  {state}")
    return ok


def open_issue(page, base):
    page.goto(f"{base}/policy.html#cat-issue", wait_until="load")
    page.wait_for_timeout(900)
    page.click('[data-cat-tab="issue"]')
    page.wait_for_timeout(600)


def scroll_to(page, selector, offset=40):
    page.evaluate(
        """([sel, off]) => {
          const el = document.querySelector(sel);
          if (!el) return;
          const y = el.getBoundingClientRect().top + window.scrollY - off;
          window.scrollTo(0, Math.max(0, y));
        }""",
        [selector, offset],
    )
    page.wait_for_timeout(350)


def main():
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(PORT), "--bind", "127.0.0.1"],
                           cwd=str(ROOT), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    base = f"http://127.0.0.1:{PORT}/test1-8F3K2"
    all_ok = True
    try:
        with sync_playwright() as p:
            env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                                    "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
            b = p.chromium.launch(env=env)

            pc = b.new_page(viewport={"width": 1440, "height": 900})
            open_issue(pc, base)
            scroll_to(pc, '.card-gallery[data-cards="issue"]', 120)
            pc.wait_for_timeout(1400)
            pc.screenshot(path=f"{OUT}/issue-1440-1-탭과-제목.png")
            all_ok &= read_gallery(pc, "1440")
            pc.screenshot(path=f"{OUT}/issue-1440-2-갤러리.png", full_page=False)
            scroll_to(pc, '.card-gallery[data-cards="issue"] button:nth-child(7)', 200)
            pc.screenshot(path=f"{OUT}/issue-1440-3-갤러리-아래.png")
            # 라이트박스: 1장 열고 다음 장으로
            pc.evaluate("() => document.querySelector('.card-gallery[data-cards=\"issue\"]').scrollIntoView()")
            pc.wait_for_timeout(300)
            pc.click('.card-gallery[data-cards="issue"] button:nth-child(1)')
            pc.wait_for_timeout(700)
            lb1 = pc.evaluate("() => { const lb=document.querySelector('.lb'); return !!lb && (lb.classList.contains('on') || getComputedStyle(lb).display !== 'none'); }")
            src1 = pc.evaluate("() => document.querySelector('.lb img').getAttribute('src')")
            pc.screenshot(path=f"{OUT}/issue-1440-4-라이트박스1.png")
            pc.click(".lb-next")
            pc.wait_for_timeout(600)
            src2 = pc.evaluate("() => document.querySelector('.lb img').getAttribute('src')")
            pc.screenshot(path=f"{OUT}/issue-1440-5-라이트박스2.png")
            pc.keyboard.press("Escape")
            pc.wait_for_timeout(300)
            print(f"[1440] 라이트박스 열림 {lb1} · 1장 {src1} · 다음 {src2}")
            all_ok &= bool(lb1) and src2 != src1
            # 글 전문 펼치기
            pc.evaluate("() => { const d=document.querySelector('#cat-issue .story-text'); d.open=true; d.scrollIntoView(); }")
            pc.wait_for_timeout(500)
            pc.screenshot(path=f"{OUT}/issue-1440-6-글전문.png")

            mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            open_issue(mo, base)
            scroll_to(mo, '.card-gallery[data-cards="issue"]', 90)
            mo.wait_for_timeout(1400)
            mo.screenshot(path=f"{OUT}/issue-390-1-탭과-제목.png")
            all_ok &= read_gallery(mo, "390")
            mo.screenshot(path=f"{OUT}/issue-390-2-갤러리.png")

            # 다른 두 분류(안전·문화예술)에도 문구가 없는지
            for tag, key in [("safety", "안전"), ("culture", "문화예술")]:
                v = b.new_page(viewport={"width": 1440, "height": 900})
                v.goto(f"{base}/policy.html#{'cat-' + tag}", wait_until="load")
                v.wait_for_timeout(700)
                v.click(f'[data-cat-tab="{tag}"]')
                v.wait_for_timeout(500)
                res = v.evaluate("() => ({phrase: document.body.innerText.includes('발행인이 직접 만든'), src: document.querySelector('#cat-' + document.querySelector('[data-cat-tab].is-active').dataset.catTab + ' .source') ? document.querySelector('#cat-' + document.querySelector('[data-cat-tab].is-active').dataset.catTab + ' .source').textContent.trim() : null})")
                print(f"[{key}] 문구 {res['phrase']} · 출처줄 {res['src']}")
                all_ok &= not res["phrase"]
                v.close()
            b.close()
    finally:
        srv.terminate()
    print("결과:", "OK" if all_ok else "FAIL")


if __name__ == "__main__":
    main()
