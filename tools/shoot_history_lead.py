# -*- coding: utf-8 -*-
"""역사 연재 라이브 지면 상단을 PC 1440 폭으로 캡처하고 리드 문구를 확인한다."""
import sys
from playwright.sync_api import sync_playwright

BASE = "https://kanghwayoung.github.io/michu"
CB = sys.argv[1] if len(sys.argv) > 1 else "20261208l"
OUT = "/workspace/attachments/2026-12-08"
NAME = "history-leadfix-1440-역사연재-상단.png"

with sync_playwright() as p:
    env = {"LD_LIBRARY_PATH": "/workspace/sysroot/usr/lib/x86_64-linux-gnu:"
                            "/workspace/sysroot/lib/x86_64-linux-gnu:/workspace/sysroot/usr/lib"}
    b = p.chromium.launch(env=env)
    pc = b.new_page(viewport={"width": 1440, "height": 900})
    pc.goto(f"{BASE}/history.html?cb={CB}", wait_until="networkidle")
    pc.wait_for_timeout(800)
    pc.evaluate("() => window.scrollTo(0, 0)")
    pc.wait_for_timeout(250)
    pc.screenshot(path=f"{OUT}/{NAME}")
    print(f"   캡처 {NAME} — {pc.title()}")
    n = pc.evaluate("() => document.querySelectorAll('.page-head .lead').length")
    txt = pc.evaluate("() => { const e=document.querySelector('.page-head .lead'); return e ? e.textContent.trim() : null; }")
    print(f"   .page-head .lead 개수={n}")
    print(f"   리드={txt}")
    print(f"   길이={len(txt) if txt else 0}")
    b.close()
print("done")
