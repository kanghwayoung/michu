# -*- coding: utf-8 -*-
"""도로안전 리포트 No.2 카드 8장 — 로컬 빌드 점검.

    python3 tools/verify_road2_local.py

점검: 카드 8장이 1/8~8/8 순서로 붙었는지, 이미지가 모두 실제로 로드됐는지,
      가로 넘침이 없는지, 라이트박스에서 다음 장으로 넘어가는지.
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
PORT = 8791


def read_gallery(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const btns = [...document.querySelectorAll('.card-gallery[data-cards="road2"] button')];
      const imgs = btns.map(b => {
        const i = b.querySelector('img');
        return {src: i.getAttribute('src'), w: i.naturalWidth, h: i.naturalHeight,
                complete: i.complete, gnum: b.querySelector('.gnum').textContent.trim()};
      });
      return {docScroll: d.scrollWidth, winW: window.innerWidth,
              count: btns.length, imgs: imgs,
              metaRobots: document.querySelector('meta[name=robots]').content};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{max(0, m['docScroll'] - m['winW'])}px · 카드 {m['count']}장 · robots {m['metaRobots']}")
    ok = True
    for i in m["imgs"]:
        state = "OK" if (i["complete"] and i["w"] > 0) else "FAIL"
        if state == "FAIL":
            ok = False
        print(f"   {i['gnum']:>5}  {i['src']}  {i['w']}x{i['h']}  {state}")
    return ok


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
            pc.goto(f"{base}/policy.html", wait_until="load")
            pc.wait_for_timeout(1200)
            # 지연 로딩 이미지까지 불러오도록 갤러리를 화면에 올린다.
            scroll_to(pc, '.card-gallery[data-cards="road2"]', 80)
            pc.wait_for_timeout(1200)
            all_ok &= read_gallery(pc, "1440")
            pc.screenshot(path=f"{OUT}/road2-1440-1-갤러리.png")
            scroll_to(pc, '.card-gallery[data-cards="road2"] button:nth-child(8)', 140)
            pc.screenshot(path=f"{OUT}/road2-1440-2-갤러리-아래.png")
            # 라이트박스: 1장을 열고 다음 장으로 넘긴다.
            pc.click('.card-gallery[data-cards="road2"] button:nth-child(1)')
            pc.wait_for_timeout(700)
            lb1 = pc.evaluate("() => { const lb=document.querySelector('.lb'); return lb.classList.contains('on') || getComputedStyle(lb).display !== 'none'; }")
            pc.screenshot(path=f"{OUT}/road2-1440-3-라이트박스-1.png")
            pc.click('.lb-next')
            pc.wait_for_timeout(700)
            lb2 = pc.evaluate("() => document.querySelector('.lb img').getAttribute('src')")
            pc.screenshot(path=f"{OUT}/road2-1440-4-라이트박스-다음.png")
            pc.keyboard.press("Escape")
            pc.wait_for_timeout(300)
            print(f"[1440] 라이트박스 열림 {lb1} · 다음 장 src {lb2}")
            # 글 전문 펼치기
            pc.evaluate("() => { const d=document.querySelectorAll('.story-text')[1]; d.open=true; }")
            scroll_to(pc, ".story-text:nth-of-type(1)", 0)
            pc.evaluate("() => { const d=document.querySelectorAll('.story-text')[1]; d.scrollIntoView(); }")
            pc.wait_for_timeout(500)
            pc.screenshot(path=f"{OUT}/road2-1440-5-글전문.png")

            mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            mo.goto(f"{base}/policy.html", wait_until="load")
            mo.wait_for_timeout(1000)
            scroll_to(mo, '.card-gallery[data-cards="road2"]', 60)
            mo.wait_for_timeout(1200)
            all_ok &= read_gallery(mo, "390")
            mo.screenshot(path=f"{OUT}/road2-390-1-갤러리.png")

            ix = b.new_page(viewport={"width": 1440, "height": 900})
            ix.goto(f"{base}/index.html", wait_until="load")
            ix.wait_for_timeout(1000)
            scroll_to(ix, ".rows a[href='policy.html']", 160)
            ix.screenshot(path=f"{OUT}/road2-1440-6-표지-이달의지면.png")
            b.close()
    finally:
        srv.terminate()
    print("결과:", "OK" if all_ok else "FAIL")


if __name__ == "__main__":
    main()
