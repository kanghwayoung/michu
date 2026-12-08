# -*- coding: utf-8 -*-
"""이슈&뉴스·정책&칼럼 라이브 지면 상단을 PC 1440 폭으로 캡처한다."""
import sys
from playwright.sync_api import sync_playwright

BASE = "https://kanghwayoung.github.io/michu"
CB = sys.argv[1] if len(sys.argv) > 1 else "20261208k"
OUT = "/workspace/attachments/2026-12-08"

PAGES = [
    ("news", "newsfix2-1440-1-이슈뉴스-상단.png"),
    ("policy", "newsfix2-1440-2-정책칼럼-상단.png"),
]

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    pc = b.new_page(viewport={"width": 1440, "height": 900})
    for page, name in PAGES:
        pc.goto(f"{BASE}/{page}.html?cb={CB}", wait_until="networkidle")
        pc.wait_for_timeout(800)
        pc.evaluate("() => window.scrollTo(0, 0)")
        pc.wait_for_timeout(250)
        pc.screenshot(path=f"{OUT}/{name}")
        print(f"   캡처 {name} — {pc.title()}")
        # 지면 머리 리드 문단 존재 여부
        n = pc.evaluate("() => document.querySelectorAll('.page-head .lead').length")
        txt = pc.evaluate("() => { const e=document.querySelector('.page-head .lead'); return e ? e.textContent.trim() : null; }")
        print(f"   .page-head .lead 개수={n} 내용={txt}")
    b.close()
print("done")
