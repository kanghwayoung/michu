# -*- coding: utf-8 -*-
"""이슈&뉴스 지면(라이브)을 PC 1440·모바일 390 폭으로 캡처한다(절대 스크롤 위치)."""
import sys
from playwright.sync_api import sync_playwright

BASE = "https://kanghwayoung.github.io/michu"
CB = sys.argv[1] if len(sys.argv) > 1 else "20261208f"
OUT = "/workspace/attachments/2026-12-08"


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
    page.screenshot(path=path)
    print(f"   캡처 {path.split('/')[-1]} (scrollY {max(0, y + dy)})")


SHOTS_PC = [
    ("#ongoing .follow", -120, "newsfix-1440-2-FOLLOW-UP-머리와-배지.png"),
    ("#ongoing .follow .pull", -160, "newsfix-1440-3-인용과-경과와-예정.png"),
    ("#ongoing .brief", -120, "newsfix-1440-4-브리프카드.png"),
    ("#archive", -120, "newsfix-1440-5-ARCHIVE-머리.png"),
    ("#upcoming", -120, "newsfix-1440-6-다가오는일정.png"),
]
SHOTS_MO = [
    ("#ongoing .follow", -80, "newsfix-390-2-FOLLOW-UP-머리와-배지.png"),
    ("#ongoing .follow .pull", -80, "newsfix-390-3-경과와-예정.png"),
    ("#ongoing .brief", -80, "newsfix-390-4-브리프카드.png"),
    ("#archive", -80, "newsfix-390-5-ARCHIVE-머리.png"),
]

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    url = f"{BASE}/news.html?cb={CB}"

    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(url, wait_until="networkidle")
    pc.wait_for_timeout(800)
    print("[1440]")
    for sel, dy, name in SHOTS_PC:
        shoot(pc, sel, dy, f"{OUT}/{name}")

    mo = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                    is_mobile=True, has_touch=True)
    mo.goto(url, wait_until="networkidle")
    mo.wait_for_timeout(800)
    print("[390]")
    for sel, dy, name in SHOTS_MO:
        shoot(mo, sel, dy, f"{OUT}/{name}")

    b.close()
print("done")
