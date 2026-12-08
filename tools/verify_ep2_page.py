# -*- coding: utf-8 -*-
"""빌드된 history.html의 제2편과 원고(docx)를 대조한다.

- 원고 문단 62개가 화면 글자에 그대로 있는지
- 원고 표 5개의 행·칸 수와 칸 문구가 그대로인지
"""
import html as htmllib
import re
import sys
import zipfile
from html.parser import HTMLParser
from xml.etree import ElementTree as ET

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
SRC = sys.argv[1]
PAGE = sys.argv[2] if len(sys.argv) > 2 else 'history.html'

z = zipfile.ZipFile(SRC)
root = ET.fromstring(z.read('word/document.xml'))
body = root.find(W + 'body')


def para_text(pel):
    return ''.join(x.text or '' for x in pel.iter(W + 't'))


docx_paras, docx_tables = [], []
for child in body:
    if child.tag == W + 'p':
        docx_paras.append(para_text(child))
    elif child.tag == W + 'tbl':
        docx_tables.append([[para_text(tc.find(W + 'p')) for tc in tr.findall(W + 'tc')]
                            for tr in child.findall(W + 'tr')])


class Grab(HTMLParser):
    """article#ep2 안의 글자와 표 구조를 모은다."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_ep = False
        self.depth = 0
        self.text = []
        self.tables = []
        self.rows = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'article':
            if a.get('id') == 'ep2':
                self.in_ep = True
                self.depth = 1
            return
        if not self.in_ep:
            return
        if tag == 'article':
            self.depth += 1
        if tag == 'table':
            self.tables.append([])
        elif tag == 'tr':
            self.rows = []
            self.tables[-1].append(self.rows)
        elif tag in ('td', 'th'):
            self.cell = []

    def handle_endtag(self, tag):
        if not self.in_ep:
            return
        if tag in ('td', 'th') and self.cell is not None:
            self.rows.append(''.join(self.cell).strip())
            self.cell = None
        elif tag == 'article':
            self.depth -= 1
            if self.depth == 0:
                self.in_ep = False

    def handle_data(self, data):
        if not self.in_ep:
            return
        self.text.append(data)
        if self.cell is not None:
            self.cell.append(data)


page = open(PAGE, encoding='utf-8').read()
g = Grab()
g.feed(page)
flat = re.sub(r'\s+', ' ', ''.join(g.text))


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


missing = [t for t in docx_paras if t and norm(t) not in flat and not t.startswith('여순 10·19, 기억과 기록')]
print('■ 제2편 문단 대조')
print('  원고 문단', len(docx_paras), '· 화면에서 찾지 못한 문단', len(missing))
for m in missing:
    print('   MISSING:', m[:100])

print('■ 제2편 표 대조 (화면 순서: 1.3표 · 1.5표 · 첨부1 · 첨부2 · 출처)')
print('  화면 표 개수', len(g.tables), '/ 원고 표 개수', len(docx_tables))
for i, (gt, dt) in enumerate(zip(g.tables, docx_tables)):
    same_shape = len(gt) == len(dt) and all(len(a) == len(b) for a, b in zip(gt, dt))
    diff = [(r, c) for r, (a, b) in enumerate(zip(gt, dt)) for c, (x, y) in enumerate(zip(a, b)) if x != y]
    print(f'  표{i+1}: 행 {len(gt)}/{len(dt)}, 칸수 일치={same_shape}, 다른 칸={len(diff)}')
    for r, c in diff[:5]:
        print(f'    행{r} 칸{c}: 화면 {gt[r][c]!r}')
        print(f'             원고 {dt[r][c]!r}')
