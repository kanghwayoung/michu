#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""『월간 미추』 역사 연재 제4편 지면 데이터(_yeosu4.py) 생성.

원고 docx(2026-12-10 접수, 65문단·표 2개·하이퍼링크 26개)를 그대로 읽어
빌더가 쓰는 블록 표기로 옮긴다. 본문 문자열은 원고에서 기계적으로 옮기므로
사람이 다시 타이핑하지 않는다. 원고가 새로 오면 경로만 바꿔 다시 실행한다.

    python3 tools/make_ep4_data.py "attachments/2026-12-10/....docx"

생성물: _yeosu4.py (EP4, TABLES4)
"""
import re  # noqa: F401  (ep3 생성기와 같은 머리말 유지)
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
NS = {"w": W[1:-1]}

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SRC = ROOT.parent.parent / "attachments/2026-12-10" / (
    "여순 10·19, 기억과 기록 — 제4편. 해방, 미군정, 분단 (1)-"
    "865545631a9346bf878b670b2ecc3522.docx"
)

EP_NUM = 4
WARNING_LABEL = "기록사진 열람 안내"
WARNING_TEXT = (
    "일부 기록사진 링크에는 사건 당시 희생자 등 참혹한 장면이 포함돼 있습니다. "
    "열람 시 유의하시기 바랍니다."
)

# 표마다 열 너비와 모바일 최소 폭(px). 표 순서는 원고 순서 그대로다.
TABLE_SPEC = [
    ("ep4_records", ["8%", "52%", "20%", "20%"], 560),
    ("ep4_sources", ["5%", "14%", "20%", "12%", "10%", "26%", "13%"], 860),
]

# 출처표의 네플라 긴 주소는 표시 글자만 줄인다(href 는 원문 그대로).
URL_LABELS = {
    "ep4_sources": {(20, 5): "https://www.nepla.ai/law/…"},
}

CALLOUT_AFTER = "링크만 제공하며 사진 파일은 이 문서에 복제하지 않았다."

# 원고 출처 [14] 주소는 파일명에 띄어쓰기가 있다('gunji_86_정치의 전개.pdf').
# 그대로 주소를 걸면 '정치의'에서 끊겨 404가 나므로, 표시 글자는 원고 그대로 두고
# 주소만 공백을 %20으로 바꿔 건다.
CELL_LINK_FIX = {
    ("ep4_sources", 13, 5): [
        (
            "https://www.uljin.go.kr/images/02_tour/sub04/pdf/gunji_86_정치의 전개.pdf",
            "https://www.uljin.go.kr/images/02_tour/sub04/pdf/gunji_86_"
            "%EC%A0%95%EC%B9%98%EC%9D%98%20%EC%A0%84%EA%B0%9C.pdf",
        ),
    ],
}


def _text(el):
    return "".join(t.text or "" for t in el.iter(W + "t"))


def _is_bold(run):
    rPr = run.find("w:rPr", NS)
    if rPr is None:
        return False
    b = rPr.find("w:b", NS)
    return b is not None and b.get(W + "val") not in ("0", "false")


def _para_marked(p):
    """문단 글자에 굵은 부분만 **…** 로 표시해 옮긴다(글자는 그대로)."""
    out = []
    for child in p:
        tag = child.tag.split("}")[1]
        if tag == "hyperlink":
            out.append(_text(child))
        elif tag == "r":
            txt = _text(child)
            if _is_bold(child) and txt.strip():
                lead = txt[: len(txt) - len(txt.lstrip())]
                trail = txt[len(txt.rstrip()):]
                out.append(f"{lead}**{txt.strip()}**{trail}")
            else:
                out.append(txt)
    return "".join(out)


def _style(p):
    pPr = p.find("w:pPr", NS)
    if pPr is None:
        return None
    s = pPr.find("w:pStyle", NS)
    return s.get(W + "val") if s is not None else None


def parse_docx(path):
    with zipfile.ZipFile(path) as z:
        doc = ET.fromstring(z.read("word/document.xml"))
        rels = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    relmap = {r.get("Id"): r.get("Target") for r in rels}
    seq = []
    for child in doc.find("w:body", NS):
        tag = child.tag.split("}")[1]
        if tag == "p":
            pairs = [(relmap[h.get(R + "id")], _text(h)) for h in child.iter(W + "hyperlink")]
            pairs = [(label, url) for url, label in pairs]
            seq.append(("p", _para_marked(child), _style(child), pairs))
        elif tag == "tbl":
            rows = []
            cell_links = {}
            for ri, tr in enumerate(child.findall("w:tr", NS)):
                row = []
                for ci, tc in enumerate(tr.findall("w:tc", NS)):
                    ps = tc.findall("w:p", NS)
                    row.append("\n".join(_text(p) for p in ps))
                    pairs = []
                    for h in tc.iter(W + "hyperlink"):
                        url = relmap[h.get(R + "id")]
                        pairs.append((_text(h), url))
                    if pairs:
                        cell_links[(ri, ci)] = pairs
                rows.append(row)
            seq.append(("tbl", rows, cell_links))
    return seq


def build(seq, path):
    # 머리 부분: P1 시리즈 제목, P2 회차 제목, P3 기준줄, P4 리드, P5 '읽기 전에', P6 안내
    title = list_title = meta = standfirst = readbox = colophon = None
    ep_title = None
    blocks = []
    tables = {}
    tno = 0
    i = 0
    pending_ul = []

    def flush_ul():
        if pending_ul:
            blocks.append(("ul", list(pending_ul)))
            pending_ul.clear()

    while i < len(seq):
        item = seq[i]
        if item[0] == "tbl":
            flush_ul()
            key, widths, minpx = TABLE_SPEC[tno]
            rows = item[1]
            # cell_links 는 머리글 행(0행)까지 센 좌표라, 머리글을 뺀 rows 기준으로 1씩 당긴다.
            cell_links = {}
            for (r, c), pairs in item[2].items():
                if r == 0:
                    continue
                cell_links[(r - 1, c)] = pairs
            table = {
                "id": key,
                "head": rows[0],
                "rows": rows[1:],
                "widths": widths,
                "cell_links": cell_links,
                "min_px": minpx,
            }
            if key in URL_LABELS:
                table["url_labels"] = URL_LABELS[key]
            for (tkey, r, c), pairs in CELL_LINK_FIX.items():
                if tkey != key:
                    continue
                assert rows[r + 1][c].strip() == pairs[0][0], "원고 표 셀이 바뀌었다"
                cell_links[(r, c)] = pairs
                table["cell_links"] = cell_links
            tables[key] = table
            blocks.append(("table", key))
            tno += 1
            i += 1
            continue

        text, st = item[1], item[2]
        plinks = item[3] if len(item) > 3 else []
        nxt_is_tbl = i + 1 < len(seq) and seq[i + 1][0] == "tbl"
        bare = text.replace("**", "")

        if bare == "여순 10·19, 기억과 기록" and title is None:
            title = bare
            i += 1
            continue
        if bare.startswith(f"제{EP_NUM}편.") and list_title is None:
            list_title = bare.split(". ", 1)[1]
            ep_title = bare
            i += 1
            continue
        if meta is None and bare.startswith("2026년 12월 9일 기준"):
            meta = bare
            i += 1
            continue
        if standfirst is None:
            standfirst = bare
            i += 1
            continue
        if bare == "읽기 전에":
            # 다음 문단 하나가 읽기 전에 안내문이다.
            readbox = ["읽기 전에", seq[i + 1][1].replace("**", "")]
            i += 2
            continue

        if st == "Heading2":
            flush_ul()
            blocks.append(("h2", bare))
        elif st == "Heading3":
            flush_ul()
            blocks.append(("h3", bare))
        elif st == "ListParagraph":
            pending_ul.append(bare)
        else:
            flush_ul()
            if plinks:
                blocks.append(("plink", text, plinks))
                # 링크가 걸린 문단이어도, 사진·기록 표 앞 안내문이면 주의 문구를 이어 붙인다.
                if bare.startswith(CALLOUT_AFTER):
                    blocks.append(("callout", WARNING_LABEL, WARNING_TEXT))
                i += 1
                continue
            # 표 바로 앞의 굵은 한 줄(표 제목)만 표제로 세운다. 본문 문단은 그대로 p.
            if nxt_is_tbl and text.startswith("**"):
                blocks.append(("tcap", bare))
            else:
                blocks.append(("p", text))
            if bare.startswith(CALLOUT_AFTER):
                blocks.append(("callout", WARNING_LABEL, WARNING_TEXT))
        i += 1
    flush_ul()

    # 마지막 문단(colophon)은 blocks에서 빼서 별도 필드로 둔다.
    if blocks and blocks[-1][0] == "p" and blocks[-1][1].startswith("이 글은 새로 확인되는"):
        colophon = blocks.pop()[1].replace("**", "")

    ep = {
        "num": EP_NUM,
        "title": ep_title,
        "list_title": list_title,
        "issue": "2026년 12월호",
        "meta": meta,
        "standfirst": standfirst,
        "readbox": readbox,
        "readnotice": {"label": WARNING_LABEL, "text": WARNING_TEXT},
        "blocks": blocks,
        "colophon": colophon,
    }
    return ep, tables, title


def emit(ep, tables, title, out_path):
    def q(s):
        return repr(s)

    L = []
    L.append("# -*- coding: utf-8 -*-")
    L.append('"""『월간 미추』 역사 연재 제4편 「해방, 미군정, 분단」 지면 데이터.')
    L.append("")
    L.append("tools/make_ep4_data.py 가 원고 docx에서 기계적으로 생성한 파일이다.")
    L.append("글자는 원고 그대로이며, 고칠 때는 원고를 다시 받아 생성기를 돌린다.")
    L.append('"""')
    L.append("")
    L.append("EP4 = {")
    for k in ("num", "title", "list_title", "issue", "meta", "standfirst"):
        L.append(f"    {q(k)}: {q(ep[k])},")
    L.append("    'readbox': [")
    for x in ep["readbox"]:
        L.append(f"        {q(x)},")
    L.append("    ],")
    L.append("    'readnotice': {")
    L.append(f"        'label': {q(ep['readnotice']['label'])},")
    L.append(f"        'text': {q(ep['readnotice']['text'])},", )
    L.append("    },")
    L.append("    'blocks': [")
    for b in ep["blocks"]:
        if b[0] == "ul":
            L.append("        ('ul', [")
            for x in b[1]:
                L.append(f"            {q(x)},")
            L.append("        ]),")
        elif b[0] == "callout":
            L.append(f"        ('callout', {q(b[1])},")
            L.append(f"         {q(b[2])}),")
        elif b[0] == "plink":
            L.append(f"        ('plink', {q(b[1])},")
            L.append(f"         {b[2]!r}),")
        else:
            L.append("        (" + ", ".join(q(x) if isinstance(x, str) else str(x) for x in b) + "),")
    L.append("    ],")
    L.append(f"    'colophon': {q(ep['colophon'])},")
    L.append("}")
    L.append("")
    L.append("TABLES4 = {")
    for key, t in tables.items():
        L.append(f"    {q(key)}: {{")
        L.append(f"        'id': {q(t['id'])},")
        L.append(f"        'head': {t['head']!r},")
        L.append("        'rows': [")
        for row in t["rows"]:
            L.append(f"            {row!r},")
        L.append("        ],")
        L.append(f"        'widths': {t['widths']!r},")
        if t.get("cell_links"):
            L.append("        'cell_links': {")
            for k in sorted(t["cell_links"]):
                L.append(f"            {k!r}: {t['cell_links'][k]!r},")
            L.append("        },")
        if t.get("url_labels"):
            L.append(f"        'url_labels': {t['url_labels']!r},")
        L.append("    },")
    L.append("}")
    L.append("")
    Path(out_path).write_text("\n".join(L), encoding="utf-8")


def main():
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SRC
    seq = parse_docx(src)
    ep, tables, title = build(seq, src)
    out = ROOT / "_yeosu4.py"
    emit(ep, tables, title, out)
    paras = sum(1 for s in seq if s[0] == "p")
    links = sum(len(v) for s in seq if s[0] == "tbl" for v in s[2].values())
    print(f"원고: 문단 {paras}, 표 {len(tables)}, 표 안 링크 {links}")
    print(f"블록 {len(ep['blocks'])}개, 표 {len(tables)}개 → {out}")


if __name__ == "__main__":
    main()
