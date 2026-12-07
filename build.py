#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""월간 미추 웹진 빌더.

이 파일 하나로 9개 지면(index·news·policy·history·solidarity·activities·
gallery·voice·archive)과 404 페이지를 만든다. 공통 머리글·메뉴·바닥글을
한 곳에서 관리하려고 두었으니, 지면 내용을 고칠 때는 아래 PAGES의 해당
본문 문자열을 고치고 `python3 build.py`를 다시 실행하면 된다.
"""

from pathlib import Path

from _content import NOTES

ROOT = Path(__file__).resolve().parent
SITE = "https://kanghwayoung.github.io/michu"
OG_IMAGE = f"{SITE}/assets/img/og-cover.png"
DATE = "2026-12-06"
ASSET_V = "20261207h"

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
    <div class="head-utility">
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
        <a href="{HOME}" target="_blank" rel="noopener">미추홀구지역위원회 홈페이지</a>
        <span class="sep" aria-hidden="true">&middot;</span>
        <a href="{KAKAO}" target="_blank" rel="noopener">미추홀당원소통방</a>
        <span class="sep" aria-hidden="true">&middot;</span>
        <a href="{JOIN}" target="_blank" rel="noopener">조국혁신당 당원가입</a>
      </div>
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
<link rel="stylesheet" href="assets/css/style.css?v={ASSET_V}">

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
  <button type="button" class="lb-nav lb-prev" aria-label="이전 그림">&#8249;</button>
  <img alt="">
  <button type="button" class="lb-nav lb-next" aria-label="다음 그림">&#8250;</button>
  <p class="lb-count" aria-live="polite"></p>
</div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="assets/js/main.js?v={ASSET_V}"></script>
</body>
</html>
"""
    (ROOT / filename).write_text(html, encoding="utf-8")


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
# 이슈 & 뉴스 항목 (썸네일 · 제목 · 한 줄 요약 · 출처 · 원문)
# --------------------------------------------------------------------------
NEWS_ITEMS = [
    {
        "cat": "조국혁신당",
        "date": "2026.12.06",
        "title": "조국혁신당, 독도 방문 프로그램 일정 연기",
        "summary": "동해상 풍랑주의보로 12월 7~9일 2박 3일 일정을 연기했습니다. 선박 예약까지 마쳤지만 기상 악화로 참여자 안전을 먼저 판단했다고 밝혔습니다.",
        "img": "news-party-1.jpg",
        "alt": "조국혁신당 독도 방문 일정 연기 안내 웹자보",
        "src": "조국혁신당 웹자보 · 보도자료",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/10001",
    },
    {
        "cat": "조국혁신당",
        "date": "2026.12.06",
        "title": "“법관 여러분, 자중하십시오” — 조희대 탄핵 반대 움직임 규탄",
        "summary": "조희대 대법원장 탄핵에 반대하는 법관들의 집단행동을 규탄하고, 민주당에는 9일 의원총회 보고와 당일 국회 본회의 처리를 촉구했습니다.",
        "img": "news-party-2.jpg",
        "alt": "법관 여러분 자중하십시오 조국혁신당 웹자보",
        "src": "조국혁신당 웹자보",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/9998",
    },
    {
        "cat": "조국혁신당",
        "date": "2026.12.03",
        "title": "“내란 청산·사법 개혁은 물론 민생 돌봄을 본격화해야”",
        "summary": "이재명 대통령의 민생대전환위원회 구성 지시를 환영하며, 불평등 해소와 민생·복지 대연합을 지금 정치가 해야 할 일로 꼽았습니다.",
        "img": "news-party-3.jpg",
        "alt": "내란 청산과 사법 개혁은 물론 민생 돌봄을 본격화해야 합니다 웹자보",
        "src": "조국혁신당 웹자보",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/9977",
    },
    {
        "cat": "미추홀구",
        "date": "2026.12.05",
        "title": "미추홀구 신청사 설계안 공개…연면적 3만5,200㎡·주차 737대",
        "summary": "4일 주민설명회에서 새 설계안을 공개했습니다. 연면적을 2만5,750㎡에서 3만5,200㎡로 늘리고 주차는 630대에서 737대로 확충합니다. 총사업비는 기존 800억 원을 넘을 전망입니다.",
        "img": "news-michu-1.jpg",
        "alt": "미추홀구 신청사 건립 주민설명회 장면",
        "src": "경인일보 2026.12.05",
        "url": "https://www.kyeongin.com/article/1776030",
    },
    {
        "cat": "미추홀구",
        "date": "2026.12.04",
        "title": "미추홀구의회, 제3회 추경 수정 가결…난임시술비 2억 원 증액",
        "summary": "기정예산보다 약 320억 원 늘어난 1조2,874억 원 규모 추경을 처리했습니다. 난임시술비 지원에 구비 2억 원을 더했고, 내년 본예산 심사는 12월 18일 본회의에서 마무리됩니다.",
        "img": "news-michu-2.jpg",
        "alt": "미추홀구의회 본회의 장면",
        "src": "자치의정 2026.12.04",
        "url": "https://www.jachiuijeong.co.kr/ko-kr/articles/7590",
    },
    {
        "cat": "미추홀구",
        "date": "2026.12.04",
        "title": "포레나미추홀 공개공지, 금연구역으로 지정",
        "summary": "12월 1일부터 아인병원 앞 공개공지가 금연구역이 됐습니다. 내년 2월 말까지 계도한 뒤 3월부터 과태료를 부과합니다. 개정 조례를 현장에 적용한 첫 사례입니다.",
        "img": "news-michu-3.jpg",
        "alt": "포레나미추홀 공개공지 전경",
        "src": "인천교육일보 2026.12.04",
        "url": "https://www.in-ed.co.kr/news/articleView.html?idxno=35658",
    },
    {
        "cat": "미추홀구",
        "date": "2026.12.01",
        "title": "영화공간주안, 12월 3일부터 장르 영화 6편 상영",
        "summary": "‘완벽한 초대’, 4K 리마스터링 ‘인사이드 르윈’, ‘고래의 바다’ 등 6편을 상영합니다. 상영 시간표와 예매는 영화공간주안 누리집에서 확인할 수 있습니다.",
        "img": "news-michu-4.jpg",
        "alt": "영화 고래의 바다 포스터",
        "src": "국제뉴스 2026.12.01",
        "url": "https://www.gukjenews.com/news/articleView.html?idxno=3768605",
    },
    {
        "cat": "인천시·의정",
        "date": "2026.12.04",
        "title": "인천시의회 교육위, 2027년 시교육청 본예산 심의 완료",
        "summary": "5조 5,811억 원 규모 예산안을 12시간 넘는 심사 끝에 수정 가결했습니다. 2026년 본예산보다 2,923억 원(5.5%) 늘어난 규모입니다.",
        "img": "news-incheon-1.jpg",
        "alt": "인천시의회 교육위원회 회의 장면",
        "src": "인천광역시의회 보도자료 2026.12.04",
        "url": "https://www.icouncil.go.kr/bbs/bbsMsgDetail.do?bcd=report&msg_seq=4526",
    },
    {
        "cat": "기고",
        "date": "2026.12.05",
        "title": "[칼럼] 골목상권이 살아야 지역경제가 산다",
        "summary": "고물가와 임대료·인건비 부담, 소비 위축까지 겹친 골목상권의 현실을 짚고, 소상공인이 체감할 수 있는 네 가지 민생경제 정책을 제안했습니다.",
        "img": "news-column-1.jpg",
        "alt": "K채널 칼럼 필자 강화영",
        "src": "K채널 · 문상수 기자 2026.12.05",
        "url": U_KCHANNEL,
    },
]

# 당 웹자보 모음 (공식 웹자보 이미지 · 라이트박스)
WEBZINES = [
    {
        "title": "[2026.12.6] 개혁과 민생에는 연말 휴가가 없습니다",
        "img": "wz-1.jpg",
        "alt": "개혁과 민생에는 연말 휴가가 없습니다 — 조국혁신당 웹자보",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/9999",
        "date": "2026.12.06",
    },
    {
        "title": "[2026.12.03] 빛의 혁명 2주년 기념 최고위원회·국회의원 연석회의 모두발언",
        "img": "wz-2.jpg",
        "alt": "빛의 혁명 2주년 기념 최고위원회 및 국회의원 연석회의 모두발언 웹자보",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/9978",
        "date": "2026.12.03",
    },
    {
        "title": "[2026.12.01] 노무현 정신 훼손하는 ‘진영 갈라치기’를 강력 규탄한다 ①",
        "img": "wz-3.jpg",
        "alt": "노무현 정신 훼손하는 진영 갈라치기를 강력 규탄한다 웹자보",
        "url": "https://rebuildingkoreaparty.kr/media/webzine/detail/9953",
        "date": "2026.12.01",
    },
]


def _news_card(n: dict) -> str:
    return f"""        <a class="news-card" href="{n['url']}" target="_blank" rel="noopener" data-cat="{n['cat']}">
          <figure class="thumb"><img src="assets/img/{n['img']}" alt="{n['alt']}" loading="lazy" width="600" height="750"></figure>
          <p class="meta"><span class="cat">{n['cat']}</span> &middot; {n['date']}</p>
          <h3>{n['title']}</h3>
          <p class="summary">{n['summary']}</p>
          <p class="src">{n['src']} &middot; 원문 보기 &rarr;</p>
        </a>"""


def _wz_card(w: dict) -> str:
    return f"""        <figure class="wz">
          <button type="button" data-lightbox data-gallery="wz">
            <img src="assets/img/{w['img']}" alt="{w['alt']}" loading="lazy" width="480" height="600">
          </button>
          <figcaption><a href="{w['url']}" target="_blank" rel="noopener">{w['title']}</a></figcaption>
        </figure>"""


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
        <p class="label">COVER STORY</p>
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
        <a class="act-teaser" href="activities.html">
          <figure class="act-card">
            <img src="assets/img/act-1000days-group.jpg" alt="‘국민과 함께 한 1000일’ 케이크 앞에서 인천광역시당 당원들이 기념촬영한 모습" width="1200" height="800">
            <figcaption class="act-cap">‘국민과 함께 한 1000일’ 케이크 앞, 인천광역시당 당원 단체사진</figcaption>
          </figure>
        </a>
        <a class="act-teaser" href="activities.html">
          <figure class="act-card act-card--candle">
            <img src="assets/img/act-candle.jpg" alt="‘차블리’ 차규근 의원님과 ‘내란동조 조희대 탄핵하라!’ 손팻말을 들고 촛불 집회에 참석한 모습" width="1020" height="1200" loading="lazy">
            <figcaption class="act-cap">‘차블리’ 차규근 의원님과 ‘내란동조 조희대 탄핵하라!’ 촛불 집회 현장</figcaption>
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
          <figure class="thumb"><img src="assets/img/card-road-1.jpg" alt="미추홀 도로안전 리포트 카드뉴스 1장" loading="lazy"></figure>
          <div class="row-body">
            <p class="label">정책 &amp; 칼럼 &middot; 카드뉴스 &middot; 현장 노트</p>
            <h3 class="row-title">빙판길 위, 그리고 땅 아래 &mdash; 카드 7장과 현장 노트 20편</h3>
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

# --------------------------------------------------------------------------
# 이슈 & 뉴스
# --------------------------------------------------------------------------
NEWS_CARDS = "\n".join(_news_card(n) for n in NEWS_ITEMS)
WZ_CARDS = "\n".join(_wz_card(w) for w in WEBZINES)

NEWS_BODY = f"""    <div class="page-head">
      <p class="label">ISSUE &amp; NEWS &middot; 12월호</p>
      <h1>이슈 &amp; 뉴스</h1>
      <p class="lead">조국혁신당 중앙당의 공식 발표와 미추홀구&middot;인천의 소식을 추려 전합니다. 사진과 제목을 누르면 원문으로 바로 열립니다.</p>
    </div>

    <div class="filters" data-filters="#news-scope" role="group" aria-label="소식 분류">
      <button type="button" data-filter="all" aria-pressed="true">전체 9</button>
      <button type="button" data-filter="조국혁신당" aria-pressed="false">조국혁신당 3</button>
      <button type="button" data-filter="미추홀구" aria-pressed="false">미추홀구 4</button>
      <button type="button" data-filter="인천시·의정" aria-pressed="false">인천시&middot;의정 1</button>
      <button type="button" data-filter="기고" aria-pressed="false">기고 1</button>
    </div>

    <div class="news-grid" id="news-scope">
{NEWS_CARDS}
      <div class="empty" data-empty hidden>
        이 분류의 소식은 아직 없습니다. 다음 호에서 더 채웁니다.
      </div>
    </div>

    <section class="section" aria-labelledby="wz-title">
      <div class="sec-head">
        <div>
          <p class="label">WEBZINE</p>
          <h2 class="sec-title" id="wz-title">당 웹자보</h2>
        </div>
        <a class="more" href="https://rebuildingkoreaparty.kr/media/webzine" target="_blank" rel="noopener">조국혁신당 웹자보 전체 &rarr;</a>
      </div>
      <div class="wz-grid">
{WZ_CARDS}
      </div>
      <p class="notice">이미지를 누르면 크게 볼 수 있습니다. 웹자보는 조국혁신당 공식 홈페이지에 올라온 카드입니다.</p>
    </section>

    <p class="notice">조국혁신당 소식은 중앙당 공식 홈페이지(2026.12.06 확인)에서, 지역 소식은 해당 언론사 보도에서 그대로 옮겼습니다. 카드뉴스와 현장 노트 전문은 <a href="policy.html">정책 &amp; 칼럼</a> 지면에, 언론 기고는 이 지면의 링크 카드로 실었습니다.</p>"""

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

def _card_btn(group: str, i: int, total: int, img: str, alt: str) -> str:
    return f"""          <button type="button" data-gallery="{group}" data-src="assets/img/{img}" data-alt="{alt}">
            <img src="assets/img/{img}" alt="{alt}" loading="lazy" width="720" height="900">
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
RIGHTS_CARDS = "\n".join([
    _card_btn("rights", 1, 3, "card-rights-1.jpg", "1/3 예술인 공제사업 출범"),
    _card_btn("rights", 2, 3, "card-rights-2.jpg", "2/3 복지의 출발점, 예술활동증명"),
    _card_btn("rights", 3, 3, "card-rights-3.jpg", "3/3 2027 인천 예술창작지원"),
])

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
      <p class="lead">카드뉴스와 현장 노트를 매거진 안에서 그대로 폅니다. 카드를 누르면 장마다 크게 보고 넘겨 볼 수 있고, 글은 접힌 제목을 눌러 전문을 읽습니다.</p>
    </div>

    <nav class="jump" aria-label="이 지면의 갈래">
      <a href="#cards">카드뉴스</a>
      <a href="#columns">언론 기고</a>
      <a href="#notes">현장 노트</a>
      <a href="#videos">영상</a>
    </nav>

    <article class="story" id="cards">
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
# 연대 & 나눔 — 우리별
# --------------------------------------------------------------------------
SOLIDARITY_BODY = f"""    <div class="page-head">
      <p class="label">SOLIDARITY &amp; SHARING &middot; 시리즈</p>
      <h1>연대 &amp; 나눔</h1>
      <p class="lead">혼자서는 서기 어려운 사람 곁에 서는 일. 12월 창간호부터 매달 한 곳씩, 우리 동네에서 그 일을 하는 사람들과 그곳을 찾아갑니다.</p>
    </div>

    <p class="series"><span class="series-tag">12월 창간호 &middot; 시리즈 1편</span> 다음 호에 2편이 이어집니다.</p>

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
        <a class="info-card" href="policy.html">
          <p class="label">YOUTH</p>
          <h3>자립청년</h3>
          <p>보호가 끝난 뒤 홀로 첫 삶을 시작하는 청년들. 지역에서 무엇을 함께할 수 있을지 살펴보고, 필요한 연결을 찾아봅니다.</p>
          <span class="soon">정책 &amp; 칼럼 보기 &rarr;</span>
        </a>
        <a class="info-card" href="policy.html">
          <p class="label">WELFARE</p>
          <h3>보편복지</h3>
          <p>저소득층 지원에만 머물지 않고, 중간층이 겪는 역차별을 줄이는 보편복지의 관점으로 지역 현안을 다시 봅니다.</p>
          <span class="soon">정책 &amp; 칼럼 보기 &rarr;</span>
        </a>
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
      <p class="donate-lead">이 지면에 소개한 곳을 돕는 길은 각 기관의 공식 창구로 열려 있습니다. 이 안내는 다음 호에서도 같은 자리에 둡니다.</p>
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
    </section>

    <section class="section" aria-labelledby="one-line">
      <div class="sec-head">
        <div>
          <p class="label">ONE LINE</p>
          <h2 class="sec-title" id="one-line">한 줄 생각</h2>
        </div>
      </div>
      <div class="pending-box">
        <p class="label">12월 15일</p>
        <h2>사진 한 장에 생각 한 줄</h2>
        <p>12월 15일 창간호부터 사진 한 장에 생각 한 줄을 함께 싣습니다.</p>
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
         "카드뉴스와 칼럼, 현장 노트를 매거진 안에서 읽습니다.",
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
