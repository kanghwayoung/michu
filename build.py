#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""월간 미추 웹진 빌더.

이 파일 하나로 9개 지면(index·news·policy·history·solidarity·activities·
gallery·voice·archive)과 404 페이지를 만든다. 공통 머리글·메뉴·바닥글을
한 곳에서 관리하려고 두었으니, 지면 내용을 고칠 때는 아래 PAGES의 해당
본문 문자열을 고치고 `python3 build.py`를 다시 실행하면 된다.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent
SITE = "https://kanghwayoung.github.io/michu"
OG_IMAGE = f"{SITE}/assets/img/og-cover.png"
DATE = "2026-12-06"

HOME = "https://kanghwayoung.com"
KAKAO = "https://open.kakao.com/o/gtXM7IVi"
JOIN = "https://rebuildingkoreaparty.kr/signup/agree-terms"

# 확인된 원문 링크 (2026-12-06 확인, 모두 HTTP 200)
U_ROAD_CARD = f"{HOME}/board/view/54/381"
U_ROAD_CARD_BLOG = "https://blog.naver.com/hwayoung-k/224505025260"
U_ROAD_SHORTS = "https://youtube.com/shorts/xcK0M-wQiXA"
U_RIGHTS_CARD = "https://blog.naver.com/hwayoung-k/224500350672"
U_RIGHTS_SHORTS = "https://youtube.com/shorts/_c6SiBtMD7Q"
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
    <div class="head-top">
      <span>VOL. 01 · DECEMBER 2026</span>
      <a class="archive-link" href="archive.html"{archive_cur}>지난 호 보기</a>
    </div>
    <p class="masthead"><a href="index.html"><span>M</span><span class="i">I</span><span>CHU</span></a></p>
    <p class="masthead-kr">월간 미추</p>
    <p class="publisher">발행인 강화영 &mdash; 조국혁신당 미추홀구지역위원장</p>
    <nav class="menu" aria-label="주요 메뉴">
{menu}
    </nav>
  </header>"""


FOOTER = f"""  <footer class="site-foot">
    <p class="foot-tag">LOCAL &middot; CULTURE &middot; PEOPLE <span class="bar">|</span> WE <span class="heart">&hearts;</span> MICHU</p>
    <div class="foot-links">
      <a href="{HOME}" target="_blank" rel="noopener">미추홀구지역위원회 홈페이지</a>
      <span class="sep" aria-hidden="true">&middot;</span>
      <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방</a>
      <span class="sep" aria-hidden="true">&middot;</span>
      <a href="{JOIN}" target="_blank" rel="noopener">조국혁신당 당원가입</a>
    </div>
    <p class="copyright">&copy; 2026 월간 미추 &middot; 발행인 강화영 &mdash; 조국혁신당 미추홀구지역위원장</p>
    <p class="foot-domain">magazine.kanghwayoung.com</p>
  </footer>"""

SHARE = """  <div class="share">
    <button type="button" data-share>이 지면 링크 복사</button>
  </div>"""


def page(filename: str, title: str, desc: str, body: str, active: str) -> None:
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="noindex, nofollow">
<link rel="canonical" href="{SITE}/{filename if filename != 'index.html' else ''}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="월간 미추">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{SITE}/{filename if filename != 'index.html' else ''}">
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
<link rel="stylesheet" href="assets/css/style.css">

<!-- ▼ 방문 통계 자리 — 아래 스크립트는 주석이라 지금은 동작하지 않습니다.
     Cloudflare Web Analytics 를 쓰려면 Cloudflare 대시보드에서 받은 토큰을 넣고 주석을 풀어 주세요.
<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "CF_TOKEN_HERE"}}'></script>
-->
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

<div class="lb" id="lightbox" role="dialog" aria-modal="true" aria-label="이미지 확대">
  <button type="button" class="lb-close" aria-label="닫기">&times;</button>
  <img alt="">
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="assets/js/main.js"></script>
</body>
</html>
"""
    (ROOT / filename).write_text(html, encoding="utf-8")


# --------------------------------------------------------------------------
# 표지
# --------------------------------------------------------------------------
INDEX_BODY = f"""    <h1 class="visually-hidden">월간 미추 — 조국혁신당 미추홀구지역위원회 온라인 매거진</h1>

    <section class="cover" aria-label="이달의 사진과 한 줄 생각">
      <figure class="ph ratio-43">
        <div>
          <span>이달의 사진</span>
          <small>12월 15일 창간호</small>
        </div>
      </figure>
      <div class="cover-text">
        <p class="label">COVER STORY &middot; 이달의 사진</p>
        <p class="cover-quote">12월 15일 창간호에서, 발행인이 담은 미추홀의 한 장면과 짧은 생각을 처음 싣습니다.</p>
        <p class="cover-note">직접 찍은 사진과 그날의 한 줄 생각이 포토 갤러리에 차곡차곡 쌓입니다.</p>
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
      <div class="two-up">
        <a href="activities.html">
          <figure class="ph ratio-43"><div><span>당원 활동사진 ①</span><small>12월 15일 창간호</small></div></figure>
        </a>
        <a href="activities.html">
          <figure class="ph ratio-43"><div><span>당원 활동사진 ②</span><small>12월 15일 창간호</small></div></figure>
        </a>
      </div>
      <p class="act-note">활동사진은 12월 15일 창간호에서 처음 공개합니다. 그날의 사진을 보내주시면 바로 올립니다.</p>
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
          <figure class="thumb"><img src="assets/img/card-road-report-wide.jpg" alt="미추홀 도로안전 리포트 No.1 카드뉴스 표지"></figure>
          <div class="row-body">
            <p class="label">이슈 &amp; 뉴스 &middot; 당 소식 &middot; 미추홀 &middot; 안전</p>
            <h3 class="row-title">조국혁신당 인천시당 소식과 미추홀구 의정&middot;현안</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
        <a class="row" href="policy.html">
          <figure class="thumb"><img src="assets/img/card-rights-thumb.jpg" alt="예술인의 창작권 카드뉴스 1장"></figure>
          <div class="row-body">
            <p class="label">정책 &amp; 칼럼 &middot; 카드뉴스 &middot; 쇼츠 &middot; 언론기고</p>
            <h3 class="row-title">[K채널] 골목상권이 살아야 지역경제가 산다</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
        <a class="row" href="history.html">
          <figure class="thumb ph"><div><span>역사</span><small>제1화 준비 중</small></div></figure>
          <div class="row-body">
            <p class="label">역사 연재 &middot; 1019 여순사건 &middot; 제1화</p>
            <h3 class="row-title">우리가 기억해야 할 이름들 &mdash; 심층 연재 시작</h3>
            <p class="row-go">읽기 &rarr;</p>
          </div>
        </a>
        <a class="row" href="solidarity.html">
          <figure class="thumb ph"><div><span>연대</span><small>12월 15일</small></div></figure>
          <div class="row-body">
            <p class="label">연대 &amp; 나눔 &middot; 자립청년 &middot; 가톨릭재단</p>
            <h3 class="row-title">순수하게 소개하고 후원을 잇는 우리 동네 연대</h3>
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

# --------------------------------------------------------------------------
# 이슈 & 뉴스
# --------------------------------------------------------------------------
NEWS_BODY = f"""    <div class="page-head">
      <p class="label">ISSUE &amp; NEWS &middot; 12월호</p>
      <h1>이슈 &amp; 뉴스</h1>
      <p class="lead">조국혁신당(중앙&middot;인천시당), 미추홀구와 인천의 핵심 소식을 추려 전합니다.</p>
    </div>

    <div class="filters" data-filters="#news-scope" role="group" aria-label="소식 분류">
      <button type="button" data-filter="all" aria-pressed="true">전체 2</button>
      <button type="button" data-filter="조국혁신당" aria-pressed="false">조국혁신당 1</button>
      <button type="button" data-filter="미추홀구" aria-pressed="false">미추홀구 1</button>
      <button type="button" data-filter="인천시·의정" aria-pressed="false">인천시&middot;의정 0</button>
    </div>

    <div id="news-scope">
      <article class="feature" data-cat="미추홀구">
        <figure class="feature-photo" data-lightbox>
          <img src="assets/img/card-road-report-wide.jpg" alt="미추홀 도로안전 리포트 No.1 카드뉴스 표지 — 빙판길 위, 그리고 땅 아래">
        </figure>
        <p class="meta"><span class="cat">미추홀구</span> &middot; 지역 현안 &middot; 2026.12.05</p>
        <h2>미추홀 도로안전 리포트 No.1 &mdash; 빙판길 위, 그리고 땅 아래</h2>
        <p class="summary">겨울 아침 빙판길과 지반침하, 미추홀구의 대비는 어디까지일까. 확인한 자료를 안전 점검, 정보공개, 대책 마련의 순서로 7장에 정리했습니다.</p>
        <p class="source">출처: 강화영 가치생각 &middot; <a href="{U_ROAD_CARD}" target="_blank" rel="noopener">카드뉴스 전문 읽기 &rarr;</a> &nbsp;|&nbsp; <a href="{U_ROAD_CARD_BLOG}" target="_blank" rel="noopener">네이버 블로그 &rarr;</a></p>
      </article>

      <article class="row-item" data-cat="조국혁신당">
        <figure class="thumb ph"><div><span>공지</span><small>인천시당</small></div></figure>
        <div>
          <p class="meta"><span class="cat">조국혁신당</span> &middot; 인천시당 &middot; 2026.12.04</p>
          <h3>당원이 주인공인 2026 조국혁신당 인천광역시당 송년회 안내</h3>
          <p class="summary">12월 26일(토) 15시~18시, 조국혁신당 인천광역시당. 등록&middot;교류 한 시간 뒤에 활동 영상과 시당 현황 보고, 당원 문화공연&middot;기부 물품 경매가 이어집니다.</p>
          <p class="source">출처: 미추홀구지역위원회 공지 &middot; <a href="{U_PARTY_NOTICE}" target="_blank" rel="noopener">원문 보기 &rarr;</a></p>
        </div>
      </article>

      <div class="empty" data-empty hidden>
        이 분류의 소식은 아직 없습니다. 12월 15일 창간호에서 인천시&middot;의정 소식을 정리해 전합니다.
      </div>
    </div>

    <p class="notice">12월 15일 창간호 전까지는 확인된 소식만 싣습니다. 12월 한 달 소식은 창간호에서 한 번에 정리합니다.</p>"""

# --------------------------------------------------------------------------
# 정책 & 칼럼
# --------------------------------------------------------------------------
POLICY_BODY = f"""    <div class="page-head">
      <p class="label">POLICY &amp; COLUMN &middot; 12월호</p>
      <h1>정책 &amp; 칼럼</h1>
      <p class="lead">정책&middot;의견&middot;칼럼을 카드뉴스와 50초 쇼츠, 언론 기고로 전합니다.</p>
    </div>

    <div class="filters" data-filters="#policy-scope" role="group" aria-label="지면 분류">
      <button type="button" data-filter="all" aria-pressed="true">전체 5</button>
      <button type="button" data-filter="예술문화" aria-pressed="false">예술문화 2</button>
      <button type="button" data-filter="안전" aria-pressed="false">안전 2</button>
      <button type="button" data-filter="현안" aria-pressed="false">현안 1</button>
    </div>

    <div id="policy-scope">
      <article class="feature" data-cat="현안">
        <p class="meta"><span class="cat">언론 기고</span> &middot; K채널 &middot; 2026.12.05</p>
        <h2>[칼럼] 골목상권이 살아야 지역경제가 산다</h2>
        <p class="sub">소상공인의 한숨을 외면하는 민생정책은 성공할 수 없다</p>
        <p class="summary">고물가와 임대료&middot;인건비 부담, 소비 위축까지 겹친 골목상권의 현실을 짚고, 소상공인이 체감할 수 있는 네 가지 민생경제 정책을 제안했습니다.</p>
        <p class="source">출처: K채널 (문상수 기자) &middot; <a href="{U_KCHANNEL}" target="_blank" rel="noopener">기고 전문 읽기 &rarr;</a></p>
      </article>

      <div class="card-grid">
        <article class="card" data-cat="예술문화">
          <a href="{U_RIGHTS_CARD}" target="_blank" rel="noopener">
            <figure class="thumb" data-lightbox><img src="assets/img/card-rights.jpg" alt="예술인의 창작권 카드뉴스 1장 — 예술인 공제사업"></figure>
            <p class="meta">카드뉴스 &middot; 예술문화 &middot; 2026.12.01</p>
            <h3>[창작권 3/3] 예술인의 창작권 &mdash; 예술인 공제사업&middot;활동증명&middot;인천 창작지원</h3>
            <p class="desc">평균 연 소득 1,055만 원(2023년 기준)이라는 개인 예술인의 현실에서 출발해 예술인 공제사업, 활동증명 대기, 인천 창작지원까지 세 장에 담았습니다.</p>
            <p class="go">네이버 블로그에서 보기 &rarr;</p>
          </a>
        </article>

        <article class="card" data-cat="안전">
          <a href="{U_ROAD_CARD}" target="_blank" rel="noopener">
            <figure class="thumb" data-lightbox><img src="assets/img/card-road-report.jpg" alt="미추홀 도로안전 리포트 No.1 카드뉴스 표지"></figure>
            <p class="meta">카드뉴스 &middot; 안전 &middot; 2026.12.05</p>
            <h3>미추홀 도로안전 리포트 No.1 &mdash; 빙판길 위, 그리고 땅 아래</h3>
            <p class="desc">겨울철 빙판길과 지반침하, 확인한 자료를 7장 카드뉴스로 정리했습니다.</p>
            <p class="go">홈페이지에서 보기 &rarr;</p>
          </a>
        </article>
      </div>

      <div class="video-rows">
        <a class="video-row" href="{U_RIGHTS_SHORTS}" target="_blank" rel="noopener" data-cat="예술문화">
          <figure class="thumb"><img src="assets/img/shorts-rights.jpg" alt="예술인의 창작권 쇼츠 썸네일"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 예술문화 &middot; 2026.12.01</p>
            <h3>[영상] 예술인의 창작권 &mdash; 50초 쇼츠</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>

        <a class="video-row" href="{U_ROAD_SHORTS}" target="_blank" rel="noopener" data-cat="안전">
          <figure class="thumb"><img src="assets/img/shorts-road.jpg" alt="미추홀 도로안전 리포트 쇼츠 썸네일"></figure>
          <div>
            <p class="meta">쇼츠 &middot; 안전 &middot; 2026.12.05</p>
            <h3>[영상] 미추홀 도로안전 리포트 No.1 &mdash; 겨울 아침 빙판길, 그리고 발밑의 땅</h3>
            <p class="go">유튜브에서 보기 &rarr;</p>
          </div>
        </a>
      </div>

      <div class="empty" data-empty hidden>
        이 분류의 지면은 아직 없습니다. 12월 15일 창간호에서 채웁니다.
      </div>
    </div>

    <p class="notice">카드뉴스와 쇼츠는 원문(홈페이지&middot;블로그&middot;유튜브)으로 연결됩니다. 이 지면에는 확인된 자료만 싣습니다.</p>"""

# --------------------------------------------------------------------------
# 역사 연재
# --------------------------------------------------------------------------
HISTORY_BODY = """    <div class="page-head">
      <p class="label">HISTORY &middot; 1019 여순사건 심층 연재</p>
      <h1>역사 연재</h1>
      <p class="lead">1948년 10월 19일, 여수&middot;순천에서 시작된 사건을 확인된 자료로 다시 읽는 심층 연재입니다.</p>
    </div>

    <div class="article-body">
      <p>여순사건은 1948년 10월 19일 여수&middot;순천 일대에서 일어난 사건입니다. 이 연재는 그날의 기록과 그 이후를 살아낸 사람들의 삶을, 확인된 자료를 중심으로 차분히 따라갑니다.</p>
      <p>지역에서 역사를 읽는 일은 지금 우리가 어디에 서 있는지를 확인하는 일입니다. 연재는 매 호 한 회씩 이어집니다.</p>

      <div class="pending-box">
        <p class="label">제1화</p>
        <h2>준비 중</h2>
        <p>12월 15일 창간호에서 제1화를 시작합니다. 자료 확인과 원고 준비가 끝나는 대로 이 자리에 올리고, 아래 회차 목록에 차례로 쌓습니다.</p>
      </div>

      <h3 class="sub">회차 목록</h3>
      <ol class="episode-list">
        <li>
          <span class="ep">제1화</span>
          <span class="ep-title">연재 예고 &mdash; 자료 확인&middot;원고 준비 중</span>
          <span class="ep-date">창간호 예정</span>
        </li>
      </ol>
      <p class="notice">연재가 시작되면 회차가 이 목록에 차례로 쌓입니다.</p>
    </div>"""

# --------------------------------------------------------------------------
# 연대 & 나눔
# --------------------------------------------------------------------------
SOLIDARITY_BODY = """    <div class="page-head">
      <p class="label">SOLIDARITY &amp; SHARING</p>
      <h1>연대 &amp; 나눔</h1>
      <p class="lead">혼자서는 서기 어려운 사람 곁에 서는 일. 자립청년, 보편복지, 그리고 순수 후원의 길을 이 지면에서 소개합니다.</p>
    </div>

    <div class="info-grid">
      <a class="info-card" href="voice.html">
        <p class="label">YOUTH</p>
        <h3>자립청년</h3>
        <p>보호가 끝난 뒤 홀로 첫 삶을 시작하는 청년들. 지역에서 무엇을 함께할 수 있을지 살펴보고, 필요한 연결을 찾아봅니다.</p>
        <span class="soon">12월 15일 창간호에서 소개</span>
      </a>
      <a class="info-card" href="voice.html">
        <p class="label">WELFARE</p>
        <h3>보편복지</h3>
        <p>저소득층 지원에만 머물지 않고, 중간층이 겪는 역차별을 줄이는 보편복지의 관점으로 지역 현안을 다시 봅니다.</p>
        <span class="soon">12월 15일 창간호에서 소개</span>
      </a>
      <a class="info-card" href="voice.html">
        <p class="label">SHARING</p>
        <h3>가톨릭재단 순수 후원 연계</h3>
        <p>가톨릭재단을 통한 순수 후원의 구조와 전달 과정을 확인해 소개합니다. 후원이 어디로 어떻게 가는지 밝히는 일을 먼저 봅니다.</p>
        <span class="soon">12월 15일 창간호에서 소개</span>
      </a>
      <a class="info-card" href="activities.html">
        <p class="label">TOGETHER</p>
        <h3>함께하는 자리</h3>
        <p>12월 26일 인천광역시당 송년회처럼 당원과 주민이 한자리에 모이는 자리를 이 지면에서 함께 안내합니다.</p>
        <span class="soon">우리의 활동 보기 &rarr;</span>
      </a>
    </div>

    <p class="notice">이번 호는 코너 소개 시안입니다. 후원 계좌&middot;금액&middot;단체 협약 내용은 확인된 뒤에만 싣습니다.</p>"""

# --------------------------------------------------------------------------
# 우리의 활동
# --------------------------------------------------------------------------
ACTIVITIES_BODY = f"""    <div class="page-head">
      <p class="label">OUR ACTIVITIES &middot; 12월호</p>
      <h1>우리의 활동</h1>
      <p class="lead">당원 활동사진과 현장 기록, 다음 모임 공지를 모았습니다.</p>
    </div>

    <section class="section" aria-labelledby="act-photos">
      <div class="sec-head">
        <div>
          <p class="label">PHOTO</p>
          <h2 class="sec-title" id="act-photos">당원 활동사진</h2>
        </div>
      </div>
      <div class="two-up">
        <figure class="ph ratio-43"><div><span>당원 활동사진 ①</span><small>12월 15일 창간호</small></div></figure>
        <figure class="ph ratio-43"><div><span>당원 활동사진 ②</span><small>12월 15일 창간호</small></div></figure>
      </div>
      <p class="act-note">12월 15일 창간호에서 당원 활동사진을 처음 공개합니다. 그날의 사진을 보내주시면 바로 올립니다.</p>
    </section>

    <section class="section" aria-labelledby="act-logs">
      <div class="sec-head">
        <div>
          <p class="label">FIELD NOTE</p>
          <h2 class="sec-title" id="act-logs">현장 기록</h2>
        </div>
      </div>
      <div class="rows">
        <a class="row" href="{U_ROAD_CARD}" target="_blank" rel="noopener">
          <figure class="thumb"><img src="assets/img/card-road-report-wide.jpg" alt="미추홀 도로안전 리포트 No.1 카드뉴스 표지"></figure>
          <div class="row-body">
            <p class="label">지역 현안 기록 &middot; 2026.12.05</p>
            <h3 class="row-title">미추홀 도로안전 리포트 No.1 &mdash; 빙판길 위, 그리고 땅 아래</h3>
            <p class="row-go">기록 보기 &rarr;</p>
          </div>
        </a>
      </div>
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
      <p class="notice">출처: 미추홀구지역위원회 공지 (2026.12.04)</p>
    </section>"""

# --------------------------------------------------------------------------
# 포토 갤러리
# --------------------------------------------------------------------------
GALLERY_BODY = """    <div class="page-head">
      <p class="label">PHOTO GALLERY</p>
      <h1>포토 갤러리</h1>
      <p class="lead">발행인 강화영이 직접 찍은 이달의 사진과, 그 사진에 붙인 한 줄 생각을 모읍니다.</p>
    </div>

    <section class="section" aria-labelledby="this-month">
      <div class="sec-head">
        <div>
          <p class="label">THIS MONTH</p>
          <h2 class="sec-title" id="this-month">이달의 사진</h2>
        </div>
      </div>
      <figure class="ph ratio-43 gallery-feature">
        <div><span>이달의 사진</span><small>12월 15일 창간호</small></div>
      </figure>
      <p class="gallery-feature caption">이달의 사진은 12월 15일 창간호에서 처음 공개합니다.</p>
    </section>

    <section class="section" aria-labelledby="one-line">
      <div class="sec-head">
        <div>
          <p class="label">ONE LINE</p>
          <h2 class="sec-title" id="one-line">한 줄 생각</h2>
        </div>
      </div>
      <div class="pending-box">
        <p class="label">준비 중</p>
        <h2>사진 한 장에 생각 한 줄</h2>
        <p>12월 15일 창간호부터 이 자리에 쌓입니다. 한 줄 생각은 발행인이 쓴 문장 그대로 싣고, 다듬지 않습니다.</p>
      </div>
    </section>

    <section class="section" aria-labelledby="photo-archive">
      <div class="sec-head">
        <div>
          <p class="label">ARCHIVE</p>
          <h2 class="sec-title" id="photo-archive">사진 아카이브</h2>
        </div>
      </div>
      <div class="gallery-grid">
        <figure class="ph ratio-43"><div><span>01</span></div></figure>
        <figure class="ph ratio-43"><div><span>02</span></div></figure>
        <figure class="ph ratio-43"><div><span>03</span></div></figure>
      </div>
      <p class="act-note">사진을 보내주시면 그날 바로 올립니다. 사진을 누르면 크게 볼 수 있습니다.</p>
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
        <div class="info-card">
          <p class="label">FORM</p>
          <h3>제보&middot;민원&middot;제안 전용 창구</h3>
          <p>이름과 연락처 없이도 보낼 수 있는 제보&middot;민원&middot;제안 접수 창구를 12월 15일 창간호에서 안내합니다.</p>
          <span class="soon">12월 15일 안내 예정</span>
        </div>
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
      <img src="assets/img/og-cover.png" alt="월간 미추 VOL. 01 DECEMBER 2026 표지">
      <h2>VOL. 01 &middot; DECEMBER 2026</h2>
      <p>창간호 &middot; 2026년 12월 15일 발행 예정 &middot; 지금 보기 &rarr;</p>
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


def main() -> None:
    page("index.html", "월간 미추 — VOL. 01 · DECEMBER 2026",
         "조국혁신당 미추홀구지역위원회 온라인 매거진. 지역의 소식과 사람, 기록을 담습니다.",
         INDEX_BODY, "index.html")
    page("news.html", "이슈 & 뉴스 — 월간 미추",
         "조국혁신당(중앙·인천시당), 미추홀구와 인천의 핵심 소식을 추려 전합니다.",
         NEWS_BODY, "news.html")
    page("policy.html", "정책 & 칼럼 — 월간 미추",
         "정책·의견·칼럼을 카드뉴스와 50초 쇼츠, 언론 기고로 전합니다.",
         POLICY_BODY, "policy.html")
    page("history.html", "역사 연재 — 월간 미추",
         "1019 여순사건 심층 연재. 확인된 자료로 다시 읽는 기록.",
         HISTORY_BODY, "history.html")
    page("solidarity.html", "연대 & 나눔 — 월간 미추",
         "자립청년, 보편복지, 가톨릭재단 순수 후원 연계를 소개하는 지면입니다.",
         SOLIDARITY_BODY, "solidarity.html")
    page("activities.html", "우리의 활동 — 월간 미추",
         "당원 활동사진과 현장 기록, 다음 모임 공지.",
         ACTIVITIES_BODY, "activities.html")
    page("gallery.html", "포토 갤러리 — 월간 미추",
         "발행인이 찍은 이달의 사진과 한 줄 생각 아카이브.",
         GALLERY_BODY, "gallery.html")
    page("voice.html", "목소리 — 월간 미추",
         "주민 제보·민원·제안을 듣는 창구 안내.",
         VOICE_BODY, "voice.html")
    page("archive.html", "지난 호 보기 — 월간 미추",
         "월간 미추 호별 아카이브.",
         ARCHIVE_BODY, "archive.html")
    page("404.html", "페이지를 찾을 수 없습니다 — 월간 미추",
         "주소가 바뀌었거나 아직 올라오지 않은 지면입니다.",
         NOT_FOUND_BODY, "")

    pages = [("", "1.0")] + [(f"{href}", "0.8") for _, href in NAV if href != "index.html"] + [("archive.html", "0.5")]
    urls = "\n".join(
        f"  <url><loc>{SITE}/{p}</loc><lastmod>{DATE}</lastmod><priority>{prio}</priority></url>"
        for p, prio in pages
    )
    (ROOT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n',
        encoding="utf-8",
    )
    # 창간 전 미리보기 기간: 검색엔진 수집 차단. 12월 15일 정식 오픈 때
    # "User-agent: *\nAllow: /\n\nSitemap: ..." 형태로 되돌린다.
    (ROOT / "robots.txt").write_text(
        "User-agent: *\nDisallow: /\n", encoding="utf-8"
    )
    print("built:", ", ".join(sorted(p.name for p in ROOT.glob("*.html"))))


if __name__ == "__main__":
    main()
