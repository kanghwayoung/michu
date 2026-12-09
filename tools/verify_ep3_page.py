#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""제3편 지면 검증 — 원고 docx와 빌드된 history.html 을 대조한다.

    python3 tools/verify_ep3_page.py [history.html 경로]

확인하는 것
  1) 원고 문단 62개가 지면에 글자 그대로 있는가(공백만 정리해 비교)
  2) 표 7개의 행·열 수와 셀 글자가 원고와 같은가
  3) 하이퍼링크 수(표 안 62 + 문단 3 + 출처 URL 34 = 99)
  4) 기록사진 주의 문구가 2곳(읽기 전에 아래, 첨부 1 링크 표 앞)에 있는가
  5) 3편 미수록 전제 문구('제3편은 다음 호에')가 남아 있지 않은가
"""
import re
import sys
import zipfile
from html.parser import HTMLParser
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NS = {"w": W[1:-1]}
ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DOCX = ROOT.parent.parent / "attachments/2026-12-09" / (
    "여순 10·19, 기억과 기록 — 제3편. 1945~1955 한눈에 보기-"
    "41bf67e8b09049b9a8393212df9f7d30.docx"
)
DEFAULT_HTML = ROOT / "test1-8F3K2/history.html"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def docx_facts(path):
    with zipfile.ZipFile(path) as z:
        doc = ET.fromstring(z.read("word/document.xml"))

    def text(el):
        return "".join(t.text or "" for t in el.iter(W + "t"))

    body = doc.find("w:body", NS)
    paras, tables = [], []
    for child in body:
        tag = child.tag.split("}")[1]
        if tag == "p":
            paras.append(norm(text(child)))
        elif tag == "tbl":
            rows = []
            for tr in child.findall("w:tr", NS):
                rows.append([norm("\n".join(text(p) for p in tc.findall("w:p", NS)))
                             for tc in tr.findall("w:tc", NS)])
            tables.append(rows)
    links = len(list(body.iter(W + "hyperlink")))
    urls = sum(len(re.findall(r"https?://[^\s,<]+", text(tc)))
               for tbl in body.findall("w:tbl", NS)
               for tc in tbl.iter(W + "tc"))
    return paras, tables, links, urls


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.ep3 = None           # ep3 안쪽 텍스트 모음
        self.in_ep3 = False
        self.cur_article_depth = None
        self.tables = []
        self.table = None
        self.row = None
        self.cell = None
        self.anchors = []
        self.callouts = []
        self.capture = None
        self.text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "article" and a.get("id") == "ep3":
            self.in_ep3 = True
            self.depth = 0
        if self.in_ep3:
            self.depth += 1
        if not self.in_ep3:
            return
        if tag == "table":
            self.table = {"rows": []}
            self.tables.append(self.table)
        elif tag == "tr" and self.table is not None:
            self.row = []
            self.table["rows"].append(self.row)
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        if tag == "a" and a.get("href", "").startswith("http"):
            self.anchors.append(a["href"])
        elif tag == "aside" and "callout" in (a.get("class") or ""):
            self.callouts.append({"cls": a.get("class"), "text": ""})
            self.capture = "callout"
            self.cur_callout = len(self.callouts) - 1

    def handle_endtag(self, tag):
        if not self.in_ep3:
            return
        if tag == "table":
            self.table = None
        elif tag == "tr":
            self.row = None
        elif tag in ("td", "th"):
            if self.row is not None and self.cell is not None:
                self.row.append(norm("".join(self.cell)))
            self.cell = None
        elif tag == "aside":
            self.capture = None
        elif tag == "article":
            self.in_ep3 = False
        self.depth -= 1

    def handle_data(self, data):
        if not self.in_ep3:
            return
        self.text.append(data)
        if self.cell is not None:
            self.cell.append(data)
        if self.capture == "callout":
            self.callouts[self.cur_callout]["text"] += data


def main():
    html_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_HTML
    paras, tables, nlinks, urls = docx_facts(DEFAULT_DOCX)
    html = html_path.read_text(encoding="utf-8")
    c = Collector()
    c.feed(html)
    page = norm("".join(c.text))

    ok = True
    HEAD_TITLE = "여순 10·19, 기억과 기록"
    full = norm(re.sub(r"<[^>]+>", " ", html))
    missing = [
        p for p in paras
        if p and p not in page and not (p == HEAD_TITLE and p in full)
    ]
    print(f"[1] 원고 문단 {len(paras)}개 → 지면 누락 {len(missing)}개")
    for m in missing[:5]:
        print("    누락:", m[:60])
    ok &= not missing

    print(f"[2] 표 원고 {len(tables)}개 / 지면 {len(c.tables)}개")
    for i, (want, got) in enumerate(zip(tables, c.tables), 1):
        same_rows = len(want) == len(got["rows"])
        same_cells = all(len(w) == len(g) for w, g in zip(want, got["rows"]))
        diff = [
            (r + 1, ci + 1)
            for r, (w, g) in enumerate(zip(want, got["rows"]))
            for ci, (wc, gc) in enumerate(zip(w, g))
            if norm(wc) != norm(gc)
            # 출처표 nepla URL 은 화면에 줄여 쓴 표기(url_labels)를 쓴다. 원문 주소는 href 에 있다.
            and not (norm(wc).startswith("https://www.nepla.ai/law/") and gc.endswith("…"))
        ]
        print(f"    표 {i}: 행 {len(want)}/{len(got['rows'])} "
              f"{'OK' if same_rows and same_cells else 'MISMATCH'} 셀 불일치 {len(diff)}")
        for d in diff[:5]:
            print("      불일치", d)
        ok &= same_rows and same_cells and not diff

    want_links = nlinks + urls
    print(f"[3] 링크 원고 하이퍼링크 {nlinks} + 출처 URL {urls} = {want_links} / 지면 {len(c.anchors)}")
    ok &= len(c.anchors) == want_links

    print(f"[4] 주의 문구 {len(c.callouts)}곳")
    for co in c.callouts:
        print("    -", co["cls"], "|", norm(co["text"])[:70])
    ok &= len(c.callouts) == 2

    stale = "제3편은 다음 호에" in html
    print(f"[5] '제3편은 다음 호에' 문구: {'남아 있음' if stale else '없음'}")
    ok &= not stale

    print("\n결과:", "통과" if ok else "실패")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
