#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""월간 미추 웹진 빌더.

이 파일 하나로 9개 지면(index·news·policy·history·solidarity·activities·
gallery·voice·archive)과 404 페이지를 만든다.
공통 머리글·메뉴·바닥글을 한 곳에서 관리하려고 두었으니, 지면 내용을 고칠 때는
아래 PAGES의 해당 본문 문자열을 고치고 `python3 build.py`를 다시 실행하면 된다.

2026-12-15 창간과 함께 같은 지면을 두 곳에 만든다.
- vol.01/ : 제1호 영구 주소
- 루트(/) : 이번 호 표지 (다음 호가 나오면 이 자리를 새 호로 바꾼다)
"""

import html
import re
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from html.parser import HTMLParser
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

from _content import (
    NOTES,
    ONGOING_FEATURES,
    ONGOING_BRIEFS,
    ARCHIVE_FEATURED,
    ARCHIVE_PARTY,
    ARCHIVE_LOCAL,
    UPCOMING,
)
from _yeosu import FIG_NOTE, SERIES, TABLES, YEOSU_EPISODES

ROOT = Path(__file__).resolve().parent
SITE = "https://magazine.kanghwayoung.com"
OG_IMAGE = f"{SITE}/assets/img/og-cover-2026-12.png"
DATE = "2026-12-15"
ASSET_V = "20261221c"
KST = timezone(timedelta(hours=9))
# 창간호 공개 시각 — 2026-12-15 08:00 (월간 미추 토픽·창간 발행 기록 확인)
PUBLISHED_AT = datetime(2026, 12, 15, 8, 0, tzinfo=KST)
# RSS 채널 설명 — 표지 메타 description과 같은 문장
RSS_DESC = "월간 미추(월간미추) — 조국혁신당 미추홀구지역위원회 온라인 매거진. 지역의 소식과 사람, 기록을 담습니다."

# Cloudflare Web Analytics — 모든 지면의 </head> 뒤(문서 끝)에 들어간다.
CF_BEACON = """<!-- Cloudflare Web Analytics --><script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "53d130d9d09e46b39c6a2bd04a82e6a7"}'></script><!-- End Cloudflare Web Analytics -->"""

# 제1호 영구 주소 폴더. 같은 지면을 루트에도 함께 만든다(2026-12-15 창간).
MAG = "vol.01"

# 표지 '이달의 지면'의 역사 연재 줄은 회차 목록에서 만든다.
_EP = sorted(YEOSU_EPISODES, key=lambda e: e["num"])
_EP_LAST = _EP[-1]
_EP_LABEL = "역사 연재 &middot; 1019 여순사건 &middot; " + (
    "제1편" if len(_EP) == 1 else f"제1편~제{_EP_LAST['num']}편"
)
_EP_TITLE = (
    _EP[0]["list_title"]
    if len(_EP) == 1
    else " &middot; ".join(e["list_title"] for e in _EP)
)
_EP_DESC = ", ".join(f"제{e['num']}편 {e['list_title']}" for e in _EP)

HOME = "https://kanghwayoung.com"
KAKAO = "https://open.kakao.com/o/gtXM7IVi"
KAKAO_CHANNEL = "https://pf.kakao.com/_xdYKxmX"
# 카카오톡 채널 친구 추가 직링크 — 2026-12-19 브라우저 확인(정상 페이지).
# 모바일에서는 카카오톡 앱의 채널 추가 화면으로 바로 연결된다.
KAKAO_CHANNEL_FRIEND = KAKAO_CHANNEL + "/friend"
JOIN = "https://rebuildingkoreaparty.kr/signup/agree-terms"

# 확인된 원문 링크 (2026-12-06 확인, 모두 HTTP 200)
U_ROAD_CARD = f"{HOME}/board/view/54/381"
U_ROAD_CARD_BLOG = "https://blog.naver.com/hwayoung-k/224505025260"
U_ROAD_SHORTS = "https://youtube.com/shorts/xcK0M-wQiXA"
U_ROAD2_SHORTS = "https://youtube.com/shorts/Gy7rlt6sxBw"
U_RIGHTS_CARD = "https://blog.naver.com/hwayoung-k/224500350672"
U_RIGHTS_SHORTS = "https://youtube.com/shorts/_c6SiBtMD7Q"
# 지역문화진흥법 쇼츠 — 2026-12-14 발행인 제공. 0:50(50초), 2026.12.14 08:59 공개.
U_LOCALCULTURE_SHORTS = "https://youtube.com/shorts/cf_E6zkTWCc"
U_KCHANNEL = "https://www.kchannel.kr/news/articleView.html?idxno=213874"
U_PARTY_NOTICE = f"{HOME}/board/view/53"
U_EVENT_APPLY = "https://naver.me/GRDrsyLg"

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


def header(active: str) -> str:
    items = []
    for label, href in NAV:
        cur = ' aria-current="page"' if href == active else ""
        items.append(f'        <a href="{href}"{cur}>{label}</a>')
    menu = "\n".join(items)
    archive_cur = ' aria-current="page"' if active == "archive.html" else ""
    return f"""  <header class="site-head">
    <div class="head-utility">
      <a class="sub-link" href="{KAKAO_CHANNEL_FRIEND}" target="_blank" rel="noopener" aria-label="카카오톡 채널 구독"><span class="sub-badge sub-badge--solo">구독</span></a>
      <span class="util-sep" aria-hidden="true"></span>
      <a class="archive-link" href="archive.html"{archive_cur}>지난 호 보기 &rarr;</a>
    </div>
    <div class="masthead-block">
      <div class="rule-double-top" aria-hidden="true"></div>
      <div class="head-top">
        <span class="head-kicker">MONTHLY MAGAZINE</span>
        <span class="head-vol">VOL. 01 &middot; DECEMBER 2026</span>
      </div>
      <h1 class="masthead"><a href="index.html"><img src="assets/img/michu-wordmark.svg" alt="MICHU — 월간 미추" width="1067" height="237"></a></h1>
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
        <img src="assets/img/party-logo.png" alt="조국혁신당" width="400" height="179">
      </a>
      <div class="foot-links">
        <a class="foot-kakao" href="{KAKAO_CHANNEL_FRIEND}" target="_blank" rel="noopener">카카오톡 채널 추가 <span class="sub-badge">구독</span></a>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{HOME}" target="_blank" rel="noopener">미추홀구지역위원회 홈페이지</a></span>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방</a></span>
        <span class="foot-item"><span class="sep" aria-hidden="true">&middot;</span> <a href="{JOIN}" target="_blank" rel="noopener">조국혁신당 당원가입</a></span>
      </div>
    </div>
    <div class="copyright">
      <p class="copyright-rights"><strong class="copyright-owner">&copy; 2026 강화영</strong> All Rights Reserved.</p>
      <p class="copyright-credit">Founded &amp; Edited by KANGHWAYOUNG</p>
    </div>
    <p class="foot-domain">magazine.kanghwayoung.com</p>
  </footer>"""

SHARE = """  <div class="share">
    <button type="button" data-share>이 지면 링크 복사</button>
  </div>"""

# --------------------------------------------------------------------------
# 민주주의는 공짜가 아니다 — 5×2 숫자 블록 (2026-12-21 시안, 미리보기 전용)
# 한줄리뷰 아래·'이 지면 링크 복사' 위에 들어간다. 지금은 테스트 지면
# /preview-democracy/ 에만 붙이고, 본 지면은 확인 뒤에 손댄다.
# 각 칸은 나중에 숏츠 링크를 감쌀 자리다(칸 안에 <a href="…">숫자</a>).
# --------------------------------------------------------------------------
DEMOCRACY_SECTION = """
    <section class="democracy" aria-labelledby="democracy-title">
      <div class="democracy-head">
        <h2 class="democracy-title" id="democracy-title">민주주의는 공짜가 아니다</h2>
      </div>
      <ol class="democracy-grid" aria-label="숫자 1부터 10까지">
        <li>1</li>
        <li>2</li>
        <li>3</li>
        <li>4</li>
        <li>5</li>
        <li>6</li>
        <li>7</li>
        <li>8</li>
        <li>9</li>
        <li>10</li>
      </ol>
    </section>"""

# --------------------------------------------------------------------------
# 한 줄 리뷰 (2026-12-18 정식 반영) — 표지 하단 '목소리 / 포토 갤러리' 아래
# 구분선 다음, '이 지면 링크 복사' 버튼 위에 들어간다. 루트 표지와
# /vol.01/ 표지가 같은 build.py로 만들어지므로 두 지면에 함께 실린다.
# 다음 호(vol.02)는 MAG만 바꿔 끼우면 그대로 이어진다.
# --------------------------------------------------------------------------
REVIEW_SECTION = """
    <section class="review" aria-labelledby="review-title">
      <div class="review-head">
        <h2 class="review-title" id="review-title">한줄리뷰</h2>
        <p class="review-hint">이 호를 읽고 남긴 한 줄</p>
      </div>
      <ul class="review-list" id="review-list">
        <li class="review-empty">아직 남긴 한 줄이 없습니다. 첫 한 줄을 남겨 보세요.</li>
      </ul>
      <form class="review-form" id="review-form" novalidate>
        <p class="review-label">한줄리뷰 쓰기</p>
        <div class="review-fields">
          <label class="visually-hidden" for="rv-name">이름</label>
          <input class="review-name-input" id="rv-name" name="name" type="text" maxlength="12" placeholder="이름" autocomplete="off" required>
          <label class="visually-hidden" for="rv-body">내용</label>
          <input class="review-body-input" id="rv-body" name="body" type="text" maxlength="120" placeholder="내용" autocomplete="off" required>
          <button class="review-submit" type="submit">등록</button>
        </div>
        <div class="rv-hp" aria-hidden="true">
          <label for="rv-site">site</label>
          <input id="rv-site" name="site" type="text" tabindex="-1" autocomplete="off">
        </div>
        <div class="review-foot">
          <p class="review-msg" id="review-msg" role="status" aria-live="polite"></p>
          <span class="review-count" id="review-count">0 / 120</span>
        </div>
      </form>
    </section>
<script src="assets/js/review.js?v=20261218a" defer></script>"""


def page(filename: str, title: str, desc: str, body: str, active: str,
         asset_v: str = "", subdir: str = "", robots: str = "index, follow") -> None:
    v = asset_v or ASSET_V
    # 지면이 하위 폴더에 있으면 공용 자산(assets/)은 루트에 두고 ../로 참조한다.
    depth = len([s for s in subdir.split("/") if s])
    base = "../" * depth
    url_path = (
        (f"{subdir}/" if filename == "index.html" else f"{subdir}/{filename}")
        if depth else ("" if filename == "index.html" else filename)
    )
    # RSS 자동 발견 링크 — 검색 공개 지면에만 넣고 noindex 지면(/preview-democracy/)에는 넣지 않는다.
    rss_link = (
        "" if "noindex" in robots
        else f'\n<link rel="alternate" type="application/rss+xml" title="월간 미추" href="{SITE}/rss.xml">'
    )
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="keywords" content="월간 미추, 월간미추, 조국혁신당 미추홀구지역위원회, 미추홀구지역위원회, 미추홀구 지역위원회, 강화영, 지역 소식지, 온라인 매거진">
<meta name="robots" content="{robots}">
<meta name="google-site-verification" content="ePry7kT6VJftiw8mS8Sss7jrcvI0BmTjewnPHwSBhy0">
<meta name="naver-site-verification" content="5c806f0cbff0e3978be77b27f6b6af7168235178">
<link rel="canonical" href="{SITE}/{url_path}">{rss_link}
<meta property="og:type" content="website">
<meta property="og:site_name" content="월간 미추">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}/{url_path}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="theme-color" content="#FCFBF9">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/css/style.css?v={v}">
<script>document.documentElement.className += ' js';</script>

<!-- ▼ GA4 자리 — 측정 ID(G-XXXXXXX)를 넣고 주석을 풀면 구글 애널리틱스로 집계됩니다.
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXX');
</script>
-->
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
<script src="assets/js/main.js?v={v}"></script>
{CF_BEACON}
</body>
</html>
"""
    if base:
        html = html.replace('="assets/', f'="{base}assets/')
    out = ROOT / subdir if subdir else ROOT
    out.mkdir(parents=True, exist_ok=True)
    (out / filename).write_text(html, encoding="utf-8")


# --------------------------------------------------------------------------
# 표지
# --------------------------------------------------------------------------
# -*- coding: utf-8 -*-
"""월간 미추 지면 본문 — 2026-12-06 개편분.

news: 조국혁신당 공식 웹자보·보도자료, 미추홀구·인천 보도(2026.12.01~12.06 확인)
policy: 카드뉴스 7장·3장 갤러리 + 칼럼·현장 노트 전문
solidarity: 가톨릭아동청소년재단 '우리별' (가톨릭신문·재단 공식 안내 확인)
"""

# 확인된 원문 링크 (2026-12-06 확인)
U_ROAD_CARD = f"{HOME}/board/view/54/381"
U_ROAD_CARD_BLOG = "https://blog.naver.com/hwayoung-k/224505025260"
U_ROAD_SHORTS = "https://youtube.com/shorts/xcK0M-wQiXA"
U_ROAD2_SHORTS = "https://youtube.com/shorts/Gy7rlt6sxBw"
U_RIGHTS_CARD = "https://blog.naver.com/hwayoung-k/224500350672"
U_RIGHTS_SHORTS = "https://youtube.com/shorts/_c6SiBtMD7Q"
U_KCHANNEL = "https://www.kchannel.kr/news/articleView.html?idxno=213874"
U_PARTY_NOTICE = f"{HOME}/board/view/53"
U_EVENT_APPLY = "https://naver.me/GRDrsyLg"
U_YISM = "http://www.yism.or.kr/"
U_YISM_GUIDE = "http://www.yism.or.kr/page/page90"
U_URIBYEOL = "https://www.catholictimes.org/article/20261113500047"
U_YISM_GROUPHOME = "https://www.catholictimes.org/article/20260126500191"

# --------------------------------------------------------------------------
# 이슈 & 뉴스 — 세 층 구조 (2026-12-08 개편)
#   본문 데이터는 _content.py의 ONGOING_FEATURES · ONGOING_BRIEFS ·
#   ARCHIVE_FEATURED · ARCHIVE_PARTY · ARCHIVE_LOCAL · UPCOMING 에서 온다.
#   지면을 고칠 때는 _content.py만 손대면 된다.
# --------------------------------------------------------------------------


def _fact_rows(facts):
    return "".join(
        f'          <div class="fact"><dt>{k}</dt><dd>{v}</dd></div>\n'
        for k, v in facts
    )


def _timeline_rows(rows):
    return "".join(
        f'            <li><span class="tl-date">{d}</span>'
        f'<span class="tl-text">{t}</span>'
        f'<span class="tl-src">{s}</span></li>\n'
        for d, t, s in rows
    )


def _check_rows(items):
    return "".join(f'            <li>{c}</li>\n' for c in items)


def _source_line(sources):
    return " &middot; ".join(
        f'<a href="{u}" target="_blank" rel="noopener">{n} {d}</a>' for n, d, u in sources
    )


def _ongoing_block(o):
    new_paras = "".join(
        f'      <p class="new-para">{t}</p>\n' for t in o.get("new", [])
    )
    extra_img = ""
    if o.get("img2"):
        extra_img = (
            f'        <figure class="follow-media follow-media--half">\n'
            f'          <img src="assets/img/{o["img2"]}" alt="{o["alt2"]}" width="900" height="600" loading="lazy">\n'
            f'          <figcaption><span class="cap">{o["caption2"]}</span>'
            f'<span class="credit">{o["credit2"]}</span></figcaption>\n'
            f'        </figure>\n'
        )
    return f"""      <article class="follow">
        <figure class="follow-media {o.get('media_class', '')}">
          <img src="assets/img/{o['img']}" alt="{o['alt']}" width="{o['img_w']}" height="{o['img_h']}" loading="lazy">
          <figcaption><span class="cap">{o['caption']}</span><span class="credit">{o['credit']}</span></figcaption>
        </figure>
        <p class="story-flag"><span class="flag-no">FOLLOW-UP {o['no']}</span><span class="flag-round">{o['round']}</span><span class="flag-kicker">{o['kicker']}</span></p>
        <h3 class="follow-title">{o['title']}</h3>
        <p class="follow-dek">{o['dek']}</p>
{new_paras}        <dl class="facts">
{_fact_rows(o['facts'])}        </dl>
        <blockquote class="pull">
          <p>&ldquo;{o['quote']}&rdquo;</p>
          <cite>{o['who']}</cite>
        </blockquote>
{extra_img}
        <div class="follow-cols">
          <div>
            <h4 class="mini">경과와 예정</h4>
            <ol class="tl">
{_timeline_rows(o['timeline'])}            </ol>
          </div>
        </div>
        <p class="srcline">출처: {_source_line(o['sources'])}</p>
      </article>
"""


def _brief_block(b):
    return f"""      <article class="brief">
        <p class="story-flag"><span class="flag-no">FOLLOW-UP {b['no']}</span><span class="flag-round">{b['round']}</span><span class="flag-kicker">{b['kicker']}</span></p>
        <h3 class="brief-title">{b['title']}</h3>
        <p class="brief-body">{b['body']}</p>
        <p class="srcline">출처: {_source_line(b['sources'])}</p>
      </article>
"""


def _archive_figure(w):
    caption = (f'<a href="{w["url"]}" target="_blank" rel="noopener">{w["title"]}</a>'
               if w.get('url') else w['title'])
    return f"""        <figure class="wz">
          <button type="button" data-lightbox data-gallery="wz">
            <img src="assets/img/{w['img']}" alt="{w['alt']}" loading="lazy" width="{w.get('img_w', 480)}" height="{w.get('img_h', 600)}">
          </button>
          <figcaption>{caption}</figcaption>
        </figure>"""


def _link_row(item):
    d, t, s, u = item
    return (
        f'          <li><a href="{u}" target="_blank" rel="noopener">'
        f'<span class="lk-date">{d}</span>'
        f'<span class="lk-title">{t}</span>'
        f'<span class="lk-src">{s}</span></a></li>\n'
    )


def _cal_card(e):
    return f"""        <article class="cal">
          <p class="cal-date"><span class="cal-d">{e['date']}</span><span class="cal-day">{e['day']}</span><span class="cal-tag">{e['label']}</span></p>
          <h3 class="cal-title">{e['title']}</h3>
          <dl class="cal-meta">
            <div><dt>장소</dt><dd>{e['place']}</dd></div>
            <div><dt>요금</dt><dd>{e['fee']}</dd></div>
          </dl>
          <p class="cal-note">{e['note']}</p>
          <p class="cal-src"><a href="{e['src'][1]}" target="_blank" rel="noopener">{e['src'][0]} &rarr;</a></p>
        </article>"""


# --------------------------------------------------------------------------
# 표지
# --------------------------------------------------------------------------
INDEX_BODY = f"""    <h1 class="visually-hidden">월간 미추 — 조국혁신당 미추홀구지역위원회 온라인 매거진</h1>

    <section class="cover" aria-label="이달의 사진과 한 줄 생각">
      <div class="cover-shots">
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="assets/img/month-2026-12-1.jpg" width="1153" height="2048" alt="촛농이 흘러내려 기둥처럼 굳은 촛대를 가까이에서 담은 사진">
          </button>
        </figure>
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="assets/img/month-2026-12-2.jpg" width="1663" height="2048" alt="촛대 위로 흘러내린 촛농과 뒤편의 십자가가 함께 담긴 사진" loading="lazy">
          </button>
        </figure>
      </div>
      <div class="cover-text">
        <p class="label">COVER STORY</p>
        <h2 class="cover-title">정의되지 않는 많은 의미</h2>
        <p class="cover-quote">뜻하지 않은 현상에 많은 의미를 담아본다.</p>
        <p class="cover-wish">고생한 당신의 2026년을 잘 보내주시기를...</p>
        <a class="cover-link" href="gallery.html">포토 갤러리 &rarr;</a>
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
        <a href="activities.html">
          <figure>
            <div class="act-mini-thumb">
              <img src="assets/img/act-1000days-group.jpg" alt="‘국민과 함께 한 1000일’ 케이크 앞에서 인천광역시당 당원들이 기념촬영한 모습" width="1200" height="800">
            </div>
            <figcaption class="act-mini-cap">1000일 단체사진</figcaption>
          </figure>
        </a>
        <a href="activities.html">
          <figure>
            <div class="act-mini-thumb act-mini-thumb--top">
              <img src="assets/img/act-candle.jpg" alt="‘차블리’ 차규근 의원님과 ‘내란동조 조희대 탄핵하라!’ 손팻말을 들고 촛불 집회에 참석한 모습" width="1020" height="1200" loading="lazy">
            </div>
            <figcaption class="act-mini-cap">‘차블리’ 차규근 의원님과 촛불 집회</figcaption>
          </figure>
        </a>
        <a href="activities.html">
          <figure>
            <div class="act-mini-thumb">
              <img src="assets/img/act-1000days-cake.jpg" alt="‘국민과 함께 한 1000일’ 현수막 앞에서 케이크를 자르는 모습" width="1200" height="800" loading="lazy">
            </div>
            <figcaption class="act-mini-cap">1000일 케이크 커팅</figcaption>
          </figure>
        </a>
        <a href="activities.html">
          <figure>
            <div class="act-mini-thumb act-mini-thumb--top">
              <img src="assets/img/act-chokuk.jpg" alt="1000일 행사장에서 조국 원장님과 함께한 기념사진" width="1071" height="1200" loading="lazy">
            </div>
            <figcaption class="act-mini-cap">조국 원장님과 기념사진</figcaption>
          </figure>
        </a>
      </div>
    </section>

    <section class="section" aria-labelledby="pages-title">
      <div class="sec-head">
        <div>
          <p class="label">FEATURED THIS MONTH</p>
          <h2 class="sec-title" id="pages-title">이달의 지면</h2>
        </div>
      </div>
      <div class="rows">
        <a class="row" href="news.html">
          <figure class="thumb"><img src="assets/img/news-michu-1.jpg" alt="미추홀구 신청사 건립 주민설명회 장면" loading="lazy"></figure>
          <div class="row-body">
            <p class="label">이슈 &amp; 뉴스 &middot; 미추홀구 &middot; 인천시당</p>
            <h3 class="row-title">신청사 설계안 공개, 구의회는 난임시술비 2억 원 증액</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
        <a class="row" href="policy.html">
          <figure class="thumb"><img src="assets/img/card-road2-1.jpg" alt="미추홀 도로안전 리포트 No.2 카드뉴스 표지" loading="lazy"></figure>
          <div class="row-body">
            <p class="label">정책 &amp; 칼럼 &middot; 카드뉴스 &middot; 현장 노트</p>
            <h3 class="row-title">도로안전 리포트 No.1&middot;No.2 &mdash; 카드 15장과 현장 노트 20편</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
        <a class="row" href="history.html">
          <figure class="thumb"><img src="assets/img/yeosu-ep1-photo1.jpg" alt="여수·순천 10·19사건 당시 검거된 사람들 (한국민족문화대백과사전)" width="699" height="1200" loading="lazy"></figure>
          <div class="row-body">
            <p class="label">{_EP_LABEL}</p>
            <h3 class="row-title">{_EP_TITLE}</h3>
            <p class="row-dek">여순 10·19, 기억과 기록 &mdash; 확인된 자료로 다시 읽는 연재</p>
            <p class="row-go">읽기 &rarr;</p>
            <p class="row-credit">사진 한국민족문화대백과사전 (저작권 중앙일보, 공공누리 제0유형)</p>
          </div>
        </a>
        <a class="row" href="solidarity.html">
          <figure class="thumb"><img src="assets/img/solidarity-uribyeol.jpg?v=20261206" alt="여아 공동생활가정 우리별 축복식에서 사제단이 기념촬영하는 장면" loading="lazy"></figure>
          <div class="row-body">
            <p class="label">연대 &amp; 나눔 &middot; 시리즈 1편 &middot; 우리별</p>
            <h3 class="row-title">퇴소하는 아이들을 위한 집, 용현동 ‘우리별’</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
      </div>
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
    </div>"""

# 표지 본문 + 한 줄 리뷰 — index.html(루트 표지·vol.01 표지)에만 붙인다.
INDEX_BODY_FULL = INDEX_BODY + REVIEW_SECTION

# --------------------------------------------------------------------------
# 이슈 & 뉴스
# --------------------------------------------------------------------------
ONGOING_HTML = "".join(_ongoing_block(o) for o in ONGOING_FEATURES)
BRIEF_HTML = "".join(_brief_block(b) for b in ONGOING_BRIEFS)
ARCHIVE_HTML = "\n".join(_archive_figure(w) for w in ARCHIVE_FEATURED)
PARTY_HTML = "".join(_link_row(i) for i in ARCHIVE_PARTY)
LOCAL_HTML = "".join(_link_row(i) for i in ARCHIVE_LOCAL)
CAL_HTML = "\n".join(_cal_card(e) for e in UPCOMING)

NEWS_BODY = f"""    <div class="page-head">
      <p class="label">ISSUE &amp; NEWS &middot; 12월호</p>
      <h1>이슈 &amp; 뉴스</h1>
      <p class="lead">기사 원문은 옮기지 않고 제목&middot;요약&middot;출처&middot;원문 링크로 두었습니다.</p>
    </div>

    <section class="section" id="ongoing" aria-labelledby="ongoing-title">
      <div class="sec-head">
        <div>
          <h2 class="sec-title sec-title--en" id="ongoing-title">FOLLOW-UP</h2>
        </div>
      </div>
{ONGOING_HTML}{BRIEF_HTML}    </section>

    <section class="section" id="archive" aria-labelledby="archive-title">
      <div class="sec-head">
        <div>
          <h2 class="sec-title sec-title--en" id="archive-title">ARCHIVE</h2>
        </div>
        <a class="more" href="https://rebuildingkoreaparty.kr/media/webzine" target="_blank" rel="noopener">조국혁신당 웹자보 전체 &rarr;</a>
      </div>
      <p class="sec-lead">중앙당 웹자보와 보도자료는 보고 자료로 모읍니다. 이번 호에는 대표 다섯 건만 이미지로 싣고, 나머지는 목록으로 두었습니다. 이미지를 누르면 크게 볼 수 있습니다.</p>
      <div class="wz-grid arch-grid">
{ARCHIVE_HTML}      </div>
      <div class="arch-cols">
        <div>
          <h3 class="mini">중앙당 웹자보&middot;보도자료</h3>
          <ul class="links">
{PARTY_HTML}          </ul>
        </div>
        <div>
          <h3 class="mini">지역 보도&middot;기고</h3>
          <ul class="links">
{LOCAL_HTML}          </ul>
        </div>
      </div>
    </section>

    <section class="section" id="upcoming" aria-labelledby="upcoming-title">
      <div class="sec-head">
        <div>
          <p class="label">CALENDAR &middot; 12.15 이후</p>
          <h2 class="sec-title" id="upcoming-title">다가오는 일정</h2>
        </div>
        <p class="sec-note">지난 일정은 싣지 않습니다.<br>날짜&middot;장소&middot;요금은 각 기관이 공개한 값입니다.</p>
      </div>
      <p class="sec-lead">발행일 12월 15일 이후에 문을 여는 전시&middot;공연&middot;프로그램만 골랐습니다. 바뀔 수 있으니 방문 전에 각 기관에 확인하세요.</p>
      <div class="cal-grid">
{CAL_HTML}      </div>
    </section>

    <p class="notice">확인 기준일 2026년 12월 8일. 당 소식은 조국혁신당 공식 홈페이지, 지역 소식은 미추홀구의회 보도자료와 해당 언론사 보도, 일정은 각 기관 누리집에서 확인했습니다. 신청사 조감도는 미추홀구가 제공한 보도사진이고, 황룡빌딩 현장 사진은 경기일보가 2024년 12월 31일 촬영한 보도사진입니다. 카드뉴스와 현장 노트 전문은 <a href="policy.html">정책 &amp; 칼럼</a> 지면에 있습니다.</p>"""


# --------------------------------------------------------------------------
# 정책 & 칼럼
# --------------------------------------------------------------------------
ROAD_TEXT = """<p><strong>미추홀 도로안전 리포트 No.1 「빙판길 위, 그리고 땅 아래」</strong><br>미추홀구 도로 안전, 얼마나 대비돼 있을까요?</p>
        <h3 class="sub">1. 먼저 우리 구를 숫자로 봅니다</h3>
        <p>미추홀구 주민 418,211명, 평균연령 45.9세. 65세 이상 비율(동별): 문학동 18.8% &middot; 학익동 19.6% &middot; 용현동 21.5% &middot; 숭의동 22.8% &middot; 주안동 23.4% &middot; 관교동 27.0%. 같은 빙판도 누구에게는 불편이고, 누구에게는 골절입니다.</p>
        <h3 class="sub">2. 땅 아래는 어떨까요?</h3>
        <p>인천 땅꺼짐 61건(2018~2026.4), 그중 미추홀구 3건. 원인(인천 61건): 하수관 손상 16 &middot; 상수관 손상 8 &middot; 다짐 불량 13 &middot; 굴착공사 부실 2 &middot; 기타 22. 인천 하수관 55.4%는 설치 20년 초과입니다. 건수가 적어도 점검이 필요한 이유입니다.</p>
        <p>(쉬운 말) 땅꺼짐(싱크홀)은 땅속 빈 공간 때문에 땅이 갑자기 꺼지는 현상입니다.</p>
        <h3 class="sub">3. 다른 곳은 이미 움직이고 있습니다</h3>
        <p>인천시: GPR로 도로 229km 탐사(2026.5~11, 구청 요청지 포함). 연수구: AI+GPR 자체 점검 체계 구축 발표(2026.2). 서울 중구: 73개 구간 41.8km 망속 점검, 통학로 포함. 관악구: 도로열선 설치 위치를 지도로 공개.</p>
        <p>(쉬운 말) GPR(지표투과레이더)은 땅속을 엑스레이처럼 찍어 빈 공간을 찾는 장비입니다.</p>
        <h3 class="sub">4. 신기술: 땅속을 보는 레이더(GPR)</h3>
        <p>도로를 파지 않고 땅속을 찍어 빈 공간(공동)을 찾습니다. 지하 약 2m까지는 80~90% 이상 정확도이고, 더 깊은 곳은 한계가 있습니다. 메운 뒤 다시 꺼진 곳이 서울에서 11곳 확인됐습니다. 그래서 이어져야 합니다: 탐사 &rarr; 복구 &rarr; 재점검 &rarr; 공개.</p>
        <h3 class="sub">5. 그럼 미추홀구는?</h3>
        <p><strong>확인된 것</strong>: 인천 땅꺼짐 3건(2018~2026.4) &middot; 도로열선 3곳과 자동 염수분사 1곳 설치, 3곳 추가 계획(2024.11 구 발표) &middot; 11/27 경찰과 폭설&middot;결빙 합동훈련.</p>
        <p><strong>공개 자료에서 확인되지 않은 것</strong>: 열선&middot;염수분사 설치 위치와 가동 기준 &middot; 2025년 이후 추가 설치 현황 &middot; 정기적인 지반(GPR) 점검 계획과 결과 &middot; 인천시 공동탐사에 요청한 구간.</p>
        <p>&lsquo;확인 안 됨&rsquo;은 &lsquo;안 한다&rsquo;가 아닙니다. 그래서 정보공개를 청구합니다. (정보공개청구: 공공기관 자료를 국민이 공식 요청해 받는 제도)</p>
        <h3 class="sub">6. 세 가지를 요청합니다</h3>
        <p>① 점검 계획과 결과를 주민에게 공개 ② 열선&middot;염수분사 위치와 가동 기준을 지도로 공개 ③ 인천시 공동탐사에 통학로&middot;노후 하수관&middot;공사장 주변부터 요청.</p>
        <h3 class="sub">같이 풀어요</h3>
        <p>우리 동네에서 겨울에 가장 미끄러운 길은 어디인가요? 댓글로 알려주세요.</p>
        <p class="srcline">출처: 경인일보 2026.4.15 &middot; 경인매일 2024.11.26 &middot; 뉴스타운 2026.11.27 &middot; 서울시 설명자료 2025 &middot; 서울신문 2026.11.4 &middot; 인천시 4.27 &middot; 아시아경제 2.24 &middot; 연합뉴스 11.12 &middot; 세계일보 4.26(2026) &middot; 행정안전부 주민등록 인구통계 2026.6(법정동 기준) &middot; 확인 2026.12.4</p>"""

RIGHTS_TEXT = """<p><strong>1장 — 예술인 공제사업</strong><br>예술인 공제사업이 출범했습니다. 첫 상품은 예술사업자를 위한 것입니다.</p>
        <p>예술인 1인 평균 연 소득은 1,055만 원입니다(2023년 한 해 창작활동 소득 기준). 소득이 불규칙한 프리랜서 예술인에게 은행 문턱은 높습니다. 재단 융자를 받은 예술인은 올해 상반기에만 2,596명(232억 원)으로, 지난해 한 해(2,015명&middot;180억 원)를 반년 만에 넘었습니다.</p>
        <p><strong>2장 — 예술활동증명</strong><br>예술활동증명은 신청부터 심의 종료까지 10~15주 이상 걸립니다(한국예술인복지재단 접수 안내, 2026.11.28 기준). 누적 완료자는 201,544명(2025년 12월 4주 기준)입니다. 신청은 예술인경력정보시스템(kawfartist.kr)에서 합니다.</p>
        <p><strong>3장 — 2027 인천 예술창작지원</strong><br>접수는 12월 1일 10:00부터 12월 23일 17:59까지, 국가문화예술지원시스템(NCAS) 온라인 접수입니다. 12월 15~18일에는 인천아트플랫폼 A동 1층에 안내 창구가 열립니다.</p>
        <p class="srcline">카드마다 숫자의 출처와 확인 날짜(2026.11.29 기준)를 표시했습니다.</p>"""

def _card_btn(group: str, i: int, total: int, img: str, alt: str,
              w: int = 720, h: int = 900) -> str:
    return f"""          <button type="button" data-gallery="{group}" data-src="assets/img/{img}" data-alt="{alt}">
            <img src="assets/img/{img}" alt="{alt}" loading="lazy" width="{w}" height="{h}">
            <span class="gnum">{i} / {total}</span>
          </button>"""


ROAD_CARDS = "\n".join([
    _card_btn("road", 1, 7, "card-road-1.jpg", "1/7 빙판길 위, 그리고 땅 아래 — 표지"),
    _card_btn("road", 2, 7, "card-road-2.jpg", "2/7 먼저 우리 구를 숫자로 봅니다"),
    _card_btn("road", 3, 7, "card-road-3.jpg", "3/7 땅 아래는 어떨까요?"),
    _card_btn("road", 4, 7, "card-road-4.jpg", "4/7 다른 곳은 이미 움직이고 있습니다"),
    _card_btn("road", 5, 7, "card-road-5.jpg", "5/7 신기술: 땅속을 보는 레이더(GPR)"),
    _card_btn("road", 6, 7, "card-road-6.jpg", "6/7 그럼 미추홀구는?"),
    _card_btn("road", 7, 7, "card-road-7.jpg", "7/7 세 가지를 요청합니다"),
])
ROAD2_TEXT = """<p><strong>미추홀 도로안전 리포트 No.2 「열선, 염수분사, 방빙포장」</strong><br>블랙아이스를 막는 세 가지 방법, 우리 동네엔 무엇이 맞을까요?</p>
        <p>어디에 무엇이 맞는지, 근거와 함께 비교해 봅니다.</p>
        <h3 class="sub">2장 — 블랙아이스, 얼마나 위험할까요?</h3>
        <p>(쉬운 말) 블랙아이스: 도로 위에 아주 얇게 언 얼음. 도로색과 같아 눈에 잘 안 보여요.</p>
        <p>전국 결빙 교통사고(2019~2023, 5년): 3,944건 사고 &middot; 95명 사망 &middot; 6,589명 부상.</p>
        <p>위험이 커지는 곳: 터널 출입구 &middot; 교량 &middot; 경사로 &middot; 커브 &middot; 그늘진 곳 &middot; 합류 구간(행안부가 꼽은 결빙 취약 구간).</p>
        <p>생기는 때: 노면 온도가 기온보다 2~3&deg;C 낮을 때, 비나 서리가 닿자마자 얼어붙어요.</p>
        <p class="srcline">출처: 행정안전부 2025.2.11 &middot; 아시아경제 2025.1.21 &middot; 확인 2026.12.4</p>
        <h3 class="sub">3장 — ① 도로열선, 전기선으로 녹입니다</h3>
        <p>(쉬운 말) 도로열선: 도로 아래 깐 전기선이 눈&middot;얼음을 녹이는 시설.</p>
        <p>어떻게: 포장 7cm 아래 전열선과 센서. 눈이나 결빙을 감지하면 자동으로 가열해요.</p>
        <p>어울리는 곳: 제설차가 들어가기 어려운 급경사지, 통학로(관악구&middot;성동구&middot;서대문구 사례).</p>
        <p>비용(인천 중구 사례): 12곳 1.4km에 25억 원(국비 10억 포함). 1km당 약 18억 원으로 환산돼요.</p>
        <p>주의(인천 동구 사례): 열선을 묻은 지 한 달 만에 하수관 공사로 열선이 잘렸어요(2024). 공사 일정 공유가 필요해요.</p>
        <p class="srcline">출처: 경기일보 2024.12.23 &middot; 인천일보 2024.11.19 &middot; 서울시 &middot; 확인 2026.12.4</p>
        <h3 class="sub">4장 — ② 자동 염수분사, 소금물을 뿌립니다</h3>
        <p>(쉬운 말) 염수분사: 도로 가장자리 노즐에서 소금물을 자동으로 뿌려 얼지 않게 하는 방법.</p>
        <p>어떻게: 눈&middot;결빙을 감지해 자동으로, 또는 상황실에서 CCTV를 보고 원격으로 작동해요.</p>
        <p>사례: 용인 수지구 통학로 500m에 노즐 51개(10m 간격), 올해 2월 첫 눈에 정상 가동. 수원시 373곳 설치(열선은 21곳, 958m).</p>
        <p>아직 확인 못 한 것: 구간당 비용, 효과가 얼마나 지속되는지 비교할 수 있는 공개 수치는 찾지 못했어요. 정보공개로 확인할 항목이에요.</p>
        <p class="srcline">출처: 쿠키뉴스 2026.2.3 &middot; 뉴스핌 2026.10.19 &middot; 아시아타임즈 2026.11.27 &middot; 확인 2026.12.4</p>
        <h3 class="sub">5장 — ③ 방빙포장, 얼지 않게 만든 도로</h3>
        <p>(쉬운 말) 방빙(결빙방지)포장: 아스팔트에 잘 얼지 않게 하는 첨가제를 섞어 까는 포장.</p>
        <p>어울리는 곳: 열선&middot;염수분사 같은 설비를 놓기 어려운 결빙 취약구간(서울시 설명).</p>
        <p>지금 어디까지? 관악구가 솔밭로 등 2곳에서 시범 중(2025.11). 효과가 입증되면 늘릴 계획이에요. 시범비 2억 원(특별교부세, 2025).</p>
        <p>정부도 준비 중: 행안부는 결빙을 늦추는 포장 기술 개발과 설계 단계부터 미끄럼 방지를 반영하겠다고 밝혔어요(2025.2).</p>
        <p>아직 확인 못 한 것: 효과 수치와 지속 기간은 공개 자료에서 찾지 못했어요. 시범 결과를 지켜봐야 해요.</p>
        <p class="srcline">출처: 서울시 2020 &middot; 서울신문 2025.11.20 &middot; 아시아경제 2025.1.21&middot;2.11 &middot; 확인 2026.12.4</p>
        <h3 class="sub">6장 — 한눈에 비교</h3>
        <p><strong>도로열선</strong> &mdash; 방식: 전기로 녹임 &middot; 어울리는 곳: 짧은 급경사&middot;통학로 &middot; 확인된 한계: 비용 큼, 공사 충돌 &middot; 확인된 사례: 인천 중구&middot;관악구 등</p>
        <p><strong>염수분사</strong> &mdash; 방식: 소금물을 뿌림 &middot; 어울리는 곳: 고갯길&middot;긴 구간&middot;통학로 &middot; 확인된 한계: 비용&middot;효과 수치 미확인 &middot; 확인된 사례: 용인&middot;수원 등</p>
        <p><strong>방빙포장</strong> &mdash; 방식: 얼지 않는 포장 &middot; 어울리는 곳: 설비가 어려운 취약구간 &middot; 확인된 한계: 효과 검증 중 &middot; 확인된 사례: 관악구 시범</p>
        <p>제안: 정답은 하나가 아니라 &lsquo;구간별 선택&rsquo;. 경사&middot;길이&middot;보행자 수로 골라요.</p>
        <p class="srcline">위 3~5번 카드의 근거를 비교표로 정리 &middot; 확인 2026.12.4</p>
        <h3 class="sub">7장 — 다른 곳은 어떻게 하고 있을까요?</h3>
        <p>광진구: 열선 72곳(통학로 보도 590m 포함). 성동구: 열선 51곳, 9.44km(2024년까지). 관악구: 열선 15.7km, 위치 지도 공개. 인천 중구: 열선 12곳, 1.4km(2024). 수원시: 염수분사 373곳 &middot; 열선 21곳(958m).</p>
        <p>미추홀구: 열선 3곳 &middot; 염수분사 1곳(2024.11 구 발표), 염수분사 3곳 추가 계획.</p>
        <p>&lsquo;곳&rsquo; 수만으로는 비교가 어려워요. 연장(km)&middot;위치&middot;가동 기준이 공개돼야 비교할 수 있어요.</p>
        <p class="srcline">출처: 헤럴드경제 &middot; 경향신문 &middot; 경기일보 &middot; 아시아타임즈 &middot; 경인매일 &middot; 확인 2026.12.4</p>
        <h3 class="sub">8장 — 함께 정해요, 세 가지를 제안합니다</h3>
        <p>① 열선&middot;염수분사의 위치, 연장, 가동 기준을 지도로 공개(관악구 사례) ② 설치 우선순위 기준 공개 &mdash; 경사 &middot; 그늘 &middot; 통학로 &middot; 사고 &middot; 주민 제보 ③ 하수관&middot;지반 점검과 열선 공사 일정 공유(인천 동구 사례).</p>
        <p>같이 풀어요: 우리 동네에서 열선이나 염수분사가 가장 급한 길은 어디인가요? 경사&middot;그늘&middot;통학로 중 어떤 곳인지 댓글로 알려주세요.</p>"""

ROAD2_CARDS = "\n".join([
    _card_btn("road2", 1, 8, "card-road2-1.jpg", "1/8 열선, 염수분사, 방빙포장 &mdash; 표지", 1080, 1350),
    _card_btn("road2", 2, 8, "card-road2-2.jpg", "2/8 블랙아이스, 얼마나 위험할까요?", 1080, 1350),
    _card_btn("road2", 3, 8, "card-road2-3.jpg", "3/8 ① 도로열선 &mdash; 전기선으로 녹입니다", 1080, 1350),
    _card_btn("road2", 4, 8, "card-road2-4.jpg", "4/8 ② 자동 염수분사 &mdash; 소금물을 뿌립니다", 1080, 1350),
    _card_btn("road2", 5, 8, "card-road2-5.jpg", "5/8 ③ 방빙포장 &mdash; 얼지 않게 만든 도로", 1080, 1350),
    _card_btn("road2", 6, 8, "card-road2-6.jpg", "6/8 한눈에 비교", 1080, 1350),
    _card_btn("road2", 7, 8, "card-road2-7.jpg", "7/8 다른 곳은 어떻게 하고 있을까요?", 1080, 1350),
    _card_btn("road2", 8, 8, "card-road2-8.jpg", "8/8 함께 정해요, 세 가지를 제안합니다", 1080, 1350),
])
RIGHTS_CARDS = "\n".join([
    _card_btn("rights", 1, 3, "card-rights-1.jpg", "1/3 예술인 공제사업 출범"),
    _card_btn("rights", 2, 3, "card-rights-2.jpg", "2/3 복지의 출발점, 예술활동증명"),
    _card_btn("rights", 3, 3, "card-rights-3.jpg", "3/3 2027 인천 예술창작지원"),
])

# 지역문화진흥법 3장 — 발행인이 2026-12-14 보낸 카드뉴스.
# 올린 순서(2/3, 1/3, 3/3)와 상관없이 카드에 적힌 번호대로 1/3 → 2/3 → 3/3 로 둔다.
LOCALCULTURE_CARDS = "\n".join([
    _card_btn("localculture", 1, 3, "card-localculture-1.jpg",
              "1/3 문체부가 5년짜리 지역문화 계획을 발표했어요 &mdash; 16개", 1080, 1350),
    _card_btn("localculture", 2, 3, "card-localculture-2.jpg",
              "2/3 지역문화는 국가와 지자체의 책무예요 &mdash; 5년마다", 1080, 1350),
    _card_btn("localculture", 3, 3, "card-localculture-3.jpg",
              "3/3 구청장도 지역문화 시행계획을 세워야 해요 &mdash; 2021년", 1080, 1350),
])
LOCALCULTURE_TEXT = """<h3 class="sub">1장 &mdash; 현안, 문체부가 5년짜리 지역문화 계획을 발표했어요</h3>
        <p><strong>16개</strong><br>제3차 지역문화진흥기본계획의 핵심 과제</p>
        <p>2026~2030년 &middot; 4대 전략 &middot; 문체부 2026.9.15 발표</p>
        <p><strong>핵심</strong> 기초지자체가 &lsquo;문화기본권 보장계획&rsquo;을 세우면, 중앙&middot;광역&middot;기초가 다년도 협약을 맺고 사업을 해요.</p>
        <p><strong>사람</strong> 지역문화기획자를 키우고, 예술인의 경력을 인정해 일자리를 연결하는 데이터베이스도 만들어요.</p>
        <p><strong>강화영의 한마디</strong><br>지역문화의 5년 계획이 나왔습니다. 그 계획에 미추홀 주민의 목소리가 담길 수 있을까요?</p>
        <p class="srcline">출처: 문체부 제3차 지역문화진흥기본계획(2026.9.15 발표) &middot; 뉴스핌 2026.9.15 &middot; 확인 2026.12.2</p>
        <h3 class="sub">2장 &mdash; 제도, 지역문화는 국가와 지자체의 책무예요</h3>
        <p><strong>5년마다</strong><br>기본계획과 시행계획을 세우는 주기</p>
        <p>지역문화진흥법 제6조 제1항 &middot; 제4항</p>
        <p><strong>법</strong> 목적은 지역 간 문화격차 해소예요(제1조). 국가와 지자체는 지역문화 정책을 세우고 지원해야 해요(제4조).</p>
        <p><strong>재원</strong> 지자체의 장은 시행계획을 5년마다 세워야 해요(제6조). 지역문화진흥기금은 &lsquo;설치할 수 있다&rsquo;는 임의 규정이라 문체부가 의무화를 검토하기로 했어요(제22조).</p>
        <p><strong>강화영의 한마디</strong><br>법의 목적은 지역 간 문화격차 해소입니다. 그 목적이 현실이 되려면 기금이 선택이 아닌 의무여야 하는지 따져볼 일입니다.</p>
        <p class="srcline">출처: 지역문화진흥법 제1조&middot;제4조&middot;제6조&middot;제22조 &middot; 뉴스핌 2026.9.15 &middot; 확인 2026.12.2</p>
        <h3 class="sub">3장 &mdash; 적용, 구청장도 지역문화 시행계획을 세워야 해요</h3>
        <p><strong>2021년</strong><br>미추홀구 문화예술진흥 조례의 마지막 개정</p>
        <p>인천광역시 미추홀구조례 제1663호 &middot; 2021.8.2 시행</p>
        <p><strong>시행령</strong> 시장&middot;군수&middot;구청장은 기본계획과 시&middot;도 시행계획을 반영해 구의 시행계획을 세우고, 시&middot;도지사에게 제출해야 해요(시행령 제4조).</p>
        <p><strong>조례</strong> 구 문화예술진흥 조례는 문화예술진흥법과 지역문화진흥법에 근거해요. 조문에 &lsquo;문화권&rsquo;과 &lsquo;시행계획&rsquo;이라는 말은 나오지 않아요.</p>
        <p><strong>강화영의 한마디</strong><br>구청장은 법령상 구의 지역문화 시행계획을 세워야 합니다. 미추홀구의 계획이 무엇인지 주민이 물을 수 있어야 합니다.</p>
        <p class="srcline">출처: 지역문화진흥법 시행령 제4조 &middot; 미추홀구 문화예술진흥 조례(2021.8.2 개정) &middot; 확인 2026.12.2</p>"""

# 현안 7장 — 발행인이 2026-12-14 보낸 `2027 미추홀구 예산·현안` 카드뉴스(1:1 정사각형).
# 카드에 적힌 번호대로 1/7 → 7/7 로 둔다.
ISSUE_CARDS = "\n".join([
    _card_btn("issue", 1, 7, "card-issue-1.jpg",
              "1/7 2027년 예산, 핵심만 쏙 &mdash; 표지", 1080, 1080),
    _card_btn("issue", 2, 7, "card-issue-2.jpg",
              "2/7 01 규모 &mdash; 1조 2,526억 원", 1080, 1080),
    _card_btn("issue", 3, 7, "card-issue-3.jpg",
              "3/7 02 어디에 쓰나 &mdash; 예산 10칸 중 7칸은 복지", 1080, 1080),
    _card_btn("issue", 4, 7, "card-issue-4.jpg",
              "4/7 03 재정 체력 &mdash; 스스로 버는 돈은 단 12.26%", 1080, 1080),
    _card_btn("issue", 5, 7, "card-issue-5.jpg",
              "5/7 04 현안① 신청사 &mdash; 2027년 4월 착공", 1080, 1080),
    _card_btn("issue", 6, 7, "card-issue-6.jpg",
              "6/7 05 현안② 갈등 관리 &mdash; 주민 갈등, 사전에 푼다", 1080, 1080),
    _card_btn("issue", 7, 7, "card-issue-7.jpg",
              "7/7 06 2027 예산 원칙 &mdash; 선택과 집중으로 편성", 1080, 1080),
])
ISSUE_TEXT = """<h3 class="sub">1장 &mdash; 표지, 2027년 예산, 핵심만 쏙</h3>
        <p>미추홀구 현안 카드뉴스</p>
        <p><strong>2027년 예산, 핵심만 쏙</strong></p>
        <p>총 1조 2,526억 원, 지금은 구의회 심의 중</p>
        <p class="srcline">자료: 미추홀구의회 보도(2026.11.19) &middot; 12.12 기준 확인 &middot; 1/7</p>
        <h3 class="sub">2장 &mdash; 01 규모, 1조 2,526억 원</h3>
        <p><strong>1조 2,526억 원</strong><br>올해보다 8.6% 늘어난 2027년 예산안</p>
        <p>11.19 정례회 개회 &middot; 지금 구의회 심의 중 &middot; 12.18 폐회 예정</p>
        <p>최종 확정 소식은 12월 12일 기준 확인되지 않았어요.</p>
        <p class="srcline">자료: 미추홀구의회 정례회 보도(2026.11.19) &middot; 2/7</p>
        <h3 class="sub">3장 &mdash; 02 어디에 쓰나, 예산 10칸 중 7칸은 복지</h3>
        <p><strong>예산 10칸 중 7칸은 복지</strong><br>복지 8,343억 원(전체의 72%) 중 주요 항목</p>
        <p>노인복지 3,140억 &middot; 기초생활보장 1,586억 &middot; 보육 1,398억 &middot; 취약계층 지원 1,350억</p>
        <p>&#8251; 2026년 예산안 기준이에요. 2027년 분야별 내역은 아직 확인되지 않았어요.</p>
        <p class="srcline">자료: 인천투데이(2025.11.25 &middot; 2026년 예산안 기준) &middot; 3/7</p>
        <h3 class="sub">4장 &mdash; 03 재정 체력, 스스로 버는 돈은 단 12.26%</h3>
        <p><strong>스스로 버는 돈은 단 12.26%</strong></p>
        <p>자체수입 12.26% &middot; 나머지는 국&middot;시비&middot;교부금 등</p>
        <p>인천 8개 구 중 가장 낮은 수준(2026년) &middot; 1996년 60.2% &rarr; 최근 10%대로 하락</p>
        <p>원인: 인구&middot;상권의 신도시 이동, 복지 대상자 많음</p>
        <p class="srcline">자료: 인천일보(2026.10) &middot; 경기일보(2026.2.23) &middot; 4/7</p>
        <h3 class="sub">5장 &mdash; 04 현안① 신청사, 지상 7층 복합청사 2027년 4월 착공</h3>
        <p><strong>지상 7층 복합청사 2027년 4월 착공</strong></p>
        <p>지하 1층~지상 7층 &middot; 연면적 3만 5,200&#13217;</p>
        <p>그림 표기: 열린 광장 &middot; 지하 1층 &middot; 약 700대</p>
        <p>2026.12 수련관 해체 &middot; 2027.4 본공사 착공 &middot; 2029년 준공&middot;이전 &middot; 2030년 주변 정비</p>
        <p>사업비는 (주)DCRE가 기부채납 방식으로 부담해요. 당초 협약은 800억 원이었고, 확대된 규모의 최종 사업비는 이번 보도에서 확인되지 않았어요.</p>
        <p class="srcline">자료: 라이브뉴스&middot;CNB뉴스(2026.12.4~6 주민설명회) &middot; 5/7</p>
        <h3 class="sub">6장 &mdash; 05 현안② 갈등 관리, 주민 갈등 사전에 푼다</h3>
        <p><strong>주민 갈등, 사전에 푼다</strong></p>
        <p><strong>도화동 데이터센터</strong> &mdash; 우리: 전자파&middot;진동&middot;소음 &middot; 대응: 민관협의체에서 측정&middot;안전 대책 논의 중</p>
        <p><strong>숭의동 장례식장</strong> &mdash; 우리: 주거환경 침해 &middot; 대응: 사업자&middot;주민 직접 대화 채널 유지</p>
        <p>허가 전 &lsquo;사전예고제&rsquo;와 &lsquo;갈등조정 공론화&rsquo;를 제도화하겠다는 구상</p>
        <p class="srcline">자료: 서울신문(2026.8.27) &middot; 중도일보(2026.11.3) &middot; 6/7</p>
        <h3 class="sub">7장 &mdash; 06 2027 예산 원칙, &lsquo;선택과 집중&rsquo;으로 편성</h3>
        <p><strong>&lsquo;선택과 집중&rsquo;으로 편성</strong></p>
        <p><strong>먼저 챙긴다</strong> &mdash; 취약계층 지원 &middot; 일자리 &middot; 생활안전 &middot; 보육&middot;교육</p>
        <p><strong>원점 재검토</strong> &mdash; 성과 미흡 &middot; 중복 &middot; 일회성 사업</p>
        <p>주민참여예산 &middot; 공원 8곳 정비에 4.3억 원</p>
        <p>아직 확정 전이에요. 구의회 의결(12월 18일 폐회 예정) 후 확정됩니다.</p>
        <p class="srcline">자료: 중도일보(2026.11.3 &middot; 12.7) &middot; 7/7</p>"""

def _para_html(p: str) -> str:
    """글 한 문단. 원문의 줄바꿈은 <br>로 살린다."""
    return "<p>" + "<br>".join(p.split("\n")) + "</p>"


NOTES_HTML = "\n".join(
    f"""        <details class="note">
          <summary><span class="n">노트 {n['num']}</span><span class="t">{n['title']}</span><span class="d">{n['date']}</span></summary>
          <div class="note-body">
            {"".join(_para_html(p) for p in n['paras'])}
            <p class="srcline">현장 노트 &middot; <a href="{n['url']}" target="_blank" rel="noopener">네이버 블로그 원문</a></p>
          </div>
        </details>"""
    for n in sorted(NOTES, key=lambda x: -x["num"])
)

POLICY_BODY = f"""    <div class="page-head">
      <p class="label">POLICY &amp; COLUMN &middot; 12월호</p>
      <h1>정책 &amp; 칼럼</h1>
    </div>

    <nav class="jump" aria-label="이 지면의 갈래">
      <a href="#cards">카드뉴스</a>
      <a href="#columns">언론 기고</a>
      <a href="#notes">현장 노트</a>
      <a href="#videos">영상</a>
    </nav>

    <section class="cards-block" id="cards">
    <nav class="ep-tabs cat-tabs" aria-label="카드뉴스 분류별로 보기">
      <p class="tabs-title">카드뉴스 &middot; 분류별로 보기</p>
      <div class="ep-tab-row">
        <a class="ep-tab is-active" href="#cat-safety" data-cat-tab="safety" aria-current="true">
          <span class="tab-no">안전</span>
          <span class="tab-name">도로안전 리포트 No.1 &middot; No.2</span>
        </a>
        <a class="ep-tab" href="#cat-culture" data-cat-tab="culture">
          <span class="tab-no">문화예술</span>
          <span class="tab-name">예술인의 창작권 &middot; 지역문화진흥법</span>
        </a>
        <a class="ep-tab" href="#cat-issue" data-cat-tab="issue">
          <span class="tab-no">현안</span>
          <span class="tab-name">2027 미추홀구 예산&middot;현안</span>
        </a>
      </div>
    </nav>

    <div class="cat-panel is-active" id="cat-safety" data-cat-panel="safety">
    <article class="story">
      <p class="label">CARD NEWS &middot; 안전 &middot; 7장</p>
      <h2 class="story-title">미추홀 도로안전 리포트 No.1 &mdash; 빙판길 위, 그리고 땅 아래</h2>
      <p class="story-dek">겨울 아침 빙판길과 지반침하. 미추홀구가 어디까지 대비했는지, 확인된 자료와 공개 자료에서 확인되지 않은 것을 나눠 7장에 담았습니다.</p>
      <div class="card-gallery" data-cards="road">
{ROAD_CARDS}
      </div>
      <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 7장을 이어서 볼 수 있습니다.</p>
      <details class="story-text">
        <summary>카드에 담은 글 전문 보기</summary>
        <div class="article-body">
        {ROAD_TEXT}
        </div>
      </details>
      <p class="source">출처: 강화영 가치생각 &middot; <a href="{U_ROAD_CARD}" target="_blank" rel="noopener">홈페이지 원문</a> &nbsp;|&nbsp; <a href="{U_ROAD_CARD_BLOG}" target="_blank" rel="noopener">네이버 블로그</a></p>
    </article>

    <article class="story">
      <p class="label">CARD NEWS &middot; 안전 &middot; 8장</p>
      <h2 class="story-title">미추홀 도로안전 리포트 No.2 &mdash; 열선, 염수분사, 방빙포장</h2>
      <p class="story-dek">블랙아이스를 막는 세 가지 방법을 방식&middot;비용&middot;확인된 한계까지 나란히 놓고, 우리 구에 무엇이 맞을지 8장에 담았습니다.</p>
      <div class="card-gallery" data-cards="road2">
{ROAD2_CARDS}
      </div>
      <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 8장을 이어서 볼 수 있습니다.</p>
      <details class="story-text">
        <summary>카드에 담은 글 전문 보기</summary>
        <div class="article-body">
        {ROAD2_TEXT}
        </div>
      </details>
      <p class="source">숫자와 출처는 카드마다 적힌 확인 날짜(2026. 12. 4.)를 따릅니다. &nbsp;|&nbsp; <a href="{U_ROAD2_SHORTS}" target="_blank" rel="noopener">50초 쇼츠로 보기</a></p>
    </article>
    </div>

    <div class="cat-panel" id="cat-culture" data-cat-panel="culture">
    <article class="story">
      <p class="label">CARD NEWS &middot; 예술문화 &middot; 3장</p>
      <h2 class="story-title">예술인의 창작권 &mdash; 예술인 공제사업&middot;활동증명&middot;인천 창작지원</h2>
      <p class="story-dek">평균 연 소득 1,055만 원(2023년 기준)이라는 개인 예술인의 현실에서 출발해 예술인 공제사업, 활동증명 대기, 인천 창작지원까지 세 장에 담았습니다.</p>
      <div class="card-gallery" data-cards="rights">
{RIGHTS_CARDS}
      </div>
      <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 3장을 이어서 볼 수 있습니다.</p>
      <details class="story-text">
        <summary>카드에 담은 글 전문 보기</summary>
        <div class="article-body">
        {RIGHTS_TEXT}
        </div>
      </details>
      <p class="source">출처: 강화영 가치생각 &middot; <a href="{U_RIGHTS_CARD}" target="_blank" rel="noopener">네이버 블로그 원문</a></p>
    </article>

    <article class="story">
      <p class="label">CARD NEWS &middot; 문화예술 &middot; 3장</p>
      <h2 class="story-title">지역문화진흥법 &mdash; 제3차 기본계획&middot;5년 주기&middot;미추홀구 조례</h2>
      <p class="story-dek">문체부가 2026년 9월 15일 제3차 지역문화진흥기본계획(2026~2030)을 발표했습니다. 5년마다 기본계획과 시행계획을 세우는 법의 주기, 구청장의 시행계획 의무, 미추홀구 문화예술진흥 조례의 마지막 개정(2021.8.2)을 세 장에 담았습니다.</p>
      <div class="card-gallery" data-cards="localculture">
{LOCALCULTURE_CARDS}
      </div>
      <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 3장을 이어서 볼 수 있습니다.</p>
      <details class="story-text">
        <summary>카드에 담은 글 전문 보기</summary>
        <div class="article-body">
        {LOCALCULTURE_TEXT}
        </div>
      </details>
      <p class="source">출처: 문체부 제3차 지역문화진흥기본계획(2026.9.15 발표) &middot; 지역문화진흥법 제1조&middot;제4조&middot;제6조&middot;제22조 &middot; 지역문화진흥법 시행령 제4조 &middot; 미추홀구 문화예술진흥 조례(2021.8.2 개정) &middot; 뉴스핌 2026.9.15 &middot; 확인 2026.12.2 &nbsp;|&nbsp; <a href="{U_LOCALCULTURE_SHORTS}" target="_blank" rel="noopener">50초 쇼츠로 보기</a></p>
    </article>
    </div>

    <div class="cat-panel" id="cat-issue" data-cat-panel="issue">
    <article class="story">
      <p class="label">CARD NEWS &middot; 현안 &middot; 7장</p>
      <h2 class="story-title">2027년 미추홀구 예산과 주요 현안 &mdash; 1조 2,526억 원&middot;복지 72%&middot;신청사&middot;갈등 관리</h2>
      <p class="story-dek">1조 2,526억 원 규모 2027년 예산안과 복지 비중, 12.26% 재정 체력, 신청사 착공 일정, 도화&middot;숭의 갈등 관리까지 7장에 담았습니다.</p>
      <div class="card-gallery is-square" data-cards="issue">
{ISSUE_CARDS}
      </div>
      <p class="gallery-hint">카드를 누르면 크게 보기 &middot; 좌우로 넘겨 7장을 이어서 볼 수 있습니다.</p>
      <details class="story-text">
        <summary>카드에 담은 글 전문 보기</summary>
        <div class="article-body">
        {ISSUE_TEXT}
        </div>
      </details>
      <p class="source">출처: 미추홀구의회 보도(2026.11.19) &middot; 인천투데이(2025.11.25) &middot; 인천일보(2026.10) &middot; 경기일보(2026.2.23) &middot; 라이브뉴스&middot;CNB뉴스(2026.12.4~6) &middot; 서울신문(2026.8.27) &middot; 중도일보(2026.11.3&middot;12.7) &middot; 확인 2026.12.12</p>
    </article>
    </div>
    </section>

    <article class="story" id="columns">
      <p class="label">COLUMN &middot; 언론 기고</p>
      <h2 class="story-title">언론사에 기고한 칼럼은 링크로</h2>
      <p class="story-dek">언론사 조회수를 존중해 기고 전문은 매거진에 옮기지 않습니다. 주제만 한 줄로 소개하고, 원문은 언론사에서 봅니다.</p>
      <a class="link-card" href="{U_KCHANNEL}" target="_blank" rel="noopener">
        <figure class="thumb"><img src="assets/img/news-column-1.jpg" alt="K채널 칼럼 필자 강화영" loading="lazy" width="600" height="750"></figure>
        <div>
          <p class="meta">K채널 &middot; 문상수 기자 &middot; 2026.12.05</p>
          <h3>[칼럼] 골목상권이 살아야 지역경제가 산다</h3>
          <p class="summary">고물가와 임대료&middot;인건비 부담, 소비 위축까지 겹친 골목상권의 현실을 짚고 소상공인이 체감할 네 가지 정책을 제안했습니다.</p>
          <p class="src">K채널에서 원문 보기 &rarr;</p>
        </div>
      </a>
    </article>

    <article class="story" id="notes">
      <p class="label">현장 노트 &middot; 20편</p>
      <h2 class="story-title">현장에서 쓴 노트, 2026년 4월에서 5월</h2>
      <p class="story-dek">네이버 블로그에 올린 현장 노트 20편을 매거진으로 옮겼습니다. 제목을 누르면 본문 전체가 펼쳐집니다.</p>
      <div class="note-list">
{NOTES_HTML}
      </div>
    </article>

    <article class="story" id="videos">
      <p class="label">SHORTS</p>
      <h2 class="story-title">50초 쇼츠</h2>
      <div class="video-rows">
        <a class="video-row" href="{U_LOCALCULTURE_SHORTS}" target="_blank" rel="noopener" data-cat="예술문화">
          <figure class="thumb"><img src="assets/img/shorts-localculture.jpg" alt="지역문화진흥법 쇼츠 썸네일" loading="lazy" width="540" height="960"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 예술문화 &middot; 2026.12.14</p>
            <h3>[영상] 지역문화진흥법 &mdash; 50초 쇼츠</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>
        <a class="video-row" href="{U_ROAD2_SHORTS}" target="_blank" rel="noopener" data-cat="안전">
          <figure class="thumb"><img src="assets/img/shorts-road2.jpg" alt="미추홀 도로안전 리포트 No.2 쇼츠 썸네일" loading="lazy" width="540" height="960"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 안전 &middot; 2026.12.12</p>
            <h3>[영상] 미추홀 도로안전 리포트 No.2 &mdash; 열선, 염수분사, 방빙포장</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>
        <a class="video-row" href="{U_ROAD_SHORTS}" target="_blank" rel="noopener" data-cat="안전">
          <figure class="thumb"><img src="assets/img/shorts-road.jpg" alt="미추홀 도로안전 리포트 쇼츠 썸네일" loading="lazy"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 안전 &middot; 2026.12.05</p>
            <h3>[영상] 미추홀 도로안전 리포트 No.1 &mdash; 겨울 아침 빙판길, 그리고 발밑의 땅</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>
        <a class="video-row" href="{U_RIGHTS_SHORTS}" target="_blank" rel="noopener" data-cat="예술문화">
          <figure class="thumb"><img src="assets/img/shorts-rights.jpg" alt="예술인의 창작권 쇼츠 썸네일" loading="lazy"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 예술문화 &middot; 2026.12.01</p>
            <h3>[영상] 예술인의 창작권 &mdash; 50초 쇼츠</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>
      </div>
    </article>

    <p class="notice">카드뉴스와 노트는 원문(홈페이지&middot;블로그)에 실린 그대로 옮겼습니다. 언론사 기고는 링크로만 안내합니다. 숫자와 출처는 각 글에 적힌 확인 날짜를 따릅니다.</p>"""

# --------------------------------------------------------------------------
# 역사 연재 — 여순 10·19, 기억과 기록
# --------------------------------------------------------------------------
_FN = re.compile(r"\[(\d{1,2})\]")
_MK = re.compile(r"\((?:해석|증언|미확인)(?::[^)]*)?\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)
_URL = re.compile(r"https?://[^\s,<]+")


def _inline(text: str, fn: bool = True, url_label: str = None) -> str:
    """원고 문장은 그대로 두고 표시만 입힌다(각주 번호·표식·굵게·링크).

    url_label 을 주면 그 셀의 링크에 보이는 글자만 줄이고, href 와 title 에는
    원문 주소를 그대로 둔다(표 폭을 잡기 위한 표시일 뿐, 데이터는 손대지 않는다).
    """
    t = html.escape(text, quote=False)
    if fn:
        t = _FN.sub(r'<sup class="fn">[\1]</sup>', t)
    t = _MK.sub(lambda m: f'<span class="mk">{m.group(0)}</span>', t)
    t = _BOLD.sub(r"<strong>\1</strong>", t)

    def _a(m):
        url = m.group(0)
        shown = url_label or url
        title = f' title="{url}"' if shown != url else ""
        return f'<a href="{url}" target="_blank" rel="noopener"{title}>{shown}</a>'

    t = _URL.sub(_a, t)
    return t


def _linked(text: str, pairs: list) -> str:
    """원고 글자 가운데 일부만 링크로 감싼다. 나머지 글자는 _inline 그대로 둔다.

    docx 에서 하이퍼링크가 걸린 부분(표의 P1·D7 코드, 표의 '원문', 문단 속 문구)을
    원고 표기 그대로 링크로 되살리기 위한 것이다.
    """
    urls = {}
    for label, url in pairs:
        urls.setdefault(label, url)
    pattern = re.compile("|".join(re.escape(k) for k in sorted(urls, key=len, reverse=True)))
    out, pos = [], 0
    for m in pattern.finditer(text):
        out.append(_inline(text[pos:m.start()], fn=False))
        url = html.escape(urls[m.group(0)], quote=True)
        out.append(
            f'<a href="{url}" target="_blank" rel="noopener">{html.escape(m.group(0))}</a>'
        )
        pos = m.end()
    out.append(_inline(text[pos:], fn=False))
    return "".join(out)


def _tbl(key: str) -> str:
    t = TABLES[key]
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
            first = i == 0 and key in ("sources", "sources2", "chrono")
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
        # 자료마다 출처·저작권 표시가 다를 수 있어 items[].credit 로 덮어쓸 수 있다.
        # (제1편 사진은 credit 키가 없으므로 예전과 같은 문장이 그대로 나온다.)
        cap = f'[{it["name"]}] ' + it.get(
            "credit", "한국민족문화대백과사전 (저작권 중앙일보, 공공누리 제0유형)"
        )
        items.append(
            f'        <figure class="ep-fig">\n'
            f'          <a href="{it["src"]}" data-gallery="ep{ep_no}" data-src="{it["src"]}">'
            f'<img src="{it["src"]}" alt="{it["name"]} (한국민족문화대백과사전)" '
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
        elif kind == "tcap":
            out.append(f'      <p class="tbl-cap">{_inline(b[1], fn=False)}</p>')
        elif kind == "callout":
            out.append(
                f'      <aside class="callout" role="note">\n'
                f'        <p class="callout-title">{_inline(b[1], fn=False)}</p>\n'
                f'        <p class="callout-body">{_inline(b[2], fn=False)}</p>\n'
                f"      </aside>"
            )
        elif kind == "quote":
            out.append(f'      <blockquote><p>{_inline(b[1])}</p></blockquote>')
        elif kind == "ul":
            items = "\n".join(f"        <li>{_inline(x)}</li>" for x in b[1])
            out.append("      <ul>\n" + items + "\n      </ul>")
        elif kind == "figure":
            out.append(_figures(b[1], ep_no))
        elif kind == "fig-note":
            out.append(
                f'      <p class="fig-note">{_inline(FIG_NOTE["text"], fn=False)} &mdash; '
                f'<a href="{FIG_NOTE["href"]}" target="_blank" rel="noopener">'
                f'{FIG_NOTE["link_text"]}</a></p>'
            )
        elif kind == "preview":
            out.append(
                f'      <div class="next-ep">\n'
                f'        <p class="label">{b[2]}</p>\n'
                f'        <p class="next-line">{_inline(b[1])}</p>\n'
                f"      </div>"
            )
        elif kind == "details":
            out.append(
                f'      <details class="data-block">\n'
                f'        <summary>{_inline(b[1])}</summary>\n'
                f'        <div class="db-body">\n' + _blocks(b[2], ep_no) + "\n        </div>\n"
                f"      </details>"
            )
        elif kind == "table":
            out.append(_tbl(b[1]))
        else:
            raise ValueError(f"알 수 없는 블록: {kind}")
    return "\n".join(out)


def history_body() -> str:
    """여순 10·19 연재 지면. YEOSU_EPISODES 를 그대로 그린다.

    세 편을 회차 탭으로 나눠 한 번에 한 편만 보여 준다. 원고·표·링크는 세 편 다
    DOM 안에 그대로 두고, 활성 탭이 아닌 편은 hidden 으로 감춘다(스크립트가 없으면
    머리말의 noscript 규칙이 다시 펼친다). 탭 전환은 assets/js/main.js 가 맡는다.
    """
    eps = YEOSU_EPISODES
    total = SERIES["total"]
    latest = max(e["num"] for e in eps)

    tab_rows = []
    for e in eps:
        on = e["num"] == eps[0]["num"]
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
        # 다 읽고 위로 올라가지 않아도 이어 읽도록 이전·다음 편 버튼을 둔다.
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
            n = eps[i + 1]
            steps.append(
                f'        <a class="ep-step ep-step--next" href="#ep{n["num"]}" data-ep-go="{n["num"]}">\n'
                f'          <span class="step-k">다음 편 &rarr;</span>\n'
                f'          <span class="step-t">제{n["num"]}편. {_inline(n["list_title"])}</span>\n'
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
            f'      <div class="readbox">\n'
            f'        <p class="readbox-title">{_inline(e["readbox"][0])}</p>\n'
            f"        <ul>\n{read}\n        </ul>\n"
            f"      </div>\n"
            + readnotice
            + f'      <div class="article-body longform">\n'
            + _blocks(e["blocks"], e["num"]) + "\n"
            f"      </div>\n"
            f'      <p class="ep-colophon">{_inline(e["colophon"])}</p>\n'
            + step_nav
            + f"    </article>"
        )

    due = SERIES.get("next_due") or ""
    due_html = f'    <p class="notice">{due}</p>\n' if due else ""

    return (
        f'    <div class="page-head series-head">\n'
        f'      <p class="label">{SERIES["label"]}</p>\n'
        f'      <h1>{SERIES["title"]}</h1>\n'
        f'      <p class="lead">{SERIES["lead"]}</p>\n'
        f'      <p class="series-count">제{latest}편 / 전 {total}편 예정</p>\n'
        f"    </div>\n\n"
        f'    <nav class="ep-tabs" aria-label="회차별로 보기">\n'
        f'      <p class="tabs-title">회차별로 보기</p>\n'
        f'      <div class="ep-tab-row">\n' + "\n".join(tab_rows) + "\n      </div>\n"
        f"    </nav>\n"
        + due_html
        + "\n" + "\n\n".join(arts)
    )

# --------------------------------------------------------------------------
# 연대 & 나눔 — 우리별
# --------------------------------------------------------------------------
SOLIDARITY_BODY = f"""    <div class="page-head">
      <p class="label">SOLIDARITY &amp; SHARING &middot; 시리즈</p>
      <h1>연대 &amp; 나눔</h1>
    </div>

    <article class="story lead-story">
      <p class="label">이달의 연대 &middot; 인천 미추홀구 용현동</p>
      <h2 class="story-title">퇴소하는 아이들을 위한 집, ‘우리별’</h2>
      <p class="story-dek">가톨릭아동청소년재단이 해성보육원 곁에 연 여아 공동생활가정. 학령기가 되면 보육원을 떠나야 하는 아이들이 관계를 끊지 않고 자랄 수 있도록 만든 집입니다.</p>
      <figure class="story-photo">
        <img src="assets/img/solidarity-uribyeol.jpg?v=20261206" alt="여아 공동생활가정 우리별 축복식에서 가톨릭아동청소년재단 이사장 김현수 신부와 재단·교구 사제단이 기념촬영하고 있다" loading="lazy" width="1000" height="667">
        <figcaption>2026년 11월 12일, 인천 미추홀구 인하로91번길 26에서 열린 ‘우리별’ 축복식에서 가톨릭아동청소년재단 이사장 김현수 신부(가운데)와 재단·교구 사제단이 기념촬영하고 있다. 사진 제공 가톨릭아동청소년재단 (가톨릭신문 2026년 11월 13일 보도)</figcaption>
      </figure>

      <div class="article-body">
        <h3 class="sub">왜 필요한 집인가</h3>
        <p>해성보육원은 1894년 인천에서 시작한 영유아 보육시설입니다. 지금도 용현동 인하로91번길 15에서 아이들을 키웁니다. 다만 영유아 시설에 머물 수 있는 기간은 정해져 있습니다. 학령기가 되면 학령기 아동시설로 옮겨야 하고, 이 전원은 아이의 형편과 관계없이 행정적으로 이뤄집니다. 재단은 만 8세 무렵 퇴소가 이뤄진다고 설명합니다.</p>
        <p>가톨릭아동청소년재단은 이 과정에서 생기는 문제를 직접 확인했습니다. 옮겨 간 시설에서 학대를 겪은 아동, 반복된 전원으로 정서&middot;심리적 외상을 입은 아동이 있었습니다. 생애 초기 양육자였던 수녀들과 갑작스럽게 헤어지는 일이 아이에게 남기는 상처도 컸습니다. 재단은 2026년 1월 이 문제를 공개하며 아동공동생활가정(그룹홈) 두 곳을 만들겠다고 밝혔고, 그중 여아 그룹홈이 ‘우리별’입니다.</p>

        <h3 class="sub">지금의 모습</h3>
        <p>우리별은 2026년 11월 12일 인천 미추홀구 인하로91번길 26에서 축복식을 열고 문을 열었습니다. 해성보육원과 같은 골목, 걸어서 닿는 거리입니다. 보호가 필요한 여아 7명이 가정형 환경에서 생활하고, 시설장과 생활지도원 등 종사자 4명이 24시간 아이들을 돌봅니다. 아이들은 11월 말부터 차례로 입소했습니다.</p>
        <p>종사자들은 ‘시설처럼 보이지 않는 집’을 목표로 생활환경을 꾸몄습니다. 운영은 인천교구 재단법인 가톨릭아동청소년재단이 맡고, 이사장은 김현수 신부, 우리별 원장은 김재우 신부입니다.</p>

        <h3 class="sub">남은 일</h3>
        <p>재단은 초기 시설 조성과 운영에 필요한 재원을 자체적으로 마련해 사업을 시작했습니다. 앞으로 지자체와 협력해 운영비를 확보하는 것이 과제로 남아 있습니다. 김재우 원장은 “집을 마련하는 것보다 더 어려운 일은 그 안을 사랑으로 채우고, 그 사랑이 오래도록 지속되도록 하는 일”이라며 의식주뿐 아니라 교육, 상담, 의료, 문화체험, 정서지원까지 아이들의 성장에 필요한 자원이 계속 필요하다고 말했습니다.</p>
      </div>
    </article>

    <article class="story" id="youth">
      <p class="label">자립 &middot; 성인이 된 뒤</p>
      <h2 class="story-title">보육원을 떠난 뒤에도 &mdash; 별바라기와 희망디딤돌</h2>
      <p class="story-dek">우리별이 어린 시절의 끊김을 막는 집이라면, 재단은 성인이 되어 보육원을 떠난 청년들의 자리도 함께 만들고 있습니다. 공식 자료에서 확인된 두 사업입니다.</p>

      <div class="article-body">
        <h3 class="sub">별바라기 &mdash; 자립준비청년 곁을 지키는 곳</h3>
        <p>가톨릭아동청소년재단은 2010년부터 인천광역시청소년자립지원관 ‘별바라기’를 운영합니다. 보호가 끝난 만 19~24세 자립준비청년이 자립 의지, 진로와 직업, 경제 관리, 학업, 주거 관리, 일상생활, 사회 기술, 건강 보호, 지역 자원 활용까지 아홉 가지 영역을 중심으로 스스로 삶을 꾸리는 힘을 기릅니다.</p>
        <p>청년들은 재단이 운영하는 자활 작업장(카페 3곳, 편의점 1곳)에서 일의 기본기부터 익힙니다. 2025년 9월 보도 기준으로 100여 명의 청소년&middot;청년이 별바라기와 함께하고 있었고, 그중 64명은 자립을 준비하는 단계, 40여 명은 이미 자립했지만 계속 지원이 필요한 상태였습니다. 시설 운영은 지자체 보조금으로 이뤄지지만, 청년들의 의료비와 생계비, 건강 프로그램 같은 핵심 지원은 후원에 기대고 있습니다.</p>

        <h3 class="sub">희망디딤돌 인천센터 &mdash; 첫 집을 내주는 1인 1실</h3>
        <p>재단은 인천시가 삼성 희망디딤돌 사업으로 만든 ‘희망디딤돌 인천센터’도 운영합니다. 2025년 12월 11일 문을 연 이 센터는 자립생활관 16실과 자립체험관 2실을 갖췄고, 보호종료 5년 이내 자립준비청년에게 1년간 1인 1실 독립 주거 공간을 제공합니다. 최대 2년까지 지낼 수 있고, 자립통합사례관리와 진로&middot;취업지원, 재정관리 교육, 건강&middot;심리상담이 함께 이어집니다.</p>
        <p>자립체험관에서는 보호종료를 앞둔 청년이 실제 생활환경에서 단기(1박 2일~3박 4일)&middot;장기(한 달)로 살아보며 자립의 시행착오를 줄입니다.</p>
      </div>

      <div class="mini-facts">
        <div>
          <p class="label">별바라기</p>
          <p>인천광역시청소년자립지원관 &middot; 재단이 2010년부터 운영 &middot; 만 19~24세 자립준비청년 &middot; 자활 작업장 카페 3곳&middot;편의점 1곳</p>
        </div>
        <div>
          <p class="label">희망디딤돌 인천센터</p>
          <p>2025.12.11 개소 &middot; 자립생활관 16실&middot;체험관 2실 &middot; 1인 1실 최대 2년 &middot; 문의 032-521-1479</p>
        </div>
      </div>

      <p class="source">출처: 가톨릭신문 2026.11.13 &middot; 가톨릭신문 2026.1.28 &middot; 가톨릭신문 2025.9.3 &middot; 인천광역시 보도자료 2025.12.11 &middot; 가톨릭아동청소년재단 공지(2026.12.06 확인) &middot; 사진 가톨릭아동청소년재단 제공</p>
    </article>

    <section class="section" aria-labelledby="values-title">
      <div class="sec-head">
        <div>
          <p class="label">OUR VALUES</p>
          <h2 class="sec-title" id="values-title">이 지면이 향하는 곳</h2>
        </div>
      </div>
      <div class="info-grid">
        <div class="info-card">
          <p class="label">YOUTH</p>
          <h3>자립청년</h3>
          <p>보호가 끝난 뒤 홀로 첫 삶을 시작하는 청년들. 지역에서 무엇을 함께할 수 있을지 살펴보고, 필요한 연결을 찾아봅니다.</p>
        </div>
        <div class="info-card">
          <p class="label">WELFARE</p>
          <h3>보편복지</h3>
          <p>저소득층 지원에만 머물지 않고, 중간층이 겪는 역차별을 줄이는 보편복지의 관점으로 지역 현안을 다시 봅니다.</p>
        </div>
        <a class="info-card" href="activities.html">
          <p class="label">TOGETHER</p>
          <h3>함께하는 자리</h3>
          <p>12월 26일 인천광역시당 송년회처럼 당원과 주민이 한자리에 모이는 자리를 함께 안내합니다.</p>
          <span class="soon">우리의 활동 보기 &rarr;</span>
        </a>
      </div>
    </section>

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
        <a href="{U_YISM_GUIDE}" target="_blank" rel="noopener">가톨릭아동청소년재단 후원 안내 &rarr;</a>
        <a href="{U_YISM}" target="_blank" rel="noopener">재단 홈페이지 &rarr;</a>
        <a href="{U_URIBYEOL}" target="_blank" rel="noopener">우리별 축복 보도 &rarr;</a>
      </div>
      <p class="donate-note">계좌는 가톨릭신문 2026년 1월 28일 보도에서 확인한 것입니다. 정기후원&middot;카드후원&middot;물품후원은 재단 후원 안내에서 신청할 수 있고, 입금 전 재단 후원 담당자에게 한 번 더 확인하실 수 있습니다.</p>
    </section>

    <p class="notice">이 지면은 확인된 자료만 싣습니다. 후원 계좌&middot;금액&middot;단체 협약 내용은 공식 출처에서 확인된 것만 적고, 확인되지 않은 항목은 공식 안내로 연결합니다. 제보 내용은 확인 절차를 거쳐 지역 현안으로 정리하며, 개인정보가 담긴 내용은 공개하지 않습니다.</p>"""


# --------------------------------------------------------------------------
# 우리의 활동
# --------------------------------------------------------------------------
ACTIVITIES_BODY = f"""    <div class="page-head">
      <p class="label">OUR ACTIVITIES &middot; 12월호</p>
      <h1>우리의 활동</h1>
      <p class="lead">당원 활동사진과 다음 모임 공지를 모았습니다. 카드뉴스와 칼럼은 정책 &amp; 칼럼 지면에서 봅니다.</p>
    </div>

    <section class="section" aria-labelledby="act-photos">
      <div class="sec-head">
        <div>
          <p class="label">PHOTO</p>
          <h2 class="sec-title" id="act-photos">당원 활동사진</h2>
        </div>
      </div>
      <div class="act-grid">
        <figure class="act-card">
          <button type="button" data-lightbox data-gallery="act">
            <img src="assets/img/act-1000days-group.jpg" alt="‘국민과 함께 한 1000일’ 케이크 앞에서 인천광역시당 당원들이 기념촬영한 모습" width="1200" height="800" loading="lazy">
          </button>
          <figcaption class="act-cap">‘국민과 함께 한 1000일’ 케이크 앞, 인천광역시당 당원 단체사진</figcaption>
        </figure>
        <figure class="act-card act-card--candle">
          <button type="button" data-lightbox data-gallery="act">
            <img src="assets/img/act-candle.jpg" alt="‘차블리’ 차규근 의원님과 ‘내란동조 조희대 탄핵하라!’ 손팻말을 들고 촛불 집회에 참석한 모습" width="1020" height="1200" loading="lazy">
          </button>
          <figcaption class="act-cap">‘차블리’ 차규근 의원님과 ‘내란동조 조희대 탄핵하라!’ 촛불 집회 현장</figcaption>
        </figure>
        <figure class="act-card">
          <button type="button" data-lightbox data-gallery="act">
            <img src="assets/img/act-1000days-cake.jpg" alt="‘국민과 함께 한 1000일’ 현수막 앞에서 케이크를 자르는 모습" width="1200" height="800" loading="lazy">
          </button>
          <figcaption class="act-cap">‘국민과 함께 한 1000일’ 현수막 앞 케이크 커팅</figcaption>
        </figure>
        <figure class="act-card act-card--top">
          <button type="button" data-lightbox data-gallery="act">
            <img src="assets/img/act-appointment.jpg" alt="신장식 당대표로부터 조국혁신당 인천광역시 미추홀구지역위원회 위원장 임명장을 받는 모습" width="1161" height="1200" loading="lazy">
          </button>
          <figcaption class="act-cap">신장식 당대표로부터 위원장 임명장을 받고 (2026.&nbsp;11.&nbsp;29.)</figcaption>
        </figure>
        <figure class="act-card act-card--top">
          <button type="button" data-lightbox data-gallery="act">
            <img src="assets/img/act-chokuk.jpg" alt="1000일 행사장에서 조국 원장님과 함께한 기념사진" width="1071" height="1200" loading="lazy">
          </button>
          <figcaption class="act-cap">1000일 행사장에서 조국 원장님과 함께</figcaption>
        </figure>
      </div>
    </section>

    <section class="section" aria-label="카드뉴스 안내">
      <a class="row" href="policy.html">
        <figure class="thumb"><img src="assets/img/card-road-report-wide.jpg" alt="미추홀 도로안전 리포트 No.1 카드뉴스 표지" loading="lazy"></figure>
        <div class="row-body">
          <p class="label">CARD NEWS &middot; 칼럼 &middot; 현장 노트</p>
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
        <p class="label">2026 &middot; 12 &middot; 26 (SAT)</p>
        <h2>당원이 주인공인 2026 조국혁신당 인천광역시당 송년회</h2>
        <dl>
          <dt>일시</dt><dd>2026. 12. 26.(토) 15:00~18:00</dd>
          <dt>장소</dt><dd>조국혁신당 인천광역시당<br>인천 남동구 미래로 45 벤처빌딩 7층 (구월동)</dd>
          <dt>대상</dt><dd>인천 지역 당원 및 친구&middot;지인</dd>
          <dt>순서</dt><dd>15:00~16:00 등록 및 교류 &middot; 16:00~18:00 본행사(활동 영상&middot;시당 현황 보고 / 당원과 지도부의 대화 / 당원 문화공연&middot;기부 물품 경매)</dd>
          <dt>문의</dt><dd>032) 724-9114 (조국혁신당 인천광역시당)</dd>
        </dl>
        <div class="event-links">
          <a href="{U_EVENT_APPLY}" target="_blank" rel="noopener">참가 신청 &rarr;</a>
          <a href="{U_PARTY_NOTICE}" target="_blank" rel="noopener">공지 원문 &rarr;</a>
          <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방 &rarr;</a>
        </div>
      </div>
      <div class="event">
        <p class="label">2027 &middot; 01 &middot; 08 (FRI)</p>
        <h2>2027년 1월 미추홀 당원 모임</h2>
        <dl>
          <dt>일시</dt><dd>2027. 1. 8.(금) 19:00</dd>
          <dt>장소</dt><dd>조국혁신당 인천광역시당<br>인천 남동구 미래로 45 벤처빌딩 7층 (구월동)</dd>
          <dt>안내</dt><dd>나눠 먹을 간식 환영 (1.5인분)</dd>
          <dt>주차</dt><dd>인천시청, 도서관, 인천애뜰공영 등</dd>
        </dl>
        <div class="event-links">
          <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방 &rarr;</a>
        </div>
      </div>
      <p class="notice">출처: 미추홀구지역위원회 공지 (2026.12.04 &middot; 2026.12.11)</p>
    </section>"""

# --------------------------------------------------------------------------
# 포토 갤러리
# --------------------------------------------------------------------------
GALLERY_BODY = """    <div class="page-head">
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
      <div class="gallery-pair">
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="assets/img/month-2026-12-1.jpg" width="1153" height="2048" alt="촛농이 흘러내려 기둥처럼 굳은 촛대를 가까이에서 담은 사진">
          </button>
        </figure>
        <figure class="shot">
          <button type="button" data-lightbox data-gallery="month">
            <img src="assets/img/month-2026-12-2.jpg" width="1663" height="2048" alt="촛대 위로 흘러내린 촛농과 뒤편의 십자가가 함께 담긴 사진" loading="lazy">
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
        <h2>정의되지 않는 많은 의미</h2>
        <p>뜻하지 않은 현상에 많은 의미를 담아본다.</p>
        <p class="wish">고생한 당신의 2026년을 잘 보내주시기를...</p>
      </div>
    </section>"""

# --------------------------------------------------------------------------
# 목소리
# --------------------------------------------------------------------------
VOICE_BODY = f"""    <div class="page-head">
      <p class="label">VOICE</p>
      <h1>목소리</h1>
      <p class="lead">동네에서 겪은 일, 고쳐야 할 것, 바뀌었으면 하는 것. 미추홀구 지역위원회가 듣겠습니다.</p>
    </div>

    <section class="section" aria-label="제보 창구">
      <div class="info-grid" style="grid-template-columns:1fr;">
        <a class="info-card" href="{HOME}" target="_blank" rel="noopener">
          <p class="label">BOARD</p>
          <h3>지역위원회 홈페이지</h3>
          <p>게시판에 남겨 주세요. 확인한 뒤 지역 현안으로 정리합니다. 홈페이지에서 그동안의 글과 공지도 함께 볼 수 있습니다.</p>
          <span class="soon">kanghwayoung.com &rarr;</span>
        </a>
        <a class="info-card" href="{KAKAO}" target="_blank" rel="noopener">
          <p class="label">OPEN CHAT</p>
          <h3>미추홀당원소통방</h3>
          <p>당원끼리 크고 작은 소식과 의견을 나누는 오픈채팅방입니다. 가볍게 인사만 남기셔도 좋습니다.</p>
          <span class="soon">오픈채팅 입장 &rarr;</span>
        </a>
        <a class="info-card" href="https://naver.me/x3cpc7hN" target="_blank" rel="noopener">
          <p class="label">FORM</p>
          <h3>제보&middot;민원&middot;제안 전용 창구</h3>
          <p>지역에 관한 의견, 아이디어, 고충을 이름과 연락처&middot;의견으로 남기면 지역위원회가 확인해 답변합니다.</p>
          <p class="form-privacy">수집 항목: 이름&middot;연락처 &middot; 수집 목적: 지역위원회 운영 &middot; 보유 기간: 지역위원회 운영기간 내</p>
          <span class="soon">네이버 폼으로 남기기 &rarr;</span>
        </a>
      </div>
    </section>

    <p class="notice">제보 내용은 확인 절차를 거쳐 지역 현안으로 정리하며, 개인정보가 담긴 내용은 공개하지 않습니다.</p>"""

# --------------------------------------------------------------------------
# 지난 호 보기
# --------------------------------------------------------------------------
ARCHIVE_BODY = """    <div class="page-head">
      <p class="label">ARCHIVE</p>
      <h1>지난 호 보기</h1>
      <p class="lead">호별로 모아 봅니다.</p>
    </div>

    <a class="issue-card" href="index.html">
      <img src="assets/img/og-cover-2026-12.png" alt="월간 미추 VOL. 01 DECEMBER 2026 표지">
      <h2>VOL. 01 &middot; DECEMBER 2026</h2>
      <p>창간호 &middot; 2026년 12월 15일 발행 &middot; 지금 보기 &rarr;</p>
    </a>

    <p class="future-list">VOL. 02 &mdash; 2027년 1월호 준비 중. 이전 호는 아직 없습니다.</p>"""


# --------------------------------------------------------------------------
# 404
# --------------------------------------------------------------------------
NOT_FOUND_BODY = """    <div class="page-head">
      <p class="label">404</p>
      <h1>페이지를 찾을 수 없습니다</h1>
      <p class="lead">주소가 바뀌었거나 아직 올라오지 않은 지면입니다.</p>
    </div>

    <div class="info-grid">
      <a class="info-card" href="index.html">
        <p class="label">COVER</p>
        <h3>표지로 돌아가기</h3>
        <p>이달의 사진과 한 줄 생각, 이달의 지면을 한눈에 봅니다.</p>
        <span class="soon">표지 &rarr;</span>
      </a>
      <a class="info-card" href="archive.html">
        <p class="label">ARCHIVE</p>
        <h3>지난 호 보기</h3>
        <p>호별로 모아 둔 지면을 봅니다.</p>
        <span class="soon">아카이브 &rarr;</span>
      </a>
    </div>"""


# --------------------------------------------------------------------------
# 루트 창간 예고 (2026-12-15 발행)
#   창간 전까지 루트(/)에는 이 한 장만 둔다. 매거진 지면으로 가는 링크는 넣지 않는다.
#   마스트헤드·괘선·색은 지면과 같은 것을 그대로 쓴다.
# --------------------------------------------------------------------------
TEASER_HEAD = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}}</title>
<meta name="description" content="{{desc}}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{SITE}/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="월간 미추">
<meta property="og:title" content="{{title}}">
<meta property="og:description" content="{{desc}}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{{title}}">
<meta name="twitter:description" content="{{desc}}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="theme-color" content="#FCFBF9">
<link rel="icon" href="assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=Inter:wght@400;500&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
<link rel="stylesheet" href="assets/css/style.css?v={ASSET_V}">
</head>
<body>
<a class="skip" href="#main">본문으로 바로가기</a>
<div class="wrap">
  <header class="site-head">
    <div class="masthead-block">
      <div class="rule-double-top" aria-hidden="true"></div>
      <div class="head-top">
        <span class="head-kicker">MONTHLY MAGAZINE</span>
        <span class="head-vol">VOL. 01 &middot; DECEMBER 2026</span>
      </div>
      <h1 class="masthead"><img src="assets/img/michu-wordmark.svg" alt="MICHU — 월간 미추" width="1067" height="237"></h1>
      <div class="rule-double-mid" aria-hidden="true"></div>
      <p class="masthead-kr">월간 미추</p>
      <p class="publisher">발행인 강화영 &mdash; 조국혁신당 미추홀구지역위원장</p>
      <div class="head-tagline">
        <span class="tag-lcp">LOCAL &middot; CULTURE &middot; PEOPLE</span>
        <span class="tag-we">WE <span class="heart" aria-label="사랑">&hearts;</span> MICHU</span>
      </div>
    </div>
  </header>

  <main id="main">
    <section class="teaser">
{{label}}      <div class="teaser-rule" aria-hidden="true"></div>
      <h2 class="teaser-title">12월 15일, 창간합니다.</h2>
      <p class="teaser-sub">『월간 미추』 &mdash; 조국혁신당 미추홀구 지역위원회 온라인 월간 소식지</p>
      <p class="teaser-note">창간일에 이 자리에서 첫 호를 엽니다.</p>
    </section>
  </main>
{FOOTER}
</div>
{CF_BEACON}
</body>
</html>
"""


def teaser_page(filename: str, title: str, desc: str, with_404: bool = False) -> None:
    label = '      <p class="label">404</p>\n' if with_404 else ""
    (ROOT / filename).write_text(
        # CF_BEACON의 JSON 중괄호({"token": ...})가 str.format에 걸리지 않도록 치환으로 채운다.
        TEASER_HEAD.replace("{title}", title).replace("{desc}", desc).replace("{label}", label),
        encoding="utf-8",
    )


def build_pages(subdir: str) -> None:
    page("index.html", "월간 미추 — VOL. 01 · DECEMBER 2026",
         "월간 미추(월간미추) — 조국혁신당 미추홀구지역위원회 온라인 매거진. 지역의 소식과 사람, 기록을 담습니다.",
         INDEX_BODY_FULL, "index.html", subdir=subdir)
    page("news.html", "이슈 & 뉴스 — 월간 미추",
         "조국혁신당(중앙·인천시당), 미추홀구와 인천의 핵심 소식을 추려 전합니다.",
         NEWS_BODY, "news.html", subdir=subdir)
    page("policy.html", "정책 & 칼럼 — 월간 미추",
         "카드뉴스와 칼럼, 현장 노트를 매거진 안에서 읽습니다.",
         POLICY_BODY, "policy.html", subdir=subdir)
    page("history.html", "여순 10·19, 기억과 기록 — 월간 미추",
         f"여순 10·19 심층 연재. {_EP_DESC} — 확인된 자료로 다시 읽는 기록.",
         history_body(), "history.html", subdir=subdir)
    page("solidarity.html", "연대 & 나눔 — 월간 미추",
         "자립청년, 보편복지, 가톨릭재단 순수 후원 연계를 소개하는 지면입니다.",
         SOLIDARITY_BODY, "solidarity.html", subdir=subdir)
    page("activities.html", "우리의 활동 — 월간 미추",
         "당원 활동사진과 현장 기록, 다음 모임 공지.",
         ACTIVITIES_BODY, "activities.html", subdir=subdir)
    page("gallery.html", "포토 갤러리 — 월간 미추",
         "발행인이 찍은 이달의 사진과 한 줄 생각 아카이브.",
         GALLERY_BODY, "gallery.html", subdir=subdir)
    page("voice.html", "목소리 — 월간 미추",
         "주민 제보·민원·제안을 듣는 창구 안내.",
         VOICE_BODY, "voice.html", subdir=subdir)
    page("archive.html", "지난 호 보기 — 월간 미추",
         "월간 미추 호별 아카이브.",
         ARCHIVE_BODY, "archive.html", subdir=subdir)
    page("404.html", "페이지를 찾을 수 없습니다 — 월간 미추",
         "주소가 바뀌었거나 아직 올라오지 않은 지면입니다.",
         NOT_FOUND_BODY, "", subdir=subdir)


def build_preview_democracy() -> None:
    """하단 5×2 숫자 블록 시안 — 표지와 같은 판형에 숫자 블록만 더한 noindex 지면."""
    body = INDEX_BODY_FULL + DEMOCRACY_SECTION
    page("index.html", "월간 미추 — 하단 5×2 숫자 블록 시안",
         "하단 5×2 숫자 블록을 시험하는 임시 지면입니다(검색 비공개).",
         body, "index.html", subdir="preview-democracy",
         robots="noindex, nofollow")
    # 하위 폴더이므로 머리글·바닥글·본문의 지면 링크는 한 단계 위(실제 지면)를 가리키게 둔다.
    out = ROOT / "preview-democracy" / "index.html"
    html = out.read_text(encoding="utf-8")
    html = re.sub(
        r'href="(index|news|policy|history|solidarity|activities|gallery|voice|archive)\.html',
        r'href="../\1.html',
        html,
    )
    out.write_text(html, encoding="utf-8")


# --------------------------------------------------------------------------
# RSS 2.0 — 네이버 서치어드바이저 색인 보조 (2026-12-27)
#   공개 지면 9개(표지 + NAV의 나머지 7개 지면 + 지난 호 보기)를 담는다.
#   /vol.01/은 루트와 같은 지면이라 중복을 피해 빼고, 404·noindex 지면도 뺀다.
#   제목·설명은 방금 빌드한 HTML의 <title>·<meta name="description">을 그대로 읽는다.
# --------------------------------------------------------------------------
RSS_TITLE = "월간 미추"
RSS_PAGES = [href for _, href in NAV] + ["archive.html"]


class _HeadReader(HTMLParser):
    """빌드된 HTML에서 <title>·description·canonical만 읽는다."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.desc = ""
        self.canonical = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "meta" and a.get("name") == "description":
            self.desc = a.get("content", "")
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def build_rss() -> None:
    items = []
    pub_rfc = format_datetime(PUBLISHED_AT)
    for filename in RSS_PAGES:
        reader = _HeadReader()
        reader.feed((ROOT / filename).read_text(encoding="utf-8"))
        reader.close()
        link = reader.canonical or (f"{SITE}/" if filename == "index.html" else f"{SITE}/{filename}")
        items.append(f"""    <item>
      <title>{xml_escape(reader.title)}</title>
      <link>{xml_escape(link)}</link>
      <guid isPermaLink="true">{xml_escape(link)}</guid>
      <pubDate>{pub_rfc}</pubDate>
      <description>{xml_escape(reader.desc)}</description>
    </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>{xml_escape(RSS_TITLE)}</title>
    <link>{xml_escape(SITE)}/</link>
    <description>{xml_escape(RSS_DESC)}</description>
    <language>ko</language>
    <lastBuildDate>{format_datetime(datetime.now(KST))}</lastBuildDate>
{chr(10).join(items)}
  </channel>
</rss>
"""
    (ROOT / "rss.xml").write_text(xml, encoding="utf-8")
    print("rss.xml:", len(items), "items")


def main() -> None:
    build_pages(MAG)   # /vol.01/ — 제1호 영구 주소
    build_pages("")     # 루트 / — 이번 호 표지
    build_preview_democracy()   # /preview-democracy/ — 하단 숫자 블록 시안(noindex)
    build_rss()        # /rss.xml — RSS 2.0 피드

    pages = (
        [("", "1.0")]
        + [(f"{href}", "0.8") for _, href in NAV if href != "index.html"]
        + [("archive.html", "0.5"), (f"{MAG}/", "0.6")]
    )
    urls = "\n".join(
        f"  <url><loc>{SITE}/{p}</loc><lastmod>{DATE}</lastmod><priority>{prio}</priority></url>"
        for p, prio in pages
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8"
    )
    print("root:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))
    print(f"{MAG}:", ", ".join(sorted(p.name for p in (ROOT / MAG).glob("*.html"))))


if __name__ == "__main__":
    main()
