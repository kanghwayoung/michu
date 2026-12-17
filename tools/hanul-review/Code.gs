/**
 * 월간 미추 — 한 줄 리뷰 백엔드 (Google Apps Script + Google Sheets)
 * 2026-12-18 테스트판.
 *
 * 배포: 배포 > 새 배포 > 유형 '웹 앱'
 *      실행 계정 '나' / 액세스 권한 '모든 사용자'
 * 주소: https://script.google.com/macros/s/<배포ID>/exec
 *
 * GET  /exec?limit=12&callback=cb   최신순 리뷰 JSON (JSONP)
 * POST /exec  (text/plain 본문에 JSON)  검증·필터 후 시트에 저장
 *
 * 시트 'reviews' 열: 시각 | 이름 | 내용 | 지면 | 상태
 *   상태가 'show'인 줄만 화면에 나온다. 악성 글은 그 칸을 'hide'로 바꾸면 바로 내려간다.
 */

var PROP_SHEET_ID = 'REVIEW_SHEET_ID';
var SHEET_NAME = 'reviews';
var MAX_NAME = 12;
var MAX_BODY = 120;
var MIN_ELAPSED_MS = 4000;        // 페이지를 연 뒤 이만큼 지나야 등록 (봇 차단)
var DUP_WINDOW_MS = 10 * 60 * 1000;
var FLOOD_WINDOW_MS = 10 * 60 * 1000;
var FLOOD_MAX = 12;               // 10분에 사이트 전체 12건까지만

// 링크·연락처
var BAD_LINK = /(https?:\/\/|www\.|\b[a-z0-9-]+\.(com|net|org|kr|io|me|co|ly|link|shop|store|xyz|top|site|click|info|biz)\b|텔레그램|오픈채팅|카톡|카카오톡|링크\s*클릭)/i;
// 홍보·도박·성인 상업 스팸
var PROMO = /(카지노|토토|바카라|먹튀|조건만남|출장마사지|비아그라|정력제|작업대출|대환대출|무직자대출|부업|재택알바|고수익|리딩방|가입코드|추천인|무료거부|광고문의|홍보문의|제휴문의|최저가|할인코드|경품|당첨|축하금|유흥|룸살롱|성인방)/i;
// 욕설·비속어
var PROFANITY = /(씨발|시발|씨팔|씨빨|쉬발|좆|좃|씹|개새끼|병신|븅신|지랄|닥쳐|꺼져|미친놈|미친년|엠창|조까|존나|졸라|개같|엿먹|꼴통|한남|김치녀|맘충|틀딱)/i;
var REPEAT = /(.)\1{9,}/;

function sheet_() {
  var props = PropertiesService.getScriptProperties();
  var id = props.getProperty(PROP_SHEET_ID);
  var ss = null;
  if (id) {
    try { ss = SpreadsheetApp.openById(id); } catch (err) { ss = null; }
  }
  if (!ss) {
    ss = SpreadsheetApp.create('월간 미추 한줄리뷰');
    props.setProperty(PROP_SHEET_ID, ss.getId());
  }
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) {
    sh = ss.insertSheet(SHEET_NAME);
    sh.appendRow(['시각', '이름', '내용', '지면', '상태']);
    sh.getRange('A1:E1').setFontWeight('bold');
    sh.setFrozenRows(1);
    sh.setColumnWidth(1, 150);
    sh.setColumnWidth(2, 120);
    sh.setColumnWidth(3, 480);
  }
  return sh;
}

function rows_(sh) {
  var last = sh.getLastRow();
  if (last < 2) return [];
  return sh.getRange(2, 1, last - 1, 5).getValues();
}

function doGet(e) {
  var p = (e && e.parameter) || {};
  var limit = Math.max(1, Math.min(parseInt(p.limit, 10) || 9, 30));
  var out = [];
  try {
    var all = rows_(sheet_());
    for (var i = all.length - 1; i >= 0 && out.length < limit; i--) {
      var st = String(all[i][4] || 'show').toLowerCase();
      if (st !== 'show') continue;
      out.push({
        n: String(all[i][1] || ''),
        t: String(all[i][2] || ''),
        d: all[i][0] ? new Date(all[i][0]).toISOString() : ''
      });
    }
  } catch (err) {
    return ContentService.createTextOutput(JSON.stringify({ ok: false, error: 'read_failed' }))
      .setMimeType(ContentService.MimeType.JSON);
  }
  var payload = JSON.stringify({ ok: true, count: out.length, reviews: out });
  var cb = String(p.callback || '');
  if (/^[A-Za-z_$][A-Za-z0-9_$.]{0,60}$/.test(cb)) {
    return ContentService.createTextOutput(cb + '(' + payload + ');')
      .setMimeType(ContentService.MimeType.JAVASCRIPT);
  }
  return ContentService.createTextOutput(payload).setMimeType(ContentService.MimeType.JSON);
}

function doPost(e) {
  var res;
  try {
    var data = {};
    if (e && e.postData && e.postData.contents) {
      try {
        data = JSON.parse(e.postData.contents);
      } catch (err) {
        data = (e && e.parameter) || {};
      }
    } else if (e && e.parameter) {
      data = e.parameter;
    }
    res = save_(data);
  } catch (err) {
    res = { ok: false, error: '서버에서 처리하지 못했습니다. 잠시 후 다시 시도해 주세요.' };
  }
  return ContentService.createTextOutput(JSON.stringify(res))
    .setMimeType(ContentService.MimeType.JSON);
}

function fail_(msg) {
  return { ok: false, error: msg };
}

function save_(data) {
  var name = String(data.name || '').replace(/\s+/g, ' ').trim();
  var body = String(data.body || '').replace(/[ \t]+/g, ' ').replace(/\n{2,}/g, '\n').trim();
  var hp = String(data.hp || '').trim();
  var elapsed = parseInt(data.elapsed, 10);
  var page = String(data.page || '').slice(0, 80);

  if (hp) return fail_('등록할 수 없습니다.');
  if (!(elapsed >= MIN_ELAPSED_MS)) return fail_('조금 더 읽어 보신 뒤 다시 등록해 주세요.');
  if (!name) return fail_('이름을 적어 주세요.');
  if (name.length > MAX_NAME) return fail_('이름은 ' + MAX_NAME + '자까지 쓸 수 있습니다.');
  if (body.length < 2) return fail_('내용을 조금 더 적어 주세요.');
  if (body.length > MAX_BODY) return fail_('내용은 ' + MAX_BODY + '자까지 쓸 수 있습니다.');
  if (BAD_LINK.test(name) || BAD_LINK.test(body)) return fail_('링크나 연락처가 들어간 글은 올릴 수 없습니다.');
  if (PROMO.test(body) || PROMO.test(name)) return fail_('광고로 보이는 글은 올릴 수 없습니다.');
  if (PROFANITY.test(body) || PROFANITY.test(name)) return fail_('고운 말로 한 줄 부탁드립니다.');
  if (REPEAT.test(body)) return fail_('같은 글자를 반복한 글은 올릴 수 없습니다.');

  var sh = sheet_();
  var all = rows_(sh);
  var now = Date.now();
  var recent = 0;
  for (var i = all.length - 1, k = 0; i >= 0 && k < 300; i--, k++) {
    var t = all[i][0] ? new Date(all[i][0]).getTime() : 0;
    if (!t || now - t > FLOOD_WINDOW_MS) continue;
    if (String(all[i][2] || '').trim() === body) return fail_('같은 글이 방금 올라왔습니다.');
    recent++;
  }
  if (recent >= FLOOD_MAX) return fail_('지금 등록이 몰리고 있습니다. 잠시 후 다시 시도해 주세요.');

  sh.appendRow([new Date(), name, body, page, 'show']);
  return { ok: true };
}
