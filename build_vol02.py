#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""『월간 미추』 1월호(Vol.02) 비공개 프리뷰 빌더.

preview-vol02/ 아래에 8개 지면(index·news·policy·history·solidarity·activities·
gallery·voice)을 만든다. 기존 공개 창간호(build.py · 루트 지면 · vol.01/ ·
robots.txt · sitemap.xml · rss.xml · assets/)는 읽기만 하고 한 줄도 고치지 않는다.

- 모든 지면 <head> 에 <meta name="robots" content="noindex, nofollow">
- Cloudflare Web Analytics 비콘을 넣지 않는다
- 한 줄 리뷰(review.js)를 붙이지 않는다 — 실제 창간호 구글 시트에 연결되지 않게
- 공용 스타일·로고·스크립트는 ../assets/ 에서 그대로 가져다 쓴다

    python3 build_vol02.py
"""
import html as htmllib
import re
from pathlib import Path

import _vol02_content as C
import _vol02_yeosu as Y
import build as v1  # 창간호의 검증된 본문(연대 & 나눔 · 목소리)을 그대로 가져다 쓴다

ROOT = Path(__file__).resolve().parent
SITE = "https://magazine.kanghwayoung.com"
BASE = "preview-vol02"
OUT_DIR = ROOT / BASE
URL_BASE = f"{SITE}/{BASE}/"
ASSET_V = "20270101b"
DATE = "2027-01-01"

HOME = "https://kanghwayoung.com"
KAKAO = "https://open.kakao.com/o/gtXM7IVi"
KAKAO_CHANNEL_FRIEND = "https://pf.kakao.com/_xdYKxmX/friend"
JOIN = "https://rebuildingkoreaparty.kr/signup/agree-terms"
W001 = "../vol.01/"

NAV = [
    ("표지", "index.html"),
    ("이슈 & 뉴스", "news.html"),
    ("정책 & 칼럼", "policy.html"),
    ("역사 연재", "history.html"),
    ("연대 & 나눔", "solidarity.html"),
    ("우리의 활동", "activities.html"),
    ("포토 갤러리", "gallery.html"),
    ("목소리", "voice.html"),
]

FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500'
    '&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">\n'
    '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/'
    'pretendardvariable-dynamic-subset.min.css">'
)


def esc(s: str) -> str:
    return htmllib.escape(s, quote=True)


def header(active: str) -> str:
    items = []
    for label, href in NAV:
        cur = ' aria-current="page"' if href == active else ""
        items.append(f'        <a href="{href}"{cur}>{label}</a>')
    menu = "\n".join(items)
    return f"""  <header class="site-head">
    <div class="head-utility">
      <a class="sub-link" href="{KAKAO_CHANNEL_FRIEND}" target="_blank" rel="noopener" aria-label="카카오톡 채널 구독"><span class="sub-badge sub-badge--solo">구독</span></a>
      <span class="util-sep" aria-hidden="true"></span>
      <a class="archive-link" href="{W001}">&larr; 지난 호 보기</a>
      <span class="util-sep" aria-hidden="true"></span>
      <span class="archive-link archive-link--disabled" aria-disabled="true" title="최신 호입니다">다음 호 보기 &rarr;</span>
    </div>
    <div class="masthead-block">
      <div class="rule-double-top" aria-hidden="true"></div>
      <div class="head-top">
        <span class="head-kicker">MONTHLY MAGAZINE</span>
        <span class="head-vol">VOL. 02 &middot; JANUARY 2027</span>
      </div>
      <h1 class="masthead"><a href="index.html"><img src="../assets/img/michu-wordmark.svg" alt="MICHU — 월간 미추" width="1067" height="237"></a></h1>
      <div class="rule-double-mid" aria-hidden="true"></div>
      <p class="masthead-kr">월간 미추</p>
      <p class="publisher">발행인 강화영 &mdash; 조국혁신당 미추홀구지역위원장</p>
      <div class="head-tagline">
        <span class="tag-lcp">LOCAL &middot; CULTURE &middot; PEOPLE</span>
        <span class="tag-we">WE <span class="heart" aria-label="사랑">&hearts;</span> MICHU</span>
      </div>
    </div>
    <nav class="menu" aria-label="주요 메뉴">
{menu}
    </nav>
  </header>"""


FOOTER = f"""  <footer class="site-foot">
    <div class="foot-brand-row">
      <a class="foot-party-logo" href="{JOIN}" target="_blank" rel="noopener" aria-label="조국혁신당 당원가입">
        <img src="../assets/img/party-logo.png" alt="조국혁신당" width="400" height="179">
      </a>
      <div class="foot-links">
        <a class="foot-kakao" href="{KAKAO_CHANNEL_FRIEND}" target="_blank" rel="noopener">카카오톡 채널 추가 <span class="sub-badge">구독</span></a>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{HOME}" target="_blank" rel="noopener">미추홀구지역위원회 홈페이지</a></span>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방</a></span>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{JOIN}" target="_blank" rel="noopener">조국혁신당 당원가입</a></span>
      </div>
    </div>
    <div class="copyright">
      <p class="copyright-rights"><strong class="copyright-owner">&copy; 2027 강화영</strong> All Rights Reserved.</p>
      <p class="copyright-credit">Founded &amp; Edited by KANGHWAYOUNG</p>
    </div>
    <p class="foot-domain">magazine.kanghwayoung.com</p>
  </footer>"""

SHARE = """  <div class="share">
    <button type="button" data-share>이 지면 링크 복사</button>
  </div>"""


def page(filename: str, title: str, desc: str, body: str, active: str) -> None:
    url = URL_BASE if filename == "index.html" else URL_BASE + filename
    doc = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="월간 미추">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{URL_BASE}assets/img/cover-winter-rose.jpg">
<meta property="og:locale" content="ko_KR">
<meta name="theme-color" content="#FCFBF9">
<link rel="icon" href="../assets/img/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="../assets/css/style.css?v=20261221c">
<link rel="stylesheet" href="assets/css/vol02.css?v={ASSET_V}">
<script>document.documentElement.className += ' js';</script>
</head>
<body>
<a class="skip" href="#main">본문으로 바로가기</a>
<div class="wrap">
{header(active)}

  <main id="main">
{body}
  </main>
{SHARE}
{FOOTER}
</div>

<button type="button" class="to-top" id="to-top" aria-label="맨 위로">
  <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 19V6M6 12l6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"></path></svg>
</button>

<div class="lb" id="lightbox" role="dialog" aria-modal="true" aria-label="이미지 확대">
  <button type="button" class="lb-close" aria-label="닫기">&times;</button>
  <button type="button" class="lb-nav lb-prev" aria-label="이전 그림">&#8249;</button>
  <img alt="">
  <button type="button" class="lb-nav lb-next" aria-label="다음 그림">&#8250;</button>
  <p class="lb-count" aria-live="polite"></p>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="../assets/js/main.js?v=20261221c"></script>
<script src="assets/js/vol02.js?v={ASSET_V}"></script>
</body>
</html>
"""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / filename).write_text(doc, encoding="utf-8")


# --------------------------------------------------------------------------
# 표지
# --------------------------------------------------------------------------
def democracy_section() -> str:
    tiles = []
    for n in range(1, 11):
        link = C.DEMOCRACY_LINKS.get(str(n))
        if link:
            tiles.append(
                f'        <li><a href="{esc(link)}" target="_blank" rel="noopener" '
                f'aria-label="민주주의는 공짜가 아니다 {n}번 영상">{n}</a></li>'
            )
        else:
            tiles.append(
                f'        <li class="is-off" aria-disabled="true"><span>{n}</span></li>'
            )
    grid = "\n".join(tiles)
    return f"""
    <section class="democracy" aria-labelledby="democracy-title">
      <div class="democracy-head">
        <h2 class="democracy-title" id="democracy-title">민주주의는 공짜가 아니다</h2>
      </div>
      <ol class="democracy-grid" aria-label="숫자 1부터 10까지">
{grid}
      </ol>
    </section>"""


def index_body() -> str:
    cv = C.COVER
    news_items = "\n".join(
        f'          <li><a href="{esc(i["url"])}" target="_blank" rel="noopener">'
        f'<span class="cn-src">{esc(i["src"])}</span>{esc(i["title"])}</a></li>'
        for i in cv["news"]
    )
    toc_items = "\n".join(
        f'        <li><a href="{esc(href)}"><span class="toc-no">{i:02d}</span>'
        f'<span class="toc-body"><span class="toc-cat">{esc(cat)}</span>'
        f'<span class="toc-title">{esc(title)}</span></span></a></li>'
        for i, (cat, title, href) in enumerate(C.TOC, 1)
    )
    mini_caps = ["12월 26일 인천시당 송년모임", "「빛나는 이름, 나는 당원이다」"]
    act_mini = "\n".join(
        f"""        <a href="activities.html">
          <figure>
            <div class="act-mini-thumb">
              <img src="{p['img']}" alt="{esc(p['alt'])}" width="{p['w']}" height="{p['h']}"{'' if i == 0 else ' loading="lazy"'}>
            </div>
            <figcaption class="act-mini-cap">{esc(mini_caps[i])}</figcaption>
          </figure>
        </a>"""
        for i, p in enumerate(C.ACT_PHOTOS)
    )
    return f"""    <h1 class="visually-hidden">월간 미추 VOL. 02 &mdash; 조국혁신당 미추홀구지역위원회 온라인 매거진</h1>

    <section class="cover" aria-label="이달의 사진과 한 줄 생각">
      <div class="cover-shots cover-shots--single">
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="{cv['img']}" width="{cv['w']}" height="{cv['h']}" alt="{esc(cv['alt'])}">
          </button>
        </figure>
      </div>
      <div class="cover-text">
        <p class="label">COVER STORY</p>
        <h2 class="cover-title">{esc(cv['title'])}</h2>
        <p class="cover-quote">{esc(cv['quote'])}</p>
        <p class="cover-note">{esc(cv['note'])}</p>
        <a class="cover-link" href="gallery.html">포토 갤러리 &rarr;</a>
        <div class="cover-news">
          <p class="label">이달의 보도 &middot; 기고</p>
          <ul>
{news_items}
          </ul>
        </div>
      </div>
    </section>

    <section class="section" aria-labelledby="activities-title">
      <div class="sec-head">
        <div>
          <p class="label">OUR ACTIVITIES</p>
          <h2 class="sec-title" id="activities-title">우리의 활동</h2>
        </div>
        <a class="more" href="activities.html">전체 보기 &rarr;</a>
      </div>
      <div class="act-mini">
{act_mini}
      </div>
    </section>

    <section class="section" aria-labelledby="pages-title">
      <div class="sec-head">
        <div>
          <p class="label">FEATURED THIS MONTH</p>
          <h2 class="sec-title" id="pages-title">이달의 지면</h2>
        </div>
      </div>
      <ol class="toc">
{toc_items}
      </ol>
    </section>

    <div class="duo">
      <a href="voice.html">
        <h3>목소리</h3>
        <p>동네 현안 제보&middot;제안 &rarr;</p>
      </a>
      <a href="gallery.html">
        <h3>포토 갤러리</h3>
        <p>이달의 사진 아카이브 &rarr;</p>
      </a>
    </div>
{democracy_section()}"""


# --------------------------------------------------------------------------
# 이슈 & 뉴스
# --------------------------------------------------------------------------
def news_body() -> str:
    d = C.DOME
    facts = "\n".join(
        f'          <div class="fact"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>'
        for k, v in d["facts"]
    )
    timeline = "\n".join(
        f'            <li><span class="tl-date">{esc(dt)}</span>'
        f'<span class="tl-text">{esc(tx)}</span><span class="tl-src">{esc(src)}</span></li>'
        for dt, tx, src in d["timeline"]
    )
    checks = "\n".join(
        f'          <div class="fact"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>'
        for k, v in d["checks"]
    )
    sources = " &middot; ".join(
        f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)} {esc(dt)}</a>'
        for n, dt, u in d["sources"]
    )
    press = "\n".join(
        f"""        <a class="link-card link-card--text" href="{esc(p['url'])}" target="_blank" rel="noopener">
          <div>
            <p class="meta">{esc(p['meta'])}</p>
            <h3>{esc(p['title'])}</h3>
            <p class="summary">{esc(p['summary'])}</p>
            <p class="src">{esc(p['link_text'])} &rarr;</p>
          </div>
        </a>"""
        for p in C.PRESS
    )
    wz = "\n".join(
        f"""        <figure class="wz">
          <button type="button" data-lightbox data-gallery="wz">
            <img src="{w['img']}" alt="{esc(w['alt'])}" loading="lazy" width="{w['w']}" height="{w['h']}">
          </button>
          <figcaption><a href="{esc(w['url'])}" target="_blank" rel="noopener">{esc(w['title'])}</a></figcaption>
        </figure>"""
        for w in C.WEBZINE_FEATURED
    )
    wz_list = "".join(
        f'          <li><a href="{esc(u)}" target="_blank" rel="noopener">'
        f'<span class="lk-date">{esc(dt)}</span><span class="lk-title">{esc(t)}</span>'
        f'<span class="lk-src">{esc(s)}</span></a></li>\n'
        for dt, t, s, u in C.WEBZINE_LIST
    )
    up = C.UPCOMING
    intro = "\n".join(f'        <p class="event-intro">{esc(x)}</p>' for x in up["intro"])
    dl = "\n".join(f'          <dt>{esc(k)}</dt><dd>{esc(v)}</dd>' for k, v in up["dl"])
    tour_rows = "\n".join(
        f'            <tr{" class=\"is-done\"" if state == "완료" else ""}><td class="num">{esc(dt)}</td><td>{esc(reg)}</td>'
        f'<td>{esc(place)}</td><td class="num">{esc(state)}</td></tr>'
        for dt, reg, place, state in up["tour"]
    )
    return f"""    <div class="page-head">
      <p class="label">ISSUE &amp; NEWS &middot; 1월호</p>
      <h1>이슈 &amp; 뉴스</h1>
      <p class="lead">기사 원문은 옮기지 않고 제목&middot;요약&middot;출처&middot;원문 링크로 두었습니다.</p>
    </div>

    <section class="section" id="ongoing" aria-labelledby="ongoing-title">
      <div class="sec-head">
        <div>
          <p class="label">FOLLOW-UP &middot; 진행 중</p>
          <h2 class="sec-title" id="ongoing-title">이달의 꼭지</h2>
        </div>
      </div>
      <article class="follow" id="dome">
        <p class="story-flag"><span class="flag-no">FOLLOW-UP</span><span class="flag-round">{esc(d['round'])}</span><span class="flag-kicker">{esc(d['kicker'])}</span></p>
        <h3 class="follow-title">{esc(d['title'])}</h3>
        <p class="follow-dek">{esc(d['dek'])}</p>
        <dl class="facts">
{facts}
        </dl>
        <blockquote class="pull">
          <p>&ldquo;{esc(d['vision'][0])}&rdquo;</p>
          <cite>{esc(d['vision'][1])}</cite>
        </blockquote>
        <div class="follow-cols">
          <div>
            <h4 class="mini">경과와 예정</h4>
            <ol class="tl">
{timeline}
            </ol>
          </div>
        </div>
        <div class="follow-checks">
          <h4 class="mini">함께 짚을 과제</h4>
          <dl class="facts facts--plain">
{checks}
          </dl>
        </div>
        <p class="srcline">출처: {sources}</p>
      </article>

      <div class="press-block" id="press">
        <div class="sec-head">
          <div>
            <p class="label">PRESS &middot; 언론 보도 &middot; 기고</p>
            <h2 class="sec-title">강화영 위원장 언론보도 &middot; 칼럼</h2>
          </div>
        </div>
{press}
      </div>
    </section>

    <section class="section" id="archive" aria-labelledby="archive-title">
      <div class="sec-head">
        <div>
          <p class="label">ARCHIVE &middot; 쌓이는 자료</p>
          <h2 class="sec-title" id="archive-title">중앙당 공식 웹자보</h2>
        </div>
        <a class="more" href="https://rebuildingkoreaparty.kr/media/webzine" target="_blank" rel="noopener">조국혁신당 웹자보 전체 &rarr;</a>
      </div>
      <p class="sec-lead">조국혁신당이 공식 홈페이지에 올린 웹자보 가운데 대표 세 건을 이미지로 싣고, 나머지는 목록으로 두었습니다. 이미지를 누르면 크게 볼 수 있습니다.</p>
      <div class="wz-grid">
{wz}
      </div>
      <h3 class="mini arch-list-title">같은 기간 중앙당 웹자보</h3>
      <ul class="links">
{wz_list}      </ul>
    </section>

    <section class="section" id="upcoming" aria-labelledby="upcoming-title">
      <div class="sec-head">
        <div>
          <p class="label">CALENDAR &middot; 1월 15일 이후</p>
          <h2 class="sec-title" id="upcoming-title">다가오는 일정</h2>
        </div>
        <p class="sec-note">지난 일정은 싣지 않습니다.<br>날짜&middot;장소는 주최 측이 공개한 값입니다.</p>
      </div>
      <div class="event event--wide" id="townhall">
        <p class="label">{esc(up['label'])}</p>
        <h2>{esc(up['title'])}</h2>
{intro}
        <dl>
{dl}
          <dt>플랫폼</dt><dd>{esc(up['platform'])}</dd>
        </dl>
        <h3 class="mini">{esc(up['tour_title'])}</h3>
        <div class="tbl-wrap">
          <table class="tbl tbl--tour">
            <colgroup><col style="width:15%"><col style="width:17%"><col style="width:50%"><col style="width:18%"></colgroup>
            <thead><tr><th scope="col">날짜</th><th scope="col">지역</th><th scope="col">장소</th><th scope="col">시간</th></tr></thead>
            <tbody>
{tour_rows}
            </tbody>
          </table>
        </div>
        <div class="event-links">
          <a href="{esc(up['link'][1])}" target="_blank" rel="noopener">{esc(up['link'][0])} &rarr;</a>
        </div>
      </div>
    </section>

    <p class="notice">확인 기준일 2027년 1월 1일. 당 소식은 조국혁신당 공식 홈페이지, 지역 소식은 인천광역시&middot;문화체육관광부 보도자료와 해당 언론사 보도에서 확인했습니다.</p>"""


# --------------------------------------------------------------------------
# 정책 & 칼럼 — 마크다운 → HTML
# --------------------------------------------------------------------------
_BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)
_NUM_LINE = re.compile(r"^\d+\.\s")
_END_PUNCT = (".", "!", "…", "”", "」", ")")


def md_inline(text: str) -> str:
    return _BOLD.sub(r"<strong>\1</strong>", esc(text))


def figures_html(figs: list, group: str) -> str:
    items = "\n".join(
        f"""          <figure class="col-fig">
            <button type="button" data-gallery="{group}-fig" data-src="{f['img']}" data-alt="{esc(f['caption'])}">
              <img src="{f['img']}" alt="{esc(f['caption'])}" width="{f['w']}" height="{f['h']}" loading="lazy">
            </button>
            <figcaption>{esc(f['caption'])}</figcaption>
          </figure>"""
        for f in figs
    )
    return f'<div class="col-fig-grid">\n{items}\n        </div>'


def md_to_html(md: str, figs: list, group: str) -> str:
    lines = md.split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.strip() == "{{FIGURES}}":
            out.append(figures_html(figs, group))
            i += 1
            continue
        if line.strip() == "---":
            out.append('<hr class="col-sep" aria-hidden="true">')
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < n and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            th = "".join(f"<th scope=\"col\">{md_inline(c)}</th>" for c in head)
            trs = "\n".join(
                "            <tr>" + "".join(f"<td>{md_inline(c)}</td>" for c in r) + "</tr>"
                for r in body
            )
            out.append(
                '        <div class="tbl-wrap">\n'
                '          <table class="tbl col-tbl">\n'
                f"            <thead><tr>{th}</tr></thead>\n"
                f"            <tbody>\n{trs}\n            </tbody>\n"
                "          </table>\n"
                "        </div>"
            )
            continue
        if line.startswith("- "):
            items = []
            while i < n and lines[i].startswith("- "):
                items.append(f"          <li>{md_inline(lines[i][2:].strip())}</li>")
                i += 1
            out.append("        <ul class=\"col-ul\">\n" + "\n".join(items) + "\n        </ul>")
            continue
        if _NUM_LINE.match(line):
            # 연속된 번호 줄은 목록(출처), 홑줄이면 절 제목
            run = []
            j = i
            while j < n and _NUM_LINE.match(lines[j].rstrip()):
                run.append(lines[j].rstrip())
                j += 1
            single = len(run) == 1
            text = re.sub(r"^\d+\.\s+", "", run[0])
            is_head = single and len(text) <= 70 and not text.endswith(_END_PUNCT)
            if is_head:
                out.append(f'        <h3 class="col-sub">{md_inline(run[0])}</h3>')
                i += 1
            else:
                start = int(re.match(r"^(\d+)\.", run[0]).group(1))
                items = "\n".join(
                    "          <li>" + md_inline(re.sub(r"^\d+\.\s+", "", r)) + "</li>" for r in run
                )
                attr = f' start="{start}"' if start != 1 else ""
                out.append(f'        <ol class="col-ol"{attr}>\n' + items + "\n        </ol>")
                i = j
            continue
        # 문단 한 덩어리(빈 줄까지)
        para = [line.strip()]
        i += 1
        while i < n and lines[i].strip() and not lines[i].startswith(("|", "- ", "{{FIGURES}}")) \
                and not _NUM_LINE.match(lines[i]) and lines[i].strip() != "---":
            para.append(lines[i].strip())
            i += 1
        text = " ".join(para)
        is_head = (
            len(para) == 1
            and len(text) <= 72
            and not text.endswith(_END_PUNCT + ("?",))
            and not text.startswith(("※", "자료 기준일", "이 글은"))
        )
        if is_head:
            out.append(f'        <h3 class="col-sub">{md_inline(text)}</h3>')
        else:
            out.append(f"        <p>{md_inline(text)}</p>")
    return "\n".join(out)


def _card_btn(group: str, i: int, total: int, img: str, alt: str, w: int, h: int) -> str:
    return f"""          <button type="button" data-gallery="{group}" data-src="{img}" data-alt="{esc(alt)}">
            <img src="{img}" alt="{esc(alt)}" loading="lazy" width="{w}" height="{h}">
            <span class="gnum">{i} / {total}</span>
          </button>"""


def column_cards(cards: dict, total: int, tag: str) -> str:
    btns = []
    for i in range(1, total + 1):
        img = f"assets/img/cards/card-{cards['group']}-{i:02d}.webp"
        alt = cards["alt1"] if i == 1 else f"{cards['prefix']} 카드뉴스 {i}/{total}"
        btns.append(_card_btn(cards["group"], i, total, img, alt, 1080, 1080))
    return "\n".join(btns)


def culture_cards(cards: dict) -> str:
    btns = []
    for i in range(1, 4):
        img = f"assets/img/cards/card-{cards['group']}-{i:02d}.webp"
        alt = cards["alt1"] if i == 1 else f"{cards['name']} 카드뉴스 {i}/3"
        btns.append(_card_btn(cards["group"], i, 3, img, alt, 1080, 1350))
    return "\n".join(btns)


def policy_body() -> str:
    cols = []
    for c in C.COLUMNS:
        body = md_to_html(c["body"], c["figures"], c["key"])
        cols.append(f"""      <article class="story column" id="col-{c['key']}">
        <p class="label">연작 {c['no']}편 &middot; 현안 칼럼</p>
        <h3 class="story-title">{esc(c['title'])}</h3>
        <p class="story-dek">{esc(c['dek'])}</p>
        <p class="byline">강화영 &middot; 조국혁신당 미추홀구지역위원장 &middot; {esc(c['date'])}</p>
        <div class="article-body column-body">
{body}
        </div>
        <h4 class="mini card-sub">카드뉴스 7장</h4>
        <div class="card-gallery is-square" data-cards="{c['key']}">
{column_cards(c['cards'], 7, c['key'])}
        </div>
        <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 7장을 이어서 볼 수 있습니다.</p>
      </article>""")

    cult = []
    for a in C.CULTURE:
        blocks = []
        for kind, text in a["blocks"]:
            if kind == "h2":
                blocks.append(f'          <h3 class="sub">{esc(text)}</h3>')
            else:
                blocks.append(f"          <p>{esc(text)}</p>")
        srcs = "\n".join(f"            <li>{esc(s)}</li>" for s in a["sources"])
        cult.append(f"""      <article class="story column" id="col-{a['cards']['group']}">
        <p class="label">THE WORD &middot; 문화예술 칼럼</p>
        <h3 class="story-title">{esc(a['title'])}</h3>
        <p class="story-dek">{esc(a['lead'])}</p>
        <p class="byline">{esc(a['meta'])}</p>
        <div class="article-body column-body">
{chr(10).join(blocks)}
          <h3 class="sub">출처</h3>
          <ul class="col-ul col-ul--src">
{srcs}
          </ul>
        </div>
        <h4 class="mini card-sub">카드뉴스 3장</h4>
        <div class="card-gallery is-trio" data-cards="{a['cards']['group']}">
{culture_cards(a['cards'])}
        </div>
        <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 3장을 이어서 볼 수 있습니다.</p>
      </article>""")

    return f"""    <div class="page-head">
      <p class="label">POLICY &amp; COLUMN &middot; 1월호</p>
      <h1>정책 &amp; 칼럼</h1>
    </div>

    <nav class="ep-tabs cat-tabs" aria-label="정책·칼럼 분류별로 보기">
      <p class="tabs-title">분류별로 보기</p>
      <div class="ep-tab-row">
        <a class="ep-tab is-active" href="#cat-hyeonan" data-cat-tab="hyeonan" aria-current="true">
          <span class="tab-no">현안</span>
          <span class="tab-name">미추홀 도시개발 4편 연작</span>
        </a>
        <a class="ep-tab" href="#cat-culture" data-cat-tab="culture">
          <span class="tab-no">문화예술</span>
          <span class="tab-name">문화예술진흥법 &middot; 인천뮤지엄파크</span>
        </a>
      </div>
    </nav>

    <div class="cat-panel is-active" id="cat-hyeonan" data-cat-panel="hyeonan">
      <div class="col-series-head">
        <p class="label">SERIES &middot; 미추홀구 현안 연작 4편</p>
        <h2 class="col-series-title">미추홀은 개발되고 있는데, 주민의 삶도 나아지고 있을까?</h2>
        <p class="col-series-dek">원도심과 신도심, 도시개발의 혜택은 누구에게 돌아가는가?</p>
      </div>
{chr(10).join(cols)}
    </div>

    <div class="cat-panel" id="cat-culture" data-cat-panel="culture">
{chr(10).join(cult)}
    </div>"""


# --------------------------------------------------------------------------
# 역사 연재 — 여순 10·19, 기억과 기록 제5~8편
# --------------------------------------------------------------------------
_FN = re.compile(r"\[(\d{1,2})\]")
_MK = re.compile(r"\((?:해석|증언|미확인)(?::[^)]*)?\)")
_URL = re.compile(r"https?://[^\s,<]+")


def _inline(text: str, fn: bool = True, url_label: str = None) -> str:
    """원고 문장은 그대로 두고 표시만 입힌다 (build.py 와 같은 규칙)."""
    t = htmllib.escape(text, quote=False)
    if fn:
        t = _FN.sub(r'<sup class="fn">[\1]</sup>', t)
    t = _MK.sub(lambda m: f'<span class="mk">{m.group(0)}</span>', t)
    t = _BOLD.sub(r"<strong>\1</strong>", t)

    def _a(m):
        url = m.group(0)
        shown = url_label or url
        title = f' title="{url}"' if shown != url else ""
        return f'<a href="{url}" target="_blank" rel="noopener"{title}>{shown}</a>'

    return _URL.sub(_a, t)


def _linked(text: str, pairs: list) -> str:
    urls = {}
    for label, url in pairs:
        urls.setdefault(label, url)
    pattern = re.compile("|".join(re.escape(k) for k in sorted(urls, key=len, reverse=True)))
    out, pos = [], 0
    for m in pattern.finditer(text):
        out.append(_inline(text[pos:m.start()], fn=False))
        url = htmllib.escape(urls[m.group(0)], quote=True)
        out.append(f'<a href="{url}" target="_blank" rel="noopener">{htmllib.escape(m.group(0))}</a>')
        pos = m.end()
    out.append(_inline(text[pos:], fn=False))
    return "".join(out)


def _tbl(key: str) -> str:
    t = Y.TABLES[key]
    widths = t.get("widths") or []
    cols = "".join(f'<col style="width:{w}">' for w in widths)
    head = "".join(f'<th scope="col">{_inline(h)}</th>' for h in t["head"])
    labels = t.get("url_labels") or {}
    cell_links = t.get("cell_links") or {}
    first_is_no = t["head"][0] == "번호"
    rows = []
    for r, row in enumerate(t["rows"]):
        cells = []
        for i, c in enumerate(row):
            first = i == 0 and key.endswith("sources")
            cls = ' class="num"' if first else ""
            label = labels.get((r, i))
            pairs = cell_links.get((r, i))
            if pairs:
                inner = _linked(c, pairs)
            else:
                inner = _inline(c, fn=not (i == 0 and first_is_no), url_label=label)
            cells.append(f"<td{cls}>{inner}</td>")
        rows.append("            <tr>" + "".join(cells) + "</tr>")
    return (
        f'      <div class="tbl-wrap">\n'
        f'        <table class="tbl tbl--{key}">\n'
        f"          <colgroup>{cols}</colgroup>\n"
        f"          <thead><tr>{head}</tr></thead>\n"
        f"          <tbody>\n" + "\n".join(rows) + "\n          </tbody>\n"
        f"        </table>\n"
        f"      </div>"
    )


def _figures(fig: dict, ep_no: int) -> str:
    items = []
    for it in fig["items"]:
        cap = f'[{it["name"]}] ' + it.get("credit", "")
        items.append(
            f'        <figure class="ep-fig">\n'
            f'          <a href="{it["src"]}" data-gallery="ep{ep_no}" data-src="{it["src"]}">'
            f'<img src="{it["src"]}" alt="{esc(it["name"])}" '
            f'width="{it["w"]}" height="{it["h"]}" loading="lazy"></a>\n'
            f'          <figcaption>{_inline(cap)}</figcaption>\n'
            f'        </figure>'
        )
    return (
        f'      <div class="ep-figs">\n'
        f'        <p class="fig-label">{_inline(fig["label"].replace("**", ""))}</p>\n'
        f'        <div class="fig-grid">\n' + "\n".join(items) + "\n        </div>\n"
        f'        <p class="fig-credit">{_inline(fig["credit"])}</p>\n'
        f'      </div>'
    )


def _blocks(blocks: list, ep_no: int) -> str:
    out = []
    for b in blocks:
        kind = b[0]
        if kind == "h2":
            out.append(f'      <h2 class="ep-h2">{_inline(b[1])}</h2>')
        elif kind == "h3":
            out.append(f'      <h3 class="ep-h3">{_inline(b[1])}</h3>')
        elif kind == "p":
            out.append(f'      <p>{_inline(b[1])}</p>')
        elif kind == "plink":
            out.append(f'      <p>{_linked(b[1], b[2])}</p>')
        elif kind == "callout":
            out.append(
                f'      <aside class="callout" role="note">\n'
                f'        <p class="callout-title">{_inline(b[1], fn=False)}</p>\n'
                f'        <p class="callout-body">{_inline(b[2], fn=False)}</p>\n'
                f"      </aside>"
            )
        elif kind == "ul":
            items = "\n".join(f"        <li>{_inline(x)}</li>" for x in b[1])
            out.append("      <ul>\n" + items + "\n      </ul>")
        elif kind == "figure":
            out.append(_figures(b[1], ep_no))
        elif kind == "table":
            out.append(_tbl(b[1]))
        else:
            raise ValueError(f"알 수 없는 블록: {kind}")
    return "\n".join(out)


def history_body() -> str:
    eps = Y.EPISODES
    total = Y.SERIES["total"]
    latest = max(e["num"] for e in eps)

    tab_rows = []
    for i, e in enumerate(eps):
        on = i == 0
        cls = "ep-tab is-active" if on else "ep-tab"
        cur = ' aria-current="true"' if on else ""
        tab_rows.append(
            f'        <a class="{cls}" href="#ep{e["num"]}" data-ep-tab="{e["num"]}"{cur}>\n'
            f'          <span class="tab-no">제{e["num"]}편</span>\n'
            f'          <span class="tab-name">{_inline(e["list_title"])}</span>\n'
            f"        </a>"
        )

    arts = []
    for i, e in enumerate(eps):
        blocks = list(e["blocks"])
        summary_html = ""
        if len(blocks) >= 2 and blocks[0] == ("h2", "한눈에 보기") and blocks[1][0] == "ul":
            items = "\n".join(f"        <li>{_inline(x)}</li>" for x in blocks[1][1])
            summary_html = (
                '      <div class="article-body longform ep-summary">\n'
                '        <h2 class="ep-h2">한눈에 보기</h2>\n'
                f"      <ul>\n{items}\n      </ul>\n"
                "      </div>\n"
            )
            blocks = blocks[2:]

        read = "\n".join(f"          <li>{_inline(x)}</li>" for x in e["readbox"][1:])
        noti = e.get("readnotice")
        readnotice = ""
        if noti:
            readnotice = (
                f'      <aside class="callout callout--read" role="note">\n'
                f'        <p class="callout-title">{_inline(noti["label"], fn=False)}</p>\n'
                f'        <p class="callout-body">{_inline(noti["text"], fn=False)}</p>\n'
                f"      </aside>\n"
            )
        steps = []
        if i > 0:
            p = eps[i - 1]
            steps.append(
                f'        <a class="ep-step ep-step--prev" href="#ep{p["num"]}" data-ep-go="{p["num"]}">\n'
                f'          <span class="step-k">&larr; 이전 편</span>\n'
                f'          <span class="step-t">제{p["num"]}편. {_inline(p["list_title"])}</span>\n'
                f"        </a>"
            )
        if i + 1 < len(eps):
            nx = eps[i + 1]
            steps.append(
                f'        <a class="ep-step ep-step--next" href="#ep{nx["num"]}" data-ep-go="{nx["num"]}">\n'
                f'          <span class="step-k">다음 편 &rarr;</span>\n'
                f'          <span class="step-t">제{nx["num"]}편. {_inline(nx["list_title"])}</span>\n'
                f"        </a>"
            )
        step_nav = ""
        if steps:
            step_nav = (
                '      <nav class="ep-next" aria-label="다른 편으로">\n'
                + "\n".join(steps) + "\n      </nav>\n"
            )
        on = " is-active" if i == 0 else ""
        arts.append(
            f'    <article class="episode{on}" id="ep{e["num"]}">\n'
            f'      <header class="ep-head">\n'
            f'        <h2 class="ep-title">{_inline(e["title"])}</h2>\n'
            f'        <p class="ep-meta">{_inline(e["meta"])}</p>\n'
            f"      </header>\n"
            f'      <p class="standfirst">{_inline(e["standfirst"])}</p>\n'
            + summary_html
            + f'      <div class="readbox">\n'
            f'        <p class="readbox-title">{_inline(e["readbox"][0])}</p>\n'
            f"        <ul>\n{read}\n        </ul>\n"
            f"      </div>\n"
            + readnotice
            + f'      <div class="article-body longform">\n'
            + _blocks(blocks, e["num"]) + "\n"
            f"      </div>\n"
            f'      <p class="ep-colophon">{_inline(e["colophon"])}</p>\n'
            + step_nav
            + f"    </article>"
        )

    return (
        f'    <div class="page-head series-head">\n'
        f'      <p class="label">{Y.SERIES["label"]}</p>\n'
        f'      <h1>{Y.SERIES["title"]}</h1>\n'
        f'      <p class="lead">{Y.SERIES["lead"]}</p>\n'
        f'      <p class="series-count">제{latest}편 / 전 {total}편 예정</p>\n'
        f"    </div>\n\n"
        f'    <nav class="ep-tabs" aria-label="회차별로 보기">\n'
        f'      <p class="tabs-title">회차별로 보기</p>\n'
        f'      <div class="ep-tab-row">\n' + "\n".join(tab_rows) + "\n      </div>\n"
        f"    </nav>\n\n"
        + "\n\n".join(arts)
    )


# --------------------------------------------------------------------------
# 연대 & 나눔 · 목소리 — 창간호 검증 본문 그대로 (공용 이미지만 ../assets/ 로)
# --------------------------------------------------------------------------
def solidarity_body() -> str:
    return v1.SOLIDARITY_BODY.replace('src="assets/img/', 'src="../assets/img/')


def voice_body() -> str:
    return v1.VOICE_BODY


# --------------------------------------------------------------------------
# 우리의 활동 · 포토 갤러리
# --------------------------------------------------------------------------
def activities_body() -> str:
    cards = "\n".join(
        f"""        <figure class="act-card">
          <button type="button" data-lightbox data-gallery="act">
            <img src="{p['img']}" alt="{esc(p['alt'])}" width="{p['w']}" height="{p['h']}" loading="lazy">
          </button>
          <figcaption class="act-cap">{esc(p['cap'])}</figcaption>
        </figure>"""
        for p in C.ACT_PHOTOS
    )
    return f"""    <div class="page-head">
      <p class="label">OUR ACTIVITIES &middot; 1월호</p>
      <h1>우리의 활동</h1>
      <p class="lead">당원 활동사진을 모았습니다. 카드뉴스와 칼럼은 정책 &amp; 칼럼 지면에서 봅니다.</p>
    </div>

    <section class="section" aria-labelledby="act-photos">
      <div class="sec-head">
        <div>
          <p class="label">PHOTO &middot; 2026. 12. 26.</p>
          <h2 class="sec-title" id="act-photos">12월 인천광역시당 송년모임</h2>
        </div>
      </div>
      <div class="act-grid act-grid--pair">
{cards}
      </div>
      <p class="act-note">2026년 12월 26일(토) 인천광역시당 송년모임 「빛나는 이름, 나는 당원이다」 &mdash; 인천시당 당사</p>
    </section>

    <section class="section" aria-label="정책 칼럼 안내">
      <a class="row" href="policy.html">
        <figure class="thumb"><img src="assets/img/cards/card-cc-01.webp" alt="현안 연작 1편 복합문화커뮤니티 카드뉴스 표지" loading="lazy"></figure>
        <div class="row-body">
          <p class="label">CARD NEWS &middot; 현안 &middot; 문화예술</p>
          <h3 class="row-title">카드뉴스와 칼럼은 ‘정책 &amp; 칼럼’에 모았습니다</h3>
          <p class="row-go">정책 &amp; 칼럼으로 &rarr;</p>
        </div>
      </a>
    </section>

    <section class="section" aria-labelledby="next-meeting">
      <div class="sec-head">
        <div>
          <p class="label">NEXT MEETING</p>
          <h2 class="sec-title" id="next-meeting">다음 모임</h2>
        </div>
      </div>
      <div class="event">
        <p class="label">{esc(C.UPCOMING['label'])}</p>
        <h2>{esc(C.UPCOMING['title'])}</h2>
        <dl>
          <dt>일시</dt><dd>{esc(dict(C.UPCOMING['dl'])['일시'])}</dd>
          <dt>장소</dt><dd>{esc(dict(C.UPCOMING['dl'])['장소'])}</dd>
        </dl>
        <div class="event-links">
          <a href="news.html#upcoming">일정 자세히 보기 &rarr;</a>
        </div>
      </div>
    </section>"""


def gallery_body() -> str:
    g = C.COVER
    return f"""    <div class="page-head">
      <p class="label">PHOTO GALLERY</p>
      <h1>포토 갤러리</h1>
      <p class="lead">발행인 강화영이 직접 찍은 이달의 사진과 한 줄 생각을 모읍니다.</p>
    </div>

    <section class="section" aria-labelledby="this-month">
      <div class="sec-head">
        <div>
          <p class="label">THIS MONTH</p>
          <h2 class="sec-title" id="this-month">이달의 사진</h2>
        </div>
      </div>
      <div class="gallery-single">
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="{g['img']}" width="{g['w']}" height="{g['h']}" alt="{esc(g['alt'])}">
          </button>
        </figure>
      </div>
    </section>

    <section class="section" aria-labelledby="one-line">
      <div class="sec-head">
        <div>
          <p class="label">ONE LINE</p>
          <h2 class="sec-title" id="one-line">한 줄 생각</h2>
        </div>
      </div>
      <div class="note-box">
        <h2>{esc(g['title'])}</h2>
        <p>{esc(g['quote'])}</p>
        <p class="wish">{esc(g['note'])}</p>
      </div>
    </section>"""


# --------------------------------------------------------------------------
# 빌드 및 자체 점검
# --------------------------------------------------------------------------
PAGES = [
    ("index.html", "월간 미추 — VOL. 02 · JANUARY 2027",
     "월간 미추 1월호(Vol.02). 이달의 사진과 한 줄 생각, 이달의 지면을 한눈에 봅니다.", index_body, "index.html"),
    ("news.html", "이슈 & 뉴스 — 월간 미추 VOL. 02",
     "문학경기장 복합돔 최종 후보지 선정, 강화영 위원장 언론보도·칼럼, 중앙당 공식 웹자보, 1월 23일 조국 원장 초청 강연·타운홀 미팅.",
     news_body, "news.html"),
    ("policy.html", "정책 & 칼럼 — 월간 미추 VOL. 02",
     "미추홀 도시개발 현안 연작 4편과 문화예술 칼럼 2편, 카드뉴스.", policy_body, "policy.html"),
    ("history.html", "여순 10·19, 기억과 기록 — 월간 미추 VOL. 02",
     "여순 10·19 심층 연재 제5~8편 — 확인된 자료로 다시 읽는 기록.", history_body, "history.html"),
    ("solidarity.html", "연대 & 나눔 — 월간 미추 VOL. 02",
     "자립청년, 보편복지, 가톨릭재단 순수 후원 연계를 소개하는 지면입니다.", solidarity_body, "solidarity.html"),
    ("activities.html", "우리의 활동 — 월간 미추 VOL. 02",
     "12월 26일 인천광역시당 송년모임 사진과 다음 모임 안내.", activities_body, "activities.html"),
    ("gallery.html", "포토 갤러리 — 월간 미추 VOL. 02",
     "발행인이 찍은 이달의 사진과 한 줄 생각 아카이브.", gallery_body, "gallery.html"),
    ("voice.html", "목소리 — 월간 미추 VOL. 02",
     "주민 제보·민원·제안을 듣는 창구 안내.", voice_body, "voice.html"),
]


def build() -> None:
    for fn, title, desc, body_fn, active in PAGES:
        page(fn, title, desc, body_fn(), active)


def verify() -> bool:
    ok = True
    files = [fn for fn, *_ in PAGES]
    htmls = {fn: (OUT_DIR / fn).read_text(encoding="utf-8") for fn in files}

    def fail(msg):
        nonlocal ok
        ok = False
        print("  ✗", msg)

    # 1. 모든 HTML head 에 noindex, nofollow
    for fn, h in htmls.items():
        head = h.split("</head>")[0]
        if '<meta name="robots" content="noindex, nofollow">' not in head:
            fail(f"{fn}: noindex 없음")
        if "cloudflareinsights" in h or "data-cf-beacon" in h:
            fail(f"{fn}: Cloudflare 비콘 있음")
        if "review.js" in h or "script.google.com" in h:
            fail(f"{fn}: 한줄리뷰 스크립트 있음")
        if "rss.xml" in h:
            fail(f"{fn}: RSS 링크 있음")
        for bad in ("preview-vol02", ):  # 자기 자신 외에 노출하지 않는다
            pass
    # 2. 네이버폼 사전 설문 링크 금지
    for fn, h in htmls.items():
        if "5SK3RZVA" in h or "naver.me/5SK" in h:
            fail(f"{fn}: 네이버폼 5SK3RZVA 링크 있음")
    # 3. 제9편 미포함
    hist = htmls["history.html"]
    if 'id="ep9"' in hist or 'data-ep-tab="9"' in hist or 'data-ep-go="9"' in hist:
        fail("history.html 에 제9편이 있음")
    if "확산과 진압" in hist and "다음 편은 확산과 진압" not in hist:
        fail("history.html 에 제9편 제목이 있음")
    # 4. 칼럼 URL 0건 (policy 본문)
    pol = htmls["policy.html"].split("<main", 1)[1].split("</main>")[0]
    urls = re.findall(r"https?://[^\s\"'<>]+", pol)
    if urls:
        fail(f"policy.html 에 URL {len(urls)}건: {urls[:3]}")
    # 5. 내부 이미지·링크 파일 존재
    for fn, h in htmls.items():
        for attr, val in re.findall(r'(src|href)="([^"#][^"]*)"', h):
            if val.startswith(("http://", "https://", "mailto:", "data:")):
                continue
            path = val.split("?")[0].split("#")[0]
            if not path:
                continue
            if path.startswith("../assets/"):
                target = ROOT / path[3:]
            elif path.startswith("../vol.01"):
                target = ROOT / "vol.01" / "index.html"
            else:
                target = OUT_DIR / path
            if not target.exists():
                fail(f"{fn}: 없는 {attr} {val}")
        for val in re.findall(r"data-src=\"([^\"]+)\"", h):
            if not val.startswith("http") and not (OUT_DIR / val).exists():
                fail(f"{fn}: 없는 data-src {val}")
        # 이미지 width/height 속성 존재 확인(레이아웃 흔들림 방지)
    # 6. 외부 img(남의 자원) 없는지
    for fn, h in htmls.items():
        for src in re.findall(r'<img[^>]+src="([^"]+)"', h):
            if src.startswith("http"):
                fail(f"{fn}: 외부 이미지 {src}")
    # 7. '준비 중'·'TODO'·'임시'·'테스트용' 같은 내부 문구
    for fn, h in htmls.items():
        body = h.split("<main", 1)[1].split("</main>")[0]
        for bad in ("TODO", "테스트용", "발행인이 직접 만든", "준비 중"):
            if bad in body:
                fail(f"{fn}: 금지 문구 {bad!r}")
    print("검증:", "통과" if ok else "실패")
    return ok


if __name__ == "__main__":
    build()
    print("built:", ", ".join(fn for fn, *_ in PAGES))
    raise SystemExit(0 if verify() else 1)
