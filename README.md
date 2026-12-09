# 월간 미추 (MICHU)

조국혁신당 미추홀구지역위원회 온라인 매거진입니다.
발행인 강화영 — 조국혁신당 미추홀구지역위원장.

- 공개 주소: <https://kanghwayoung.github.io/michu/>
- 매거진 주소 표기: `magazine.kanghwayoung.com` (도메인 연결 전까지 위 주소로 열립니다)
- 창간호: VOL. 01 · DECEMBER 2026 (2026년 12월 15일 발행 예정)

## 지면

| 파일 | 지면 | 내용 |
| --- | --- | --- |
| `index.html` | 표지 | 이달의 사진·한 줄 생각, 우리의 활동, 이달의 지면, 목소리·포토 갤러리 |
| `news.html` | 이슈 & 뉴스 | 조국혁신당 · 미추홀구 · 인천시·의정 소식 (분류 필터) |
| `policy.html` | 정책 & 칼럼 | 카드뉴스 · 50초 쇼츠 · 언론 기고 (예술문화 · 안전 · 현안 필터) |
| `history.html` | 역사 연재 | 1019 여순사건 심층 연재 전용관 — 회차 탭으로 한 편씩 보기 |
| `solidarity.html` | 연대 & 나눔 | 자립청년 · 보편복지 · 가톨릭재단 순수 후원 연계 |
| `activities.html` | 우리의 활동 | 당원 활동사진, 현장 기록, 다음 모임 공지 |
| `gallery.html` | 포토 갤러리 | 이달의 사진과 한 줄 생각 아카이브 |
| `voice.html` | 목소리 | 주민 제보 · 민원 · 제안 창구 안내 |
| `archive.html` | 지난 호 보기 | 호별 아카이브 |

## 구조

```
index.html, 404.html        루트: 창간 예고 「12월 15일, 창간합니다」 한 장 (지면으로 가는 링크 없음)
test1-8F3K2/                창간 전 작업 중인 1호 지면 10개 (링크·사이트맵에 넣지 않음)
build.py                    머리글·메뉴·바닥글과 지면 본문을 합쳐 HTML을 다시 만드는 스크립트
assets/css/style.css        전체 디자인 (색·판형·타이포)
assets/js/main.js           라이트박스 · 링크 복사 · 지면 필터 · 역사 연재 회차 탭
assets/img/                 og-cover-2026-12.png(공유 썸네일 1200×630), 카드뉴스·쇼츠 썸네일, 파비콘
tools/verify_ep3_page.py    제3편 원고(docx)와 지면 대조 검사
tools/verify_history_tabs.py 역사 연재 회차 탭 동작·가로 넘침 점검과 캡처(1440·390)
tools/make_og.py            파비콘과 옛 og-cover(2026-12-06)를 만든 스크립트
tools/make_og_cover_2026-12-09.py  확정 워드마크 SVG로 og-cover-2026-12.png를 다시 만드는 스크립트
```

`build.py`는 공통 부분을 한 곳에서 관리하려고 둔 것입니다. 지면 글자를 고칠 때는
`build.py` 안의 해당 `*_BODY` 문자열을 고친 뒤 아래처럼 다시 빌드합니다.

```
python3 build.py
python3 -m http.server 8000   # http://localhost:8000 에서 미리보기
```

빌드 결과물(HTML)도 함께 커밋하므로, `build.py`를 거치지 않고 HTML을 직접 고쳐도 됩니다.
대신 다음에 `build.py`를 다시 돌리면 그 수정이 덮어써집니다.

## 디자인 규칙

- 바탕 `#FCFBF9` · 잉크 `#26262B` · 웜그레이 `#73737A` · 괘선 `#D8D6D2` · 박스 `#F5F4F1`
- 핫핑크 `#D6287B`는 **마스트헤드 `MICHU`의 `I`, 활성 메뉴, 하트(`♥`), 극소수 포인트**에만 씁니다. 카드·배지에 남발하지 않습니다.
- PC·모바일 공통 중앙 1단 판형(최대 820px). 메뉴는 4열 × 2행 8개 전부 노출.
- 글꼴: DM Serif Display(영문 세리프) · Noto Serif KR(한글 세리프) · Pretendard/Noto Sans KR(본문) · Inter(영문 산스)

## 매달 발행할 때

1. **VOL 표기 바꾸기** — `build.py`의 `VOL. 01 · DECEMBER 2026`(머리글)과 지면별 `12월호` 표기, `index.html` 표지 문구를 다음 호로 고칩니다.
2. **사진 넣기** — `assets/img/`에 사진을 넣고, 표지·포토 갤러리의 `<figure class="ph">` 자리를 `<figure data-lightbox><img src="…" alt="…"></figure>`로 바꿉니다. 사진을 누르면 라이트박스로 크게 열립니다.
3. **기사 추가** — `news.html`·`policy.html`의 `.feature` / `.row-item` / `.card` 블록을 한 벌 복사해 내용을 바꿉니다. 분류 필터는 `data-cat="조국혁신당"` 같은 속성으로 걸리고, 필터 버튼의 숫자(`전체 2` 등)도 함께 고칩니다.
4. **지난 호 쌓기** — `archive.html`에 지난 호 카드를 추가하고, 그 호의 표지 이미지를 따로 보관합니다.
5. `python3 build.py` → 커밋 → push. GitHub Pages가 1분 안에 자동 반영합니다.

## 확인된 원문 링크 (2026-12-06 기준 HTTP 200)

- 미추홀 도로안전 리포트 No.1 카드뉴스 — <https://kanghwayoung.com/board/view/54/381> / <https://blog.naver.com/hwayoung-k/224505025260>
- 미추홀 도로안전 리포트 No.1 쇼츠 — <https://youtube.com/shorts/xcK0M-wQiXA>
- 예술인의 창작권 카드뉴스 — <https://blog.naver.com/hwayoung-k/224500350672> / 쇼츠 <https://youtube.com/shorts/_c6SiBtMD7Q>
- K채널 칼럼 「골목상권이 살아야 지역경제가 산다」(2026.12.05) — <https://www.kchannel.kr/news/articleView.html?idxno=213874>
- 2026 인천광역시당 송년회 안내 — <https://kanghwayoung.com/board/view/53> / 참가 신청 <https://naver.me/GRDrsyLg>
- 미추홀당원소통방 오픈채팅 — <https://open.kakao.com/o/gtXM7IVi>
- 조국혁신당 당원가입 — <https://rebuildingkoreaparty.kr/signup/agree-terms>

## 창간 전 구조 (2026-12-09 ~ 12-15)

- 지면 10개는 `build.py`의 `MAG = "test1-8F3K2"` 폴더에 만들어집니다. 공용 `assets/`는 루트에
  두고 지면에서는 `../assets/`로 참조합니다. 이 주소는 어디에서도 링크하지 않고 `sitemap.xml`에도 없습니다.
- 루트(`/`)는 창간 예고 한 장입니다(`build.py`의 `TEASER_HEAD`, `teaser_page()`).
- 12월 15일 되돌리는 절차는 `work/vol01-rename-2026-12-15.md`(저장소 밖 로컬 작업 폴더)에 정리해 두었습니다.

## 창간 전 미리보기 상태 (2026-12-15까지)

- 모든 지면 `<head>`에 `<meta name="robots" content="noindex, nofollow">`가 들어 있습니다.
- `robots.txt`는 `User-agent: * / Disallow: /`로 검색엔진 수집을 막아 둡니다.
- **정식 오픈(12월 15일) 때 할 일**: `build.py`의 robots 메타 한 줄을 지우고,
  `robots.txt`를 아래처럼 되돌린 뒤 다시 빌드해 push합니다.

```
User-agent: *
Allow: /

Sitemap: https://kanghwayoung.github.io/michu/sitemap.xml
```

## 방문 통계

`build.py`의 `<head>` 안에 Cloudflare Web Analytics와 GA4 스크립트 자리를 주석으로 두었습니다.
토큰(또는 `G-XXXXXXX`)을 넣고 주석을 풀면 바로 집계됩니다.

## 커스텀 도메인(magazine.kanghwayoung.com) 연결

1. 도메인 관리(Cloudflare)에서 `magazine` CNAME → `kanghwayoung.github.io`
2. 저장소 Settings → Pages → Custom domain 에 `magazine.kanghwayoung.com` 입력
3. 이 저장소 루트에 `CNAME` 파일(`magazine.kanghwayoung.com`)을 추가

도메인 연결 전에 `CNAME` 파일만 먼저 올리면 github.io 주소가 열리지 않으니, DNS를 먼저 걸고 함께 진행합니다.

## 자료 원칙

창간 전까지는 **확인된 자료만** 싣습니다. 아직 받지 못한 코너(1019 여순사건 본문, 이달의 사진, 활동사진 등)는
"12월 15일 창간호 자료 반영 예정" 시안 상태로 두고, 없는 기사나 숫자를 지어내지 않습니다.
