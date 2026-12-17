# -*- coding: utf-8 -*-
"""한 줄 리뷰 테스트 지면 — 1440/390 캡처와 배치 확인 (읽기만)."""
import json
from pathlib import Path

from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent.parent.parent / ".verify"
OUT.mkdir(exist_ok=True)
URL = "https://magazine.kanghwayoung.com/preview-review/"

STATE_JS = """() => {
  const q = s => document.querySelector(s);
  const box = s => { const el = q(s); if (!el) return null;
    const r = el.getBoundingClientRect();
    return { top: Math.round(r.top + scrollY), h: Math.round(r.height), w: Math.round(r.width) }; };
  const items = [...document.querySelectorAll('.review-item')].map(li => ({
    name: li.querySelector('.review-name').textContent,
    top: Math.round(li.getBoundingClientRect().top + scrollY),
    h: Math.round(li.getBoundingClientRect().height),
  }));
  return {
    duo: box('.duo'), review: box('.review'), share: box('.share'), list: box('.review-list'),
    items, count: items.length,
    fsItem: getComputedStyle(q('.review-item')).fontSize,
    fsShare: getComputedStyle(q('.share button')).fontSize,
    fsInput: getComputedStyle(q('.review-name-input')).fontSize,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    winW: window.innerWidth,
  };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    report = {}
    for w, h, tag in ((1440, 1000, "1440"), (390, 844, "390")):
        page = b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
        page.goto(URL, wait_until="networkidle")
        page.wait_for_timeout(1500)
        report[tag] = page.evaluate(STATE_JS)
        el = page.query_selector(".review")
        el.scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.locator(".duo").screenshot(path=str(OUT / f"rv-{tag}-1-목소리갤러리.png"))
        el.screenshot(path=str(OUT / f"rv-{tag}-2-한줄리뷰.png"))
        page.locator(".share").screenshot(path=str(OUT / f"rv-{tag}-3-링크복사.png"))
        page.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
