# -*- coding: utf-8 -*-
"""연대 & 나눔 지면을 PC 1440·모바일 390 폭으로 캡처한다.

사용: python3 tools/shoot_solidarity.py [live|local] [cb]
  live  — https://kanghwayoung.github.io/michu/solidarity.html?cb=...
  local — work/michu-web/solidarity.html (빌드 결과 파일)
"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

MODE = sys.argv[1] if len(sys.argv) > 1 else "live"
CB = sys.argv[2] if len(sys.argv) > 2 else "20261208g"
OUT = Path("/workspace/attachments/2026-12-08")
TAG = "sol" if MODE == "live" else "sol-local"

if MODE == "live":
    URL = f"https://kanghwayoung.github.io/michu/solidarity.html?cb={CB}"
else:
    URL = (Path(__file__).resolve().parent.parent / "solidarity.html").as_uri()


def top(page, sel):
    return page.evaluate(
        "(sel) => { const el = document.querySelector(sel); if (!el) return null;"
        " return Math.round(el.getBoundingClientRect().top + window.scrollY); }", sel)


def shoot(page, sel, dy, path):
    y = top(page, sel)
    if y is None:
        print(f"   ! 없음: {sel}")
        return
    page.evaluate("(y) => window.scrollTo(0, Math.max(0, y))", max(0, y + dy))
    page.wait_for_timeout(350)
    page.screenshot(path=str(path))
    print(f"   캡처 {path.name} (scrollY {max(0, y + dy)})")


SHOTS_PC = [
    (".page-head", 0, "1-머리와-리드"),
    (".lead-story", -140, "2-첫기사-머리"),
    ("#values-title", -140, "3-이지면이-향하는-곳"),
    (".donate-box", -120, "4-후원안내"),
]
SHOTS_MO = [
    (".page-head", 0, "1-머리와-리드"),
    (".lead-story", -70, "2-첫기사-머리"),
    ("#values-title", -70, "3-이지면이-향하는-곳"),
    (".donate-box", -60, "4-후원안내"),
]

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)

    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(URL, wait_until="networkidle")
    pc.wait_for_timeout(800)
    print(f"[1440] {URL}")
    for sel, dy, name in SHOTS_PC:
        shoot(pc, sel, dy, OUT / f"{TAG}-1440-{name}.png")

    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    mo.goto(URL, wait_until="networkidle")
    mo.wait_for_timeout(800)
    print("[390]")
    for sel, dy, name in SHOTS_MO:
        shoot(mo, sel, dy, OUT / f"{TAG}-390-{name}.png")

    b.close()
print("done")
