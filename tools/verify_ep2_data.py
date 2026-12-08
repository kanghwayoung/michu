# -*- coding: utf-8 -*-
"""제2편 지면 데이터가 원고(docx)와 한 글자도 다르지 않은지 확인한다.

- docx 문단 62개·표 5개의 모든 셀 문구가 _yeosu.py 의 제2편 항목 안에 그대로 있는지
- 표의 행·열 구조가 같은지
"""
import sys, zipfile
from xml.etree import ElementTree as ET

sys.path.insert(0, '.')
from _yeosu import TABLES, YEOSU_EPISODES, SERIES

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC = sys.argv[1]
z = zipfile.ZipFile(SRC)
root = ET.fromstring(z.read('word/document.xml'))
body = root.find(W + 'body')


def para_text(pel):
    return ''.join(x.text or '' for x in pel.iter(W + 't'))


paras, tables = [], []
for child in body:
    if child.tag == W + 'p':
        paras.append(para_text(child))
    elif child.tag == W + 'tbl':
        tables.append([[para_text(tc.find(W + 'p')) for tc in tr.findall(W + 'tc')]
                       for tr in child.findall(W + 'tr')])

ep = YEOSU_EPISODES[1]
assert ep['num'] == 2


def collect(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, tuple):
        for x in node[1:]:
            collect(x, out)
    elif isinstance(node, list):
        for x in node:
            collect(x, out)


strings = []
for key in ('title', 'list_title', 'issue', 'meta', 'standfirst', 'preview', 'colophon'):
    strings.append(ep[key])
collect(ep['readbox'], strings)
collect(ep['blocks'], strings)
texts = [s.replace('**', '') for s in strings]

missing = [t for t in paras if t and t not in texts and t != SERIES['title']]
print('문단', len(paras), '· 문단 누락', len(missing))
for m in missing:
    print('  MISSING PARA:', m[:80])

keys = ['names13', 'grades', 'nametimeline', 'usages', 'sources2']
for key, tbl in zip(keys, tables):
    mine = TABLES[key]
    ok_head = mine['head'] == tbl[0]
    ok_rows = mine['rows'] == tbl[1:]
    print(f'표 {key}: 헤더 {len(tbl[0])}칸 일치={ok_head}, 본문 {len(tbl)-1}행 일치={ok_rows}')
    if not ok_rows:
        for a, b in zip(mine['rows'], tbl[1:]):
            if a != b:
                print('   DIFF\n    mine:', a, '\n    docx:', b)

blocks = ep['blocks']
print('블록 수', len(blocks), '· 표 블록', sum(1 for b in blocks if b[0] == 'table'))
print('details 블록', [b[1] for b in blocks if b[0] == 'details'])
