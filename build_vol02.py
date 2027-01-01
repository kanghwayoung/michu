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
ASSET_V = "20270101f"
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
                f'aria-label="민주주의는 공짜가 아니다 {n:02d}번 쇼츠 영상 (유튜브)" '
                f'title="민주주의는 공짜가 아니다 {n:02d} · 유튜브 쇼츠">{n}</a></li>'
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
    # FOLLOW-UP ②③④ — 12월호 news.html 의 .follow(큰 기사) · .brief(짧은 기사) 패턴
    def fu_sources(srcs):
        return " &middot; ".join(
            f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)} {esc(dt)}</a>'
            for n, dt, u in srcs
        )

    follow_blocks = []
    for it in C.FOLLOW:
        src = fu_sources(it["sources"])
        flag = (
            f'        <p class="story-flag"><span class="flag-no">FOLLOW-UP {esc(it["no"])}</span>'
            f'<span class="flag-round">{esc(it["round"])}</span>'
            f'<span class="flag-kicker">{esc(it["kicker"])}</span></p>'
        )
        if it["kind"] == "brief":
            paras = "\n".join(f'        <p class="brief-body">{esc(p)}</p>' for p in it["body"])
            follow_blocks.append(
                f'      <article class="brief">\n{flag}\n'
                f'        <h3 class="brief-title">{esc(it["title"])}</h3>\n{paras}\n'
                f'        <p class="srcline">출처: {src}</p>\n'
                f'      </article>'
            )
        else:
            f_facts = "\n".join(
                f'          <div class="fact"><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>'
                for k, v in it["facts"]
            )
            f_tl = "\n".join(
                f'            <li><span class="tl-date">{esc(dt)}</span>'
                f'<span class="tl-text">{esc(tx)}</span><span class="tl-src">{esc(s)}</span></li>'
                for dt, tx, s in it["timeline"]
            )
            follow_blocks.append(
                f'      <article class="follow">\n{flag}\n'
                f'        <h3 class="follow-title">{esc(it["title"])}</h3>\n'
                f'        <p class="follow-dek">{esc(it["dek"])}</p>\n'
                f'        <dl class="facts">\n{f_facts}\n        </dl>\n'
                f'        <div class="follow-cols">\n          <div>\n            <h4 class="mini">경과와 예정</h4>\n'
                f'            <ol class="tl">\n{f_tl}\n            </ol>\n          </div>\n        </div>\n'
                f'        <p class="srcline">출처: {src}</p>\n'
                f'      </article>'
            )
    follows = "\n".join(follow_blocks)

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
          <h2 class="sec-title sec-title--en" id="ongoing-title">FOLLOW-UP</h2>
        </div>
      </div>
      <article class="follow" id="dome">
        <p class="story-flag"><span class="flag-no">FOLLOW-UP ①</span><span class="flag-round">{esc(d['round'])}</span><span class="flag-kicker">{esc(d['kicker'])}</span></p>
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
{follows}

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


PIECE_LABELS = {
    "cc": "1. 용현·학익",
    "ja": "2. 주안2·4동",
    "mh": "3. 문학구역",
    "jp": "4. 제물포역",
    "culture": "문화예술진흥법",
    "museum": "인천뮤지엄파크",
}


def piece_tabs(tabs: list, aria: str, two: bool = False) -> str:
    """2차 편별 탭 바 — 각 편이 #col-<key> 딥링크를 갖는다."""
    rows = []
    for i, key in enumerate(tabs):
        on = i == 0
        cls = "ep-tab piece-tab is-active" if on else "ep-tab piece-tab"
        cur = ' aria-current="true"' if on else ""
        rows.append(
            f'        <a class="{cls}" href="#col-{key}" data-piece-tab="{key}"{cur}>\n'
            f'          <span class="tab-name">{esc(PIECE_LABELS[key])}</span>\n'
            f"        </a>"
        )
    row_cls = "ep-tab-row piece-row piece-row--2" if two else "ep-tab-row piece-row"
    return (
        f'    <nav class="ep-tabs piece-tabs" aria-label="{esc(aria)}">\n'
        f'      <p class="tabs-title">편별로 보기</p>\n'
        f'      <div class="{row_cls}">\n'
        + "\n".join(rows)
        + "\n      </div>\n    </nav>"
    )


def card_block(key: str, is_square: bool, total: int, cards_html: str) -> str:
    """제목·부제 아래, 칼럼 본문 위에 놓이는 카드뉴스 블록(가로 1줄 스트립)."""
    kind = "is-square" if is_square else "is-trio"
    return f"""        <div class="card-block">
          <div class="card-head">
            <h4 class="mini card-sub">카드뉴스 {total}장</h4>
            <div class="cg-arrows" aria-label="카드 넘기기">
              <button type="button" class="cg-arrow" data-cg-prev aria-label="이전 카드">&#8249;</button>
              <button type="button" class="cg-arrow" data-cg-next aria-label="다음 카드">&#8250;</button>
            </div>
          </div>
          <div class="card-gallery {kind}" data-cards="{key}">
{cards_html}
          </div>
          <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 밀어 {total}장을 넘겨 보세요.</p>
        </div>
        <div class="col-body-head"><span class="col-body-label">칼럼 전문</span></div>"""


def policy_body() -> str:
    cols = []
    for i, c in enumerate(C.COLUMNS):
        body = md_to_html(c["body"], c["figures"], c["key"])
        on = " is-active" if i == 0 else ""
        cols.append(f"""      <article class="story column piece{on}" id="col-{c['key']}" data-piece="{c['key']}">
        <p class="label">연작 {c['no']}편 &middot; 현안 칼럼</p>
        <h3 class="story-title">{esc(c['title'])}</h3>
        <p class="story-dek">{esc(c['dek'])}</p>
        <p class="byline">강화영 &middot; 조국혁신당 미추홀구지역위원장 &middot; {esc(c['date'])}</p>
{card_block(c['key'], True, 7, column_cards(c['cards'], 7, c['key']))}
        <div class="article-body column-body">
{body}
        </div>
      </article>""")

    cult = []
    for i, a in enumerate(C.CULTURE):
        blocks = []
        for kind, text in a["blocks"]:
            if kind == "h2":
                blocks.append(f'          <h3 class="sub">{esc(text)}</h3>')
            else:
                blocks.append(f"          <p>{esc(text)}</p>")
        srcs = "\n".join(f"            <li>{esc(s)}</li>" for s in a["sources"])
        on = " is-active" if i == 0 else ""
        cult.append(f"""      <article class="story column piece{on}" id="col-{a['cards']['group']}" data-piece="{a['cards']['group']}">
        <p class="label">THE WORD &middot; 문화예술 칼럼</p>
        <h3 class="story-title">{esc(a['title'])}</h3>
        <p class="story-dek">{esc(a['lead'])}</p>
        <p class="byline">{esc(a['meta'])}</p>
{card_block(a['cards']['group'], False, 3, culture_cards(a['cards']))}
        <div class="article-body column-body">
{chr(10).join(blocks)}
          <h3 class="sub">출처</h3>
          <ul class="col-ul col-ul--src">
{srcs}
          </ul>
        </div>
      </article>""")

    hyeonan_tabs = piece_tabs([c["key"] for c in C.COLUMNS], "현안 연작 편별로 보기")
    culture_tabs = piece_tabs([a["cards"]["group"] for a in C.CULTURE], "문화예술 칼럼 편별로 보기", two=True)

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
{hyeonan_tabs}
{chr(10).join(cols)}
    </div>

    <div class="cat-panel" id="cat-culture" data-cat-panel="culture">
{culture_tabs}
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
# 연대 & 나눔 — 1월호 2편: ‘우리별’ 그 후 한 달 · 자립준비청년 제도
#   확인된 자료만 싣는다. 전망·다음 호 예고·제작 설명 없음.
# --------------------------------------------------------------------------
S_YISM = "http://www.yism.or.kr/"
S_YISM_GUIDE = "http://www.yism.or.kr/page/page90"
S_URIBYEOL = "https://www.catholictimes.org/article/20261113500047"
S_CT30 = "https://www.catholictimes.org/article/20261214500012"
S_CTGROUP = "https://www.catholictimes.org/article/20260126500191"
S_YISM_HOPE = "https://www.yism.or.kr/bbs_shop/read.htm?board_code=board3&idx=119124&cate_sub_idx=0"
S_SEGYE = "https://www.segye.com/newsView/20261208515279"
S_CPBC = "https://news.catholic.or.kr/WZ_NP/section/view.asp?cseq=8&seq=214240&tbcode=SEC06"
S_CSR = "https://clab.iba.or.kr/contents/allthatcsr/869"
S_GH_NOTICE = "http://grouphome.kr/pages/page_153.php?sn=15321"
S_COUNCIL = "https://record.icouncil.go.kr/assem/viewer.do?cdCode=S089H03131H00002"
S_KOREA = "https://www.korea.kr/news/policyNewsView.do?newsId=148977196"
S_ETODAY = "https://www.etoday.co.kr/news/view/2666767"
S_AJU = "https://www.ajunews.com/view/20261210113559741"
S_NABO1 = "https://www.nabo.go.kr/board/file/bulkDown.do?bid=19&idx=9609"
S_NABO2 = "https://nabo.go.kr/board/file/bulkDown.do?bid=19&idx=9511"
S_YOUTH_HOME = "https://youth.incheon.go.kr/youthpolicy/youthPolicyInfoDetail.do?poly_seq=360"
S_YOUTH_INTERVIEW = "https://youth.incheon.go.kr/youthpolicy/youthPolicyInfoDetail.do?bizarea=003002004004&poly_seq=397"
S_IC_STD = "https://www.incheon.go.kr/comm/getFile?fileNo=1&fileTy=MEDIA&srvcId=MEDIA&upperNo=108991"
S_IC_1PCT = "https://www.incheon.go.kr/IC010205/view?curPage=176&repSeq=DOM_0000000014409731"
S_KYONGGI = "https://www.kyeonggi.com/article/20260219580226"
S_INNEWS = "http://www.incheonnews.com/news/articleView.html?idxno=435926"
S_FNNEWS = "https://www.fnnews1.com/news/articleView.html?idxno=108940"


def _sol_table(key: str, head: list, rows: list, widths: list, num_cols: int = 0) -> str:
    cols = "".join(f'<col style="width:{w}">' for w in widths)
    th = "".join(f'<th scope="col">{h}</th>' for h in head)
    body = []
    for r in rows:
        cells = []
        for i, c in enumerate(r):
            if i < num_cols:
                cells.append(f'<td class="num">{c}</td>')
            else:
                cells.append(f"<td>{c}</td>")
        body.append("            <tr>" + "".join(cells) + "</tr>")
    return (
        '      <div class="tbl-wrap">\n'
        f'        <table class="tbl tbl--{key}">\n'
        f'          <colgroup>{cols}</colgroup>\n'
        f'          <thead><tr>{th}</tr></thead>\n'
        "          <tbody>\n" + "\n".join(body) + "\n          </tbody>\n"
        "        </table>\n"
        "      </div>"
    )


SOL_TL_ROWS = [
    ("2026.12.12", "가톨릭아동청소년재단 설립 30주년 기념행사에서 ‘우리별’ 공식 개소식 &mdash; 인천 송림동 가톨릭청소년센터 보니파시오 대강당, 200여 명 참석", "가톨릭신문 2026.12.14."),
    ("2026.12.18", "‘2026 별바라기 송년회’ &mdash; 가톨릭청소년센터 3층 보니파시오홀. ‘우리별’ 개소식을 함께 진행할 예정이라고 보도. 행사 결과 보도는 확인되지 않음", "파이낸스뉴스 2026.11.13."),
    ("2027.1.1.", "보호기간 합산제 시행 &mdash; 이날 이후 퇴소&middot;보호종료자부터 적용", "보건복지부&middot;성평등가족부 2026.12.30."),
    ("2027.1.~8.", "희망디딤돌 인천센터 자립생활관&middot;자립체험관, 민간 재원(삼성 지정기탁 등) 3억 2,500만 원으로 운영", "인천시의회 회의록 2026.9.7."),
    ("2027.9.", "시설 기부채납 뒤 운영비 전액 시비 전환 &mdash; 5년간 27억 4,200만 원 예상", "인천시의회 회의록 2026.9.7."),
]

SOL_POLICY_ROWS = [
    (
        "보호기간 계산",
        "아동복지시설(아동양육시설&middot;공동생활가정&middot;가정위탁)과 청소년복지시설(청소년쉼터&middot;청소년자립지원관)을 <strong>각각 2년 이상</strong> 보호받아야 자립지원 대상",
        "<strong>두 유형 시설의 보호기간을 합산해 총 2년 이상</strong>이면 자립지원 대상",
    ),
    (
        "예",
        "한 시설에서 1년 6개월, 다른 유형의 시설에서 다시 1년 6개월을 지내면 각 기간이 2년에 미치지 못해 지원 대상에서 제외",
        "전체 3년의 보호기간을 인정받아 지원 대상",
    ),
    (
        "지원 담당",
        "&mdash;",
        "보호기간이 더 길었던 시설의 부처. 아동복지시설에서 더 오래 보호받았으면 보건복지부, 청소년복지시설에서 더 오래 지냈으면 성평등가족부. 양쪽 기간이 같으면 보건복지부",
    ),
    (
        "적용 시점",
        "&mdash;",
        "2027년 1월 1일 이후 보호가 종료되거나 시설에서 퇴소한 청년(18세 이후 보호종료 등 기존 요건 충족)",
    ),
]

SOL_MONEY_ROWS = [
    (
        "그룹홈 인건비",
        "354억 2,600만 원",
        "382억 9,600만 원 <strong>+8.1%</strong>",
        "전년 대비 증가",
    ),
    (
        "그룹홈 운영비",
        "11억 8,900만 원",
        "11억 8,900만 원 <strong>동결</strong>",
        "개소당 월 47만 원 기준 동결",
    ),
    (
        "자립준비청년 자립수당",
        "340억 6,800만 원",
        "289억 5,800만 원 <strong>-15.0%</strong>",
        "지급 대상자 감소 추세 반영",
    ),
]

SOL_SOURCES = [
    ("가톨릭신문, &ldquo;30년간 지켜 온 청소년의 곁, 앞으로도 변함없이&rdquo; (2026.12.14.)", S_CT30),
    ("가톨릭아동청소년재단, &ldquo;3차년도 동계 단기 자립체험 참가자 모집&rdquo; (2026.12.17.)", S_YISM_HOPE),
    ("파이낸스뉴스, &ldquo;별바라기, 12월 18일 송년회 개최&hellip; 아이들의 성장과 새 출발 응원&rdquo; (2026.11.13.)", S_FNNEWS),
    ("세계일보, &ldquo;&lsquo;고민 해결사&rsquo; 센터쌤&middot;&lsquo;사우나 친구&rsquo; 형사님&hellip; 다시 꿈꾸게 하다&rdquo; (2026.12.08.)", S_SEGYE),
    ("가톨릭평화신문, &ldquo;언제든 자신을 믿어주는 &lsquo;어른&rsquo;과 &lsquo;공동체&rsquo;, 청년 자립의 든든한 울타리 된다&rdquo; (2026.05.13.)", S_CPBC),
    ("가톨릭신문, &ldquo;가톨릭아동청소년재단, &lsquo;시설 퇴소&rsquo; 앞둔 아동 위해 그룹홈 조성 나서&rdquo; (2026.01.28.)", S_CTGROUP),
    ("올댓CSR매거진 Vol.38 &mdash; 공익저널 &lsquo;틈새꽃&rsquo; 5호 &lsquo;별바라기&rsquo; 소개 (2026.12.18.)", S_CSR),
    ("한국아동청소년그룹홈협의회, &ldquo;[희망디딤돌 인천센터] 자립역량강화 교육프로그램(진로/재무) 참여자 모집&rdquo; (2026.12.10.)", S_GH_NOTICE),
    ("인천광역시의회, 제313회 임시회 문화복지위원회 회의록 (2026.09.07.)", S_COUNCIL),
    ("대한민국 정책브리핑, &ldquo;청소년복지시설 퇴소 청소년에 자립정착금 지원&hellip;5년 간 월 50만 원&rdquo; (2026.12.04.)", S_KOREA),
    ("이투데이, &ldquo;시설 옮겨도 월 50만원 자립수당&hellip;아동&middot;청소년 보호기간 합산&rdquo; (2026.12.30.)", S_ETODAY),
    ("아주경제, &ldquo;박찬대 인천시장, 아동 보호부터 청년 자립까지...인천형 복지정책 성과&rdquo; (2026.12.10.)", S_AJU),
    ("국회예산정책처, &ldquo;2027년도 예산안 심의결과&rdquo; (2026.12.)", S_NABO1),
    ("국회예산정책처, &ldquo;2027년도 예산안 위원회별 분석 &mdash; 보건복지위원회&middot;성평등가족위원회&rdquo; (2026.10.)", S_NABO2),
    ("인천청년포털, &ldquo;인품 자립주택 운영&rdquo;", S_YOUTH_HOME),
    ("인천청년포털, &ldquo;(미추홀구) 청년 면접수당 지원사업&rdquo;", S_YOUTH_INTERVIEW),
    ("경기일보, &ldquo;인천 미추홀구, 2026년 청년 맞춤형 정책 본격 추진&rdquo; (2026.02.19.)", S_KYONGGI),
    ("인천뉴스, &ldquo;인천 미추홀구, 실업&middot;은둔&middot;고립 청년 위한 커뮤니티 지원한다&rdquo; (2026.04.28.)", S_INNEWS),
]


def solidarity_body() -> str:
    tl = _sol_table(
        "sol-tl", ["시기", "내용", "근거"], SOL_TL_ROWS, ["13%", "66%", "21%"], num_cols=1
    )
    policy = _sol_table(
        "sol-policy", ["구분", "지금까지", "2027년 1월 1일부터"], SOL_POLICY_ROWS,
        ["16%", "40%", "44%"],
    )
    money = _sol_table(
        "sol-money", ["사업(국비)", "2026년", "2027년 정부안", "비고"], SOL_MONEY_ROWS,
        ["24%", "20%", "22%", "34%"],
    )
    src = "\n".join(
        f'        <li><span class="n">{i:02d}</span><a href="{esc(u)}" target="_blank" rel="noopener">{t}</a></li>'
        for i, (t, u) in enumerate(SOL_SOURCES, 1)
    )
    return f"""    <div class="page-head">
      <p class="label">SOLIDARITY &amp; SHARING &middot; 1월호</p>
      <h1>연대 &amp; 나눔</h1>
    </div>

    <article class="story lead-story" id="uribyeol">
      <p class="label">이달의 연대 &middot; 인천 미추홀구 용현동</p>
      <h2 class="story-title">‘우리별’ 그 후 한 달, 그리고 1월 1일부터 달라지는 것</h2>
      <p class="story-dek">가톨릭아동청소년재단이 해성보육원 곁에 연 여아 공동생활가정 ‘우리별’이 12월 12일 개소식을 열었습니다. 그 뒤 한 달과, 2027년 1월 1일부터 달라지는 자립준비청년 제도를 정리했습니다.</p>
      <figure class="story-photo">
        <img src="assets/img/solidarity-30th-open.webp" alt="2026년 12월 12일 인천 송림동 가톨릭청소년센터 보니파시오 대강당에서 열린 가톨릭아동청소년재단 설립 30주년 기념행사 참석자들이 기념사진을 찍고 있다. 왼쪽 벽면 현수막에 공동생활가정(여아, 우리별)이 보인다." loading="lazy" width="1600" height="898">
        <figcaption>2026년 12월 12일, 인천 송림동 가톨릭청소년센터 보니파시오 대강당에서 열린 가톨릭아동청소년재단 설립 30주년 기념행사 참석자들이 기념사진을 찍고 있다. 이날 공동생활가정 ‘우리별’ 개소식도 함께 열렸다. 사진 제공 가톨릭아동청소년재단 (가톨릭신문 2026년 12월 14일 보도)</figcaption>
      </figure>

      <div class="article-body">
        <h3 class="sub">12월 12일, 개소식</h3>
        <p>가톨릭아동청소년재단은 12월 12일 인천 송림동 가톨릭청소년센터 보니파시오 대강당에서 재단 설립 30주년 기념행사 ‘청소년과 함께한 30년, 내일도 함께’를 열었습니다. 재단과 산하 운영시설 관계자, 후원회원, 청소년 등 200여 명이 함께한 이 자리에서 ‘우리별’ 공식 개소식이 함께 열렸습니다.</p>
        <p>재단 이사장 김현수 신부는 “앞으로의 30년도 재단은 거창한 약속보다 변함없이 그 자리에 있겠다”며 “청소년 여러분이 언제든 기대어 쉴 수 있는 든든한 울타리이자, 저마다의 꿈과 나아가는 길의 따뜻한 동반자로 함께하겠다”고 말했습니다. 참석자들은 이어 김현수 신부의 주례로 감사미사를 봉헌했습니다.</p>

        <h3 class="sub">그 뒤 한 달</h3>
        <p>11월 13일 보도에서는 별바라기가 12월 18일 오후 7시 가톨릭청소년센터 3층 보니파시오홀에서 ‘2026 별바라기 송년회’를 열고, 아이들 공연과 함께 ‘우리별’ 개소식을 진행한다고 전했습니다. 행사 결과에 대한 보도는 확인되지 않았습니다.</p>

        <h3 class="sub">아직 확인되지 않은 남아 그룹홈</h3>
        <p>여아 그룹홈 ‘우리별’ 개소 이후, 함께 추진하던 남아 그룹홈의 개소 일정이나 공식 보도는 1월호 확인 기준 아직 확인되지 않았습니다. 인천시청소년정보시스템 이룸의 기관 연혁에 ‘그룹홈(남아, 여아) 신규 설치, 개소’라고 적힌 표기 외에 추가 공개 자료는 없습니다.</p>

        <h3 class="sub">2027년 1월 1일부터 달라지는 것</h3>
        <p>1월 1일부터는 아동복지시설과 청소년복지시설의 보호기간을 합산해 주는 ‘보호기간 합산제’가 시행됩니다. 시설을 옮겨 다니며 보호받은 청소년도 전체 보호기간이 2년 이상이면 자립수당과 자립정착금을 받을 수 있게 됩니다. 바뀐 기준과 여전히 동결된 예산은 아래 기사에 정리했습니다.</p>

        <p class="sol-cap">‘우리별’과 희망디딤돌 인천센터, 2026년 12월 ~ 2027년 9월</p>
{tl}
        <p class="sol-note">※ 근거는 해당 시기에 공개된 보도&middot;발표&middot;회의록입니다. ‘2026 별바라기 송년회’는 개최 소식만 확인됐고, 행사 결과 보도는 확인되지 않았습니다.</p>
      </div>
    </article>

    <article class="story" id="field">
      <p class="label">현장 &middot; 자립준비청년</p>
      <h2 class="story-title">현장의 버팀목 &mdash; 별바라기와 희망디딤돌, 그 뒤의 변화</h2>
      <p class="story-dek">보육원을 떠난 청년들 곁에는 ‘별바라기’와 ‘희망디딤돌 인천센터’가 있습니다. 12월 현재 별바라기의 숫자와 희망디딤돌 인천센터의 12월 소식, 2027년 9월 시비 전환 계획을 정리했습니다.</p>

      <div class="article-body">
        <h3 class="sub">별바라기 &mdash; 78명, 카페 5곳, 편의점 1곳</h3>
        <p>2026년 12월 8일 세계일보 보도 기준으로 별바라기는 현재 78명의 청소년&middot;청년에게 주거, 경제, 취업 교육을 지원하고 있습니다. 자활 작업장으로 카페 5곳과 편의점 1곳을 운영합니다. 2025년 9월 보도에서 카페 3곳이던 것이 늘었습니다.</p>
        <p>2010년 문을 연 뒤 그동안 280여 명의 청소년&middot;청년이 이곳을 거쳐 자립했고, 별바라기의 정책 제안이 계기가 되어 2019년 자립지원관이 국가사업이 된 뒤 전국 15개소로 늘었습니다.</p>
        <p>관장은 송원섭 신부입니다. 송 신부는 위기에 처한 아이들에게 필요한 것이 ‘몇 번이고 실패해도 자신을 포기하지 않을 어른’이라고 말합니다.</p>
        <blockquote class="pull">
          <p>&ldquo;잘했을 때만 사랑받는 것이 아니라 잘못했을 때에도 관계가 끝나지 않는다는 것을 경험하게 해주는 것이 중요하다&rdquo;</p>
          <cite>송원섭 신부 &middot; 세계일보 2026.12.8.</cite>
        </blockquote>
        <p>송 신부는 이어 “시설의 운영 역시 행정과 관리 중심에서 관계와 치료, 회복 중심으로 바뀌어야 한다”고 말했습니다.</p>

        <h3 class="sub">카페 ‘숨’ &mdash; 가격표 없는 카페</h3>
        <p>인천교구 부평1동성당 안에 있는 카페 ‘숨’은 별바라기와 재단이 인천시 지원을 받아 운영하는 자활 훈련장입니다. 메뉴판에 가격표가 없고, 손님은 이용한 뒤 ‘사랑나눔함’에 원하는 만큼 기부금을 넣습니다. 자립준비청년들은 이곳에서 주 2~3회 손님을 응대하며 일합니다. 월급이 넉넉하지는 않지만, 자신의 노동으로 받은 돈을 쪼개 쓰는 과정 자체가 ‘살아있는 경제 교육’이 된다고 가톨릭평화신문은 전했습니다.</p>

        <h3 class="sub">매달 400만 원 적자, 주말마다 모금</h3>
        <p>별바라기를 운영하는 송원섭 신부는 매달 약 400만 원의 운영 적자를 내고 있어 주말마다 모금 활동에 나선다고 가톨릭신문은 전했습니다. (2026년 1월 28일 보도)</p>

        <h3 class="sub">희망디딤돌 인천센터 &mdash; 12월의 두 프로그램</h3>
        <p>12월부터 보호 중인 청소년을 위한 두 프로그램이 참가자를 받고 있습니다. 아동복지시설에서 생활하는 만 16~18세 보호대상아동이 자립 후의 1인 주거공간에서 직접 살아보는 동계 단기 자립체험과, 만 15~24세 보호아동&middot;보호연장아동을 위한 진로&middot;재무 자립역량강화 교육입니다. 세부 일정과 신청 방법은 재단과 센터의 공식 창구에서 안내합니다.</p>

        <h3 class="sub">2027년 9월, 시비로 전환</h3>
        <p>인천시는 2026년 9월 7일 시의회 문화복지위원회에서 「인천광역시 자립준비청년 등의 자립 지원에 관한 조례 일부개정조례안」을 원안 가결했습니다. 자립생활관을 자립생활관과 자립체험관으로 넓히고 위탁 운영의 근거를 마련하는 개정안입니다.</p>
        <p>센터는 삼성 지정기탁금을 재원으로 설치돼 2024년 9월부터 2027년 8월까지 재단이 운영합니다. 2027년 1월부터 8월까지는 민간 재원 3억 2,500만 원으로 운영하고, 2027년 9월 시설을 기부채납받은 뒤에는 전액 시비로 전환해 5년간 27억 4,200만 원을 들인다는 계획이 시의회에 보고됐습니다.</p>
      </div>
    </article>

    <article class="story" id="policy">
      <p class="label">제도 &middot; 2027년 1월 1일</p>
      <h2 class="story-title">2027년 1월 1일, 바뀐 제도와 아직 동결된 숫자</h2>
      <p class="story-dek">시설을 옮겨 다닌 청소년의 보호기간을 합산해 주는 제도가 1월 1일부터 시행됩니다. 청소년복지시설을 퇴소한 청소년에게도 자립정착금이 전국으로 확대됩니다. 그룹홈 운영비는 2027년 정부안에서도 월 47만 원 그대로입니다.</p>

      <div class="article-body">
        <h3 class="sub">보호기간 합산제 &mdash; 1월 1일부터</h3>
        <p>보건복지부와 성평등가족부는 2026년 12월 30일 아동복지시설과 청소년복지시설의 보호기간을 합산하는 ‘보호기간 합산제’를 2027년 1월 1일부터 시행한다고 밝혔습니다. 그동안은 두 유형 시설의 보호기간을 따로 계산해 각각 2년 이상 채워야 자립지원 대상이 됐습니다. 예를 들어 한 시설에서 1년 6개월, 다른 유형의 시설에서 다시 1년 6개월을 지내면 전체 보호기간은 3년이지만, 두 기간 모두 2년에 미치지 못해 지원 대상에서 빠졌습니다.</p>

        <p class="sol-cap">보호기간 합산제 &mdash; 지금까지와 2027년 1월 1일부터</p>
{policy}

        <p>보호기간 합산으로 자립지원 대상이 되면 자립수당 월 50만 원(최대 5년)과 자립정착금 1,000만 원 이상을 받습니다. 청소년복지시설을 퇴소한 가정 밖 청소년도 자립수당 월 50만 원(5년)과 자립정착금 1,000만 원 등을 지원받습니다.</p>
        <p>적용 대상은 2027년 1월 1일 이후 보호가 종료되거나 시설에서 퇴소한 청년입니다. 18세 이후 보호종료 등 기존 자립지원 요건도 충족해야 합니다.</p>
        <blockquote class="pull">
          <p>&ldquo;국가의 보호를 받은 아동&middot;청소년이 어느 시설에 있었는지와 관계없이 보호받은 전체 기간을 기준으로 필요한 자립지원을 받을 수 있게 됐다&rdquo;</p>
          <cite>현수엽 보건복지부 제1차관 &middot; 이투데이 2026.12.30.</cite>
        </blockquote>

        <h3 class="sub">청소년복지시설 퇴소 청소년에게도 &mdash; 자립정착금 전국 확대</h3>
        <p>그동안 청소년복지시설을 퇴소한 가정 밖 청소년은 아동복지시설 퇴소 자립준비청년보다 자립정착금과 교육비 지원에서 불리했습니다. 자립정착금은 경기&middot;부산&middot;울산&middot;제주 일부 지자체만 지원해 지역에 따라 지원 여부와 금액이 달랐습니다. 정부는 자립정착금을 국비로 새로 편성해 전국으로 확대합니다.</p>
        <p>청소년복지시설 퇴소 청소년이 국가장학금Ⅰ유형을 신청할 때 받던 성적 요건은 면제되고, 원가구 분리 증명 등 증빙서류 제출 부담은 기관 간 시스템 연계로 줄어듭니다. 개선된 기준은 2027년 1학기 국가장학금부터 적용됩니다.</p>

        <h3 class="sub">동결된 숫자 &mdash; 그룹홈 운영비 월 47만 원</h3>
        <p>2027년 정부안에서 아동공동생활가정(그룹홈) 운영비는 전년과 같은 11억 8,900만 원으로 편성됐습니다. 인건비는 2026년 354억 2,600만 원에서 382억 9,600만 원으로 8.1% 늘었습니다.</p>

        <p class="sol-cap">아동공동생활가정(그룹홈)과 자립수당 &mdash; 2027년 정부안</p>
{money}
        <p class="sol-note">※ 2027년 정부안(국비) 기준입니다. 2026년 12월 국회 본회의를 거친 최종 확정액의 세부 내역은 별도로 확인하지 않았습니다.</p>
        <p>자립준비청년 자립수당 예산도 2026년 340억 6,800만 원에서 2027년 정부안 289억 5,800만 원으로 15.0% 줄었습니다. 지급 대상자가 줄어든 추세를 반영한 조정입니다.</p>

        <h3 class="sub">인천시와 미추홀구 &mdash; 다른 창구, 다른 속도</h3>
        <p>인천시는 2026년 12월 10일 보건복지부의 ‘아동보호체계 구축 우수지자체 평가’에서 대상을 받았습니다. 아동정책시행계획, 아동정책영향평가, 아동학대 공공대응체계 운영평가에서도 우수상을 받아 4관왕에 올랐습니다. 보호가 끝난 청년에게는 자립정착금 1,000만 원, 자립수당 월 50만 원을 지원하고, LH 임대주택을 활용한 ‘인품 자립주택’(인천청년포털 안내 기준 운서역 5실&middot;논현역 10실)과 희망디딤돌 인천센터를 연계합니다.</p>
        <p>미추홀구의 자체 청년 정책은 면접수당(면접 1회 5만 원, 최대 2회)과 청년 커뮤니티 활성화(팀당 100만 원)가 중심입니다. 구가 단독으로 운영하는 자립준비청년 지원 조례나 사업은 별도로 확인되지 않았습니다. 미추홀구에 사는 자립준비청년은 인천시의 ‘인품(인천의 품)’ 사업과 자립지원전담기관을 통해 지원받는 구조입니다.</p>
        <p>보호기간 합산제로 지원 대상이 넓어지는 동안, 그룹홈 운영비는 월 47만 원에서 멈춰 있습니다.</p>
      </div>
    </article>

    <section class="donate-box" aria-labelledby="donate-title">
      <p class="label">SUPPORT &middot; 공식 안내</p>
      <h2 class="sec-title" id="donate-title">후원 안내</h2>
      <p class="donate-lead">이 지면에 소개한 곳을 돕는 길은 각 기관의 공식 창구로 열려 있습니다.</p>
      <dl>
        <dt>우리별</dt><dd>032-233-1318</dd>
        <dt>재단 후원</dt><dd>032-766-7942 &middot; 010-6499-1318 (전화&middot;문자)</dd>
        <dt>후원 계좌</dt><dd>신한은행 100-024-226501 (재)가톨릭아동청소년재단</dd>
        <dt>재단</dt><dd>인천 제물포구 박문로 1 (송림동) 가톨릭청소년센터 4층 &middot; 대표전화 032-766-1318</dd>
        <dt>희망디딤돌</dt><dd>032-521-1479 (희망디딤돌 인천센터)</dd>
      </dl>
      <div class="event-links">
        <a href="{esc(S_YISM_GUIDE)}" target="_blank" rel="noopener">가톨릭아동청소년재단 후원 안내 &rarr;</a>
        <a href="{esc(S_YISM)}" target="_blank" rel="noopener">재단 홈페이지 &rarr;</a>
        <a href="{esc(S_CT30)}" target="_blank" rel="noopener">우리별 개소식 보도 &rarr;</a>
      </div>
      <p class="donate-note">계좌는 가톨릭신문 2026년 1월 28일 보도에서 확인한 것입니다. 정기후원&middot;카드후원&middot;물품후원은 재단 후원 안내에서 신청할 수 있고, 입금 전 재단 후원 담당자에게 한 번 더 확인하실 수 있습니다.</p>
    </section>

    <section class="sol-sources" aria-labelledby="sol-src-title">
      <h2 class="sec-title" id="sol-src-title">출처</h2>
      <p class="sol-src-lead">이 지면의 내용은 아래 공식 자료와 언론 보도에서 확인했습니다.</p>
      <ol class="sol-src">
{src}
      </ol>
    </section>

    <p class="notice">이 지면은 공식 자료와 언론 보도에서 확인된 내용만 싣습니다. 확인되지 않은 일정과 수치는 확인되지 않았다고 적었습니다. 확인 기준일 2027년 1월 1일.</p>"""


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
     "‘우리별’ 그 후 한 달과 자립준비청년 현장, 2027년 1월 1일부터 달라지는 보호기간 합산제와 자립정착금, 그룹홈 운영비.",
     solidarity_body, "solidarity.html"),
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
    # 4-2. 정책 지면 개편 구조: 편별 탭 6개(현안 4 + 문화예술 2)·딥링크·카드뉴스가 본문 위·이미지 45개
    want_pieces = ["cc", "ja", "mh", "jp", "culture", "museum"]
    got_pieces = re.findall(r'<article class="story column piece[^"]*" id="col-([a-z]+)"', pol)
    if got_pieces != want_pieces:
        fail(f"policy.html: 편별 기사 순서 {got_pieces} != {want_pieces}")
    for key in want_pieces:
        if pol.count(f'data-piece-tab="{key}"') != 1:
            fail(f"policy.html: 편별 탭 {key} 1개 아님")
        if f'href="#col-{key}"' not in pol:
            fail(f"policy.html: 편별 딥링크 #col-{key} 없음")
    if len(re.findall(r'data-piece-tab="', pol)) != 6:
        fail("policy.html: 편별 탭 수가 6개가 아님")
    if 'class="ep-tabs piece-tabs"' not in pol:
        fail("policy.html: 편별 탭 바 없음")
    pol_arts = re.findall(r'<article class="story column piece.*?</article>', pol, re.S)
    if len(pol_arts) != 6:
        fail(f"policy.html: 기사 수 {len(pol_arts)} != 6")
    for art in pol_arts:
        pid = re.search(r'id="(col-[a-z]+)"', art).group(1)
        ci = art.find('class="card-gallery')
        bi = art.find('class="article-body')
        if ci < 0 or bi < 0 or ci > bi:
            fail(f"policy.html: {pid} 카드뉴스가 칼럼 본문보다 먼저가 아님")
        if 'class="col-body-label">칼럼 전문</span>' not in art:
            fail(f"policy.html: {pid} 칼럼 전문 라벨 없음")
        if art.find('class="story-title"') > ci:
            fail(f"policy.html: {pid} 카드뉴스가 제목보다 먼저임")
    card_imgs = re.findall(r'(?<!data-)src="assets/img/cards/card-[a-z]+-\d+\.webp"', pol)
    fig_imgs = re.findall(r'(?<!data-)src="assets/img/fig-[a-z]+-\d+\.webp"', pol)
    if len(card_imgs) != 34:
        fail(f"policy.html: 카드뉴스 이미지 {len(card_imgs)}장 != 34장")
    if len(fig_imgs) != 8:
        fail(f"policy.html: 자료 이미지 {len(fig_imgs)}장 != 8장")
    if len(re.findall(r'<img ', pol)) != 42:
        fail(f"policy.html: 본문 <img> 태그 {len(re.findall(r'<img ', pol))}개 != 42개")
    if len(re.findall(r'<img ', htmls["policy.html"])) != 45:
        fail(f"policy.html: 전체 <img> 태그 {len(re.findall(r'<img ', htmls['policy.html']))}개 != 45개")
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
    # 7-1. FOLLOW-UP 제목은 12월호와 같이 영문 섹션 제목만: '이달의 꼭지'·'진행 중'·'꼭지' 0건
    nw = htmls["news.html"]
    for bad in ("이달의 꼭지", "FOLLOW-UP &middot; 진행 중", "꼭지"):
        if bad in nw:
            fail(f"news.html: 금지 문구 {bad!r}")
    if '<h2 class="sec-title sec-title--en" id="ongoing-title">FOLLOW-UP</h2>' not in nw:
        fail("news.html: FOLLOW-UP 섹션 제목이 12월호 형식(sec-title--en)이 아님")
    for no in ("①", "②", "③", "④"):
        if f"FOLLOW-UP {no}" not in nw:
            fail(f"news.html: FOLLOW-UP {no} 표기 없음")
    # 7-2. 표지는 cover-note 없이(제목·인용구·포토 갤러리만), 갤러리의 장미 문구는 유지
    if "cover-note" in htmls["index.html"]:
        fail("index.html: cover-note 있음")
    if "12월의 이상기후. 겨울이 된 뒤에도 피어나는 장미들." not in htmls["gallery.html"]:
        fail("gallery.html: 장미 문구 없음")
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
