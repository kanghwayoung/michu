# -*- coding: utf-8 -*-
"""한 줄 리뷰 입력 폼 배치 확인 (읽기만).

사용법: python3 tools/hanul-review/check_layout.py [URL]
  URL 기본값은 라이브 지면. 로컬은 file://.../preview-review/index.html
"""
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
OUT = ROOT / ".verify"
OUT.mkdir(exist_ok=True)
URL = sys.argv[1] if len(sys.argv) > 1 else "https://magazine.kanghwayoung.com/preview-review/"
TAGPRE = "local" if URL.startswith("file:") else "live"

STATE_JS = """() => {
  const q = s => document.querySelector(s);
  const r = s => { const el = q(s); if (!el) return null;
    const b = el.getBoundingClientRect();
    return { x: Math.round(b.left), y: Math.round(b.top + scrollY),
             w: Math.round(b.width), h: Math.round(b.height), right: Math.round(b.right) }; };
  const name = r('.review-name-input'), body = r('.review-body-input'), btn = r('.review-submit');
  const fields = r('.review-fields'), foot = r('.review-foot'), count = r('.review-count');
  const fs = s => { const el = q(s); return el ? getComputedStyle(el).fontSize : null; };
  return {
    win: window.innerWidth,
    fields, name, body, btn, foot, count,
    sameRowNameVsBody: name && body ? Math.abs(name.y - body.y) < 6 : null,
    btnSameRowAsBody: body && btn ? Math.abs((body.y + body.h / 2) - (btn.y + btn.h / 2)) < 6 : null,
    btnRightOfBody: body && btn ? btn.x >= body.right : null,
    nameWidthPct: name && fields ? Math.round(name.w / fields.w * 100) : null,
    countBelow: count && fields ? count.y > fields.y + fields.h : null,
    fontSize: { name: fs('.review-name-input'), body: fs('.review-body-input'),
                btn: fs('.review-submit'), count: fs('.review-count') },
    overflowX: document.documentElement.scrollWidth - window.innerWidth,
  };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    report = {}
    for w, h, tag in ((1440, 1000, "1440"), (390, 844, "390")):
        page = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(1200)
        report[tag] = page.evaluate(STATE_JS)
        el = page.query_selector(".review")
        el.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        el.screenshot(path=str(OUT / f"rvl-{TAGPRE}-{tag}-한줄리뷰폼.png"))
        page.locator(".review-form").screenshot(path=str(OUT / f"rvl-{TAGPRE}-{tag}-폼만.png"))
        page.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
