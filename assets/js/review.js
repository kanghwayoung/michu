/* 월간 미추 — 한 줄 리뷰 (2026-12-18 테스트)
   · GET  : 최신순 목록을 JSONP로 받아 3줄씩 롤링
   · POST : 이름·내용을 보내고, 목록을 다시 받아 방금 글이 맨 위에 붙었는지 확인
   · 글쓴이 수정·삭제 없음. 서버(Google Apps Script)가 한 번 더 검증한다.
*/
(function () {
  'use strict';

  var API = 'https://script.google.com/macros/s/AKfycbxU9aKktYPevzj13DLdBgnhgEIrkJ3mOQ9WnmFoe-pW_m48Q931LPHxGqfyp92ngMA/exec';
  var SHOW = 3;          // 한 번에 보이는 줄 수
  var TICK = 5000;       // 롤링 간격
  var HOLD = 12000;      // 방금 쓴 글을 맨 위에 붙들어 두는 시간
  var POLL = 30000;      // 새 리뷰 확인 주기
  var MAX_NAME = 12;
  var MAX_BODY = 120;
  var MIN_ELAPSED_MS = 4000;

  var listEl = document.getElementById('review-list');
  var form = document.getElementById('review-form');
  if (!listEl || !form) return;

  var nameEl = document.getElementById('rv-name');
  var bodyEl = document.getElementById('rv-body');
  var hpEl = document.getElementById('rv-site');
  var msgEl = document.getElementById('review-msg');
  var countEl = document.getElementById('review-count');
  var submitEl = form.querySelector('.review-submit');

  var t0 = Date.now();
  var items = [];
  var idx = 0;
  var holdUntil = 0;
  var newestKey = '';
  var timer = null;
  var busy = false;

  /* ---------- 서버와 같은 기준의 사전 점검 ---------- */
  var BAD_LINK = /(https?:\/\/|www\.|\b[a-z0-9-]+\.(com|net|org|kr|io|me|co|ly|link|shop|store|xyz|top|site|click|info|biz)\b|텔레그램|오픈채팅|카톡|카카오톡|링크\s*클릭)/i;
  var PROMO = /(카지노|토토|바카라|먹튀|조건만남|출장마사지|비아그라|정력제|작업대출|대환대출|무직자대출|부업|재택알바|고수익|리딩방|가입코드|추천인|무료거부|광고문의|홍보문의|제휴문의|최저가|할인코드|경품|당첨|축하금|유흥|룸살롱|성인방)/i;
  var PROFANITY = /(씨발|시발|씨팔|씨빨|쉬발|좆|좃|씹|개새끼|병신|븅신|지랄|닥쳐|꺼져|미친놈|미친년|엠창|조까|존나|졸라|개같|엿먹|꼴통|한남|김치녀|맘충|틀딱)/i;
  var REPEAT = /(.)\1{9,}/;

  function precheck(name, body) {
    if (Date.now() - t0 < MIN_ELAPSED_MS) return '조금 더 읽어 보신 뒤 다시 등록해 주세요.';
    if (!name) return '이름을 적어 주세요.';
    if (name.length > MAX_NAME) return '이름은 ' + MAX_NAME + '자까지 쓸 수 있습니다.';
    if (body.length < 2) return '내용을 조금 더 적어 주세요.';
    if (body.length > MAX_BODY) return '내용은 ' + MAX_BODY + '자까지 쓸 수 있습니다.';
    if (BAD_LINK.test(name) || BAD_LINK.test(body)) return '링크나 연락처가 들어간 글은 올릴 수 없습니다.';
    if (PROMO.test(body) || PROMO.test(name)) return '광고로 보이는 글은 올릴 수 없습니다.';
    if (PROFANITY.test(body) || PROFANITY.test(name)) return '고운 말로 한 줄 부탁드립니다.';
    if (REPEAT.test(body)) return '같은 글자를 반복한 글은 올릴 수 없습니다.';
    return '';
  }

  /* ---------- JSONP ---------- */
  function jsonp(url, cb) {
    var name = '__michuRv' + Date.now().toString(36) + Math.floor(Math.random() * 1000);
    var s = document.createElement('script');
    var finished = false;
    function cleanup() {
      try { delete window[name]; } catch (e) { window[name] = undefined; }
      if (s.parentNode) s.parentNode.removeChild(s);
    }
    window[name] = function (data) {
      if (finished) return;
      finished = true;
      cb(data);
      cleanup();
    };
    s.onerror = function () {
      if (finished) return;
      finished = true;
      cb(null);
      cleanup();
    };
    s.async = true;
    s.src = url + (url.indexOf('?') < 0 ? '?' : '&') + 'callback=' + name;
    document.body.appendChild(s);
  }

  /* ---------- 그리기 ---------- */
  function say(text, isError) {
    if (!msgEl) return;
    msgEl.textContent = text || '';
    msgEl.className = isError ? 'review-msg is-error' : 'review-msg';
  }

  function updateCount() {
    if (!countEl || !bodyEl) return;
    countEl.textContent = bodyEl.value.length + ' / ' + MAX_BODY;
  }

  function render() {
    while (listEl.firstChild) listEl.removeChild(listEl.firstChild);
    if (!items.length) {
      var empty = document.createElement('li');
      empty.className = 'review-empty';
      empty.textContent = '아직 남긴 한 줄이 없습니다. 첫 한 줄을 남겨 보세요.';
      listEl.appendChild(empty);
      return;
    }
    var n = Math.min(SHOW, items.length);
    for (var k = 0; k < n; k++) {
      var it = items[(idx + k) % items.length];
      if (!it || !it.t) continue;
      var li = document.createElement('li');
      li.className = 'review-item' + (newestKey && it.d === newestKey ? ' is-new' : '');
      li.style.animationDelay = (k * 60) + 'ms';
      var nm = document.createElement('span');
      nm.className = 'review-name';
      nm.textContent = it.n || '익명';
      var tx = document.createElement('span');
      tx.className = 'review-text';
      tx.textContent = it.t;
      li.appendChild(nm);
      li.appendChild(tx);
      listEl.appendChild(li);
    }
  }

  function startRoll() {
    if (timer) { clearInterval(timer); timer = null; }
    if (items.length <= SHOW) return;
    timer = setInterval(function () {
      if (Date.now() < holdUntil) return;
      idx = (idx + 1) % items.length;
      render();
    }, TICK);
  }

  /* ---------- 목록 받기 ---------- */
  function load(silent) {
    jsonp(API + '?limit=20&t=' + Date.now(), function (data) {
      if (!data || !data.ok || !data.reviews) return;
      var next = data.reviews;
      var head = items[0], top = next[0];
      var changed = !head || !top || head.d !== top.d || head.t !== top.t || next.length !== items.length;
      items = next;
      if (changed) {
        if (Date.now() >= holdUntil) idx = 0;
        render();
        startRoll();
      }
      if (!top && !silent) say('', false);
    });
  }

  /* ---------- 등록 ---------- */
  function payloadFor(name, body) {
    return JSON.stringify({
      name: name,
      body: body,
      hp: hpEl ? hpEl.value : '',
      elapsed: Date.now() - t0,
      page: location.pathname
    });
  }

  function confirmPost(name, body, tries) {
    tries = tries || 0;
    jsonp(API + '?limit=20&t=' + Date.now(), function (data) {
      var found = null;
      if (data && data.ok && data.reviews) {
        for (var i = 0; i < data.reviews.length; i++) {
          if (data.reviews[i].t === body && data.reviews[i].n === name) {
            found = data.reviews[i];
            break;
          }
        }
      }
      if (found) {
        items = data.reviews;
        idx = 0;
        newestKey = found.d;
        holdUntil = Date.now() + HOLD;
        render();
        startRoll();
        window.setTimeout(function () { newestKey = ''; render(); }, HOLD);
        if (nameEl) nameEl.value = '';
        if (bodyEl) bodyEl.value = '';
        updateCount();
        say('한 줄 남겼습니다. 고맙습니다.', false);
        busy = false;
        submitEl.disabled = false;
        return;
      }
      if (tries < 3) {
        window.setTimeout(function () { confirmPost(name, body, tries + 1); }, 1500);
        return;
      }
      say('등록이 확인되지 않았습니다. 잠시 뒤 다시 시도해 주세요.', true);
      busy = false;
      submitEl.disabled = false;
    });
  }

  function send(payload, onDone) {
    if (window.fetch) {
      fetch(API, {
        method: 'POST',
        mode: 'no-cors',
        headers: { 'Content-Type': 'text/plain;charset=UTF-8' },
        body: payload
      }).then(function () {
        window.setTimeout(onDone, 800);
      }).catch(function () {
        if (navigator.sendBeacon) {
          navigator.sendBeacon(API, new Blob([payload], { type: 'text/plain;charset=UTF-8' }));
        }
        window.setTimeout(onDone, 1500);
      });
      return;
    }
    if (navigator.sendBeacon) {
      navigator.sendBeacon(API, new Blob([payload], { type: 'text/plain;charset=UTF-8' }));
      window.setTimeout(onDone, 1200);
    }
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (busy) return;
    var name = (nameEl.value || '').replace(/\s+/g, ' ').trim();
    var body = (bodyEl.value || '').replace(/\s+/g, ' ').trim();
    var err = precheck(name, body);
    if (err) { say(err, true); return; }
    busy = true;
    submitEl.disabled = true;
    say('남기는 중…', false);
    send(payloadFor(name, body), function () { confirmPost(name, body); });
  });

  if (bodyEl) bodyEl.addEventListener('input', updateCount);

  /* ---------- 시작 ---------- */
  updateCount();
  render();
  load(false);
  window.setInterval(function () { load(true); }, POLL);
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) load(true);
  });
})();
