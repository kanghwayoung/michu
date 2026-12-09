# -*- coding: utf-8 -*-
"""제3편 로컬 미리보기 캡처 — 로컬 http 서버로 빌드 결과를 열어 레이아웃을 점검한다.

    python3 tools/shoot_ep3_local.py

점검: 문서 가로 넘침 0px, 표가 .tbl-wrap 안에서만 스크롤되는지,
      주의 문구 2곳이 보이는지, 첨부 링크 표가 열리는지.
"""
import subprocess
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT.parent.parent / "attachments/2026-12-09"
PORT = 8765


def check(page, label):
    m = page.evaluate("""() => {
      const d = document.documentElement;
      const tables = [...document.querySelectorAll('#ep3 table')].map(t => {
        const w = t.closest('.tbl-wrap');
        return {key: t.className, wrapScroll: w.scrollWidth > w.clientWidth + 1,
                wrapW: w.clientWidth, tblW: Math.round(t.getBoundingClientRect().width)};
      });
      const callouts = [...document.querySelectorAll('#ep3 .callout')].map(c => {
        const r = c.getBoundingClientRect();
        return {w: Math.round(r.width), left: Math.round(r.left), right: Math.round(r.right)};
      });
      return {docScroll: d.scrollWidth, winW: window.innerWidth, tables, callouts};
    }""")
    print(f"[{label}] 창 폭 {m['winW']} · 문서 폭 {m['docScroll']} · 가로 넘침 "
          f"{max(0, m['docScroll'] - m['winW'])}px")
    for t in m["tables"]:
        print(f"   표 {t['key']}: 표 폭 {t['tblW']}px, 감싼 상자 {t['wrapW']}px, "
              f"상자 안 스크롤 {'필요' if t['wrapScroll'] else '없음'}")
    for c in m["callouts"]:
        print(f"   주의 문구 상자 {c['w']}px (left {c['left']}, right {c['right']})")
    return m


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
    try:
        with sync_playwright() as p:
            env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                                    "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
            b = p.chromium.launch(env=env)

            pc = b.new_page(viewport={"width": 1440, "height": 900})
            pc.goto(f"{base}/history.html?cb=20261209d", wait_until="load")
            pc.wait_for_timeout(1500)
            check(pc, "1440")
            scroll_to(pc, "#ep3", 30)
            pc.screenshot(path=f"{OUT}/yeosu3-1440-1-제3편-머리.png")
            scroll_to(pc, "#ep3 .callout--read", 120)
            pc.screenshot(path=f"{OUT}/yeosu3-1440-2-주의문구.png")
            scroll_to(pc, "#ep3 .tbl--ep3_1948", 120)
            pc.screenshot(path=f"{OUT}/yeosu3-1440-3-연표.png")
            scroll_to(pc, "#ep3 .callout:not(.callout--read)", 120)
            pc.screenshot(path=f"{OUT}/yeosu3-1440-4-첨부-링크.png")

            mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            mo.goto(f"{base}/history.html?cb=20261209d", wait_until="load")
            mo.wait_for_timeout(1500)
            check(mo, "390")
            scroll_to(mo, "#ep3", 20)
            mo.screenshot(path=f"{OUT}/yeosu3-390-1-제3편-머리.png")
            scroll_to(mo, "#ep3 .callout--read", 90)
            mo.screenshot(path=f"{OUT}/yeosu3-390-2-주의문구.png")
            scroll_to(mo, "#ep3 .tbl--ep3_1948", 90)
            mo.screenshot(path=f"{OUT}/yeosu3-390-3-연표.png")
            scroll_to(mo, "#ep3 .callout:not(.callout--read)", 90)
            mo.screenshot(path=f"{OUT}/yeosu3-390-4-첨부-링크.png")
            b.close()
    finally:
        srv.terminate()


if __name__ == "__main__":
    main()
