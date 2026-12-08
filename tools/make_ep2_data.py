# -*- coding: utf-8 -*-
"""여순 연재 원고(docx)에서 지면 데이터 조각을 뽑는다.

원고 문자열을 손으로 옮기다 생기는 오차를 막으려고, 문단·표 셀을 그대로 읽어
파이썬 리터럴로 찍는다. 원고에 굵게 표시된 도입어만 **…** 로 감싼다.

사용
    python3 tools/make_ep2_data.py <원고.docx>
    → 표 조각(_yeosu.py TABLES)과 회차 조각(YEOSU_EPISODES)을 표준출력으로 낸다.
      이미 _yeosu.py 에 반영된 뒤에는 대조용으로만 쓴다(tools/verify_ep2_data.py).
"""
import sys
import zipfile
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'


def load(src):
    z = zipfile.ZipFile(src)
    root = ET.fromstring(z.read('word/document.xml'))
    body = root.find(W + 'body')

    def para_text(pel):
        parts = []
        for r in pel.iter(W + 'r'):
            rPr = r.find(W + 'rPr')
            bold = rPr is not None and rPr.find(W + 'b') is not None
            t = ''.join(x.text or '' for x in r.iter(W + 't'))
            if not t:
                continue
            parts.append('**' + t + '**' if bold else t)
        return ''.join(parts)

    paras, tables = [], []
    for child in body:
        if child.tag == W + 'p':
            paras.append(para_text(child))
        elif child.tag == W + 'tbl':
            tables.append([[para_text(tc.find(W + 'p')) for tc in tr.findall(W + 'tc')]
                           for tr in child.findall(W + 'tr')])
    return paras, tables


def table_fragment(tables):
    widths = {
        'names13': ['11%', '17%', '19%', '37%', '16%'],
        'grades': ['15%', '13%', '22%', '38%', '12%'],
        'nametimeline': ['13%', '49%', '18%', '20%'],
        'usages': ['27%', '61%', '12%'],
        'sources2': ['5%', '14%', '20%', '12%', '10%', '26%', '13%'],
    }
    out = []
    for key, rows in zip(widths, tables):
        out.append(f'    "{key}": {{')
        out.append(f'        "id": "{key}",')
        out.append(f'        "head": {rows[0]!r},')
        out.append('        "rows": [')
        for r in rows[1:]:
            out.append('            ' + repr(r) + ',')
        out.append('        ],')
        out.append(f'        "widths": {widths[key]!r},')
        if key == 'sources2':
            out.append('        "url_labels": {(0, 5): "https://www.nepla.ai/law/…"},')
        out.append('    },')
    return '\n'.join(out)


def episode_fragment(P):
    blocks = [
        ('h2', '1. 역사적 사실'),
        ('h3', '1.1 하나가 아니었던 이름'),
        ('p', P[8]),
        ('h3', '1.2 시기별로 달라진 이름'),
        ('p', P[10]), ('p', P[11]), ('p', P[12]), ('p', P[13]), ('p', P[14]),
        ('h3', '1.3 이름마다 어떤 근거와 비판이 따르는가'),
        ('table', 'names13'),
        ('p', P[16]),
        ('h3', '1.4 이 연재의 호칭 규칙'),
        ('p', P[18]),
        ('h3', '1.5 기록을 읽는 법'),
        ('p', P[20]),
        ('table', 'grades'),
        ('p', P[21]),
        ('h3', '1.6 같은 일, 다른 기록: 확인된 사례'),
        ('ul', [P[i] for i in range(23, 28)]),
        ('p', P[28]),
        ('h2', '2. 평가'),
        ('p', P[30]),
        ('h3', '2.1 합의된 것과 다투어지는 것'),
        ('p', P[32]),
        ('h3', '2.2 이 연재의 평가'),
        ('p', P[34]),
        ('h3', '2.3 기록에 대한 평가'),
        ('p', P[36]),
        ('h2', '3. 의의'),
        ('p', P[38]),
        ('h3', '3.1 국가의 인식을 읽는 단서'),
        ('p', P[40]),
        ('h3', '3.2 법령이 택한 방식'),
        ('p', P[42]),
        ('h3', '3.3 이후 모든 편의 읽기 규칙'),
        ('p', P[44]),
        ('h2', '4. 이 편에서 확인하지 못한 것'),
        ('ul', [P[i] for i in range(46, 54)]),
        ('preview', '다음 편은 1945년부터 1955년까지의 연표다.', '제3편 예고'),
        ('h2', '첨부자료'),
        ('details', '첨부 1. 이름과 논쟁의 연표', [('table', 'nametimeline')]),
        ('details', '첨부 2. 사건 호칭 사용례', [('table', 'usages')]),
        ('details', '첨부 3. 자료 카드 양식', [('p', P[58])]),
        ('h2', '출처'),
        ('details', '출처 표 26건 — 번호·기관·문서명·작성일·문서번호·URL·등급',
         [('p', P[60]), ('table', 'sources2')]),
    ]

    out = ['    {', '        "num": 2,', f'        "title": {P[1]!r},',
           '        "list_title": "이름과 기록을 읽는 법",', '        "issue": "2026년 12월호",',
           f'        "meta": {P[2]!r},', f'        "standfirst": {P[3]!r},',
           '        "readbox": [', f'            {P[4]!r},', f'            {P[5]!r},', '        ],',
           '        "blocks": [']

    def emit(b, ind):
        pre = ' ' * ind
        if b[0] in ('h2', 'h3', 'table'):
            out.append(f'{pre}[{b[0]!r}, {b[1]!r}],')
        elif b[0] == 'p':
            out.append(f'{pre}("p", {b[1]!r}),')
        elif b[0] == 'ul':
            out.append(f'{pre}("ul", [')
            for item in b[1]:
                out.append(f'{pre}    {item!r},')
            out.append(f'{pre}]),')
        elif b[0] == 'preview':
            out.append(f'{pre}("preview", {b[1]!r}, {b[2]!r}),')
        elif b[0] == 'details':
            out.append(f'{pre}(')
            out.append(f'{pre}    "details",')
            out.append(f'{pre}    {b[1]!r},')
            out.append(f'{pre}    [')
            for sub in b[2]:
                emit(sub, ind + 8)
            out.append(f'{pre}    ],')
            out.append(f'{pre}),')

    for b in blocks:
        emit(b, 12)
    out += ['        ],', '        "preview": \'다음 편은 1945년부터 1955년까지의 연표다.\',',
            f'        "colophon": {P[61]!r},', '    },']
    return '\n'.join(out)


if __name__ == '__main__':
    paras, tables = load(sys.argv[1])
    print('# ---- TABLES 조각 ----')
    print(table_fragment(tables))
    print()
    print('# ---- YEOSU_EPISODES 조각 ----')
    print(episode_fragment(paras))
