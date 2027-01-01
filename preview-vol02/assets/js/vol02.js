/* 월간 미추 VOL. 02 — 1월호 프리뷰 보조 스크립트
   1) 역사 연재 — 창간호 main.js 는 회차 탭 기본값을 제1편(#ep1)으로 잡는다.
      1월호 지면에는 제5~8편만 있어서 그대로 두면 편이 모두 감춰지므로,
      주소에 맞는 편이 없을 때 첫 편(제5편)을 다시 보여 준다.
   2) 정책 & 칼럼 — 분류 탭 아래 2차 편별 탭과 #col-... 해시 딥링크.
      #col-ja·#col-mh·#col-jp 는 현안, #col-culture·#col-museum 은 문화예술을 자동으로 연다.
   3) 카드뉴스 가로 1줄 스트립 — 이전·다음 화살표. */
(function () {
  'use strict';

  /* ---------- 역사 연재 회차 탭 보정 ---------- */
  var panels = Array.prototype.slice.call(document.querySelectorAll('main .episode[id]'));
  if (panels.length) {
    var first = panels[0];
    var m = /^#ep(\d+)$/.exec(window.location.hash || '');
    var hashed = m ? panels.filter(function (p) { return p.id === 'ep' + m[1]; })[0] : null;
    if (!hashed) {
      panels.forEach(function (p) {
        var on = p === first;
        p.classList.toggle('is-active', on);
        p.style.display = on ? '' : 'none';
      });

      var firstNum = first.id.replace('ep', '');
      var tabs = Array.prototype.slice.call(document.querySelectorAll('[data-ep-tab]'));
      tabs.forEach(function (t) {
        var on = t.getAttribute('data-ep-tab') === firstNum;
        t.classList.toggle('is-active', on);
        if (on) t.setAttribute('aria-current', 'true');
        else t.removeAttribute('aria-current');
      });
    }
  }

  /* ---------- 정책 & 칼럼 — 편별 탭 · 딥링크 ---------- */
  var pieces = Array.prototype.slice.call(document.querySelectorAll('main .piece[id]'));
  var pieceTabs = Array.prototype.slice.call(document.querySelectorAll('[data-piece-tab]'));
  var catTabs = Array.prototype.slice.call(document.querySelectorAll('[data-cat-tab]'));
  var catPanels = Array.prototype.slice.call(document.querySelectorAll('[data-cat-panel]'));

  if (pieces.length && pieceTabs.length) {
    var catBar = document.querySelector('.cat-tabs');
    var pieceBar = document.querySelector('.piece-tabs');
    var stillMotion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

    function pieceFromHash() {
      var mm = /^#col-([a-z0-9-]+)$/.exec(window.location.hash || '');
      if (!mm) return null;
      return pieces.some(function (p) { return p.id === 'col-' + mm[1]; }) ? mm[1] : null;
    }

    function catFromHash() {
      var mm = /^#cat-([a-z0-9-]+)$/.exec(window.location.hash || '');
      return mm ? mm[1] : null;
    }

    function catOfPiece(key) {
      var p = document.getElementById('col-' + key);
      var panel = p ? p.closest('[data-cat-panel]') : null;
      return panel ? panel.getAttribute('data-cat-panel') : null;
    }

    function activePieceInCat(cat) {
      var panel = document.querySelector('[data-cat-panel="' + cat + '"]');
      if (!panel) return null;
      var on = panel.querySelector('.piece.is-active') || panel.querySelector('.piece');
      return on ? on.getAttribute('data-piece') : null;
    }

    function showCat(name) {
      if (!catPanels.length) return false;
      var found = false;
      catPanels.forEach(function (panel) {
        var on = panel.getAttribute('data-cat-panel') === name;
        panel.classList.toggle('is-active', on);
        panel.style.display = on ? '' : 'none';
        if (on) found = true;
      });
      if (!found) return false;
      catTabs.forEach(function (link) {
        var on = link.getAttribute('data-cat-tab') === name;
        link.classList.toggle('is-active', on);
        if (on) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      });
      return true;
    }

    function showPiece(key) {
      var target = document.getElementById('col-' + key);
      if (!target || target.className.indexOf('piece') === -1) return false;
      /* 편별 활성 상태는 분류(현안/문화예술)마다 하나씩 따로 기억한다. */
      var panel = target.closest('[data-cat-panel]');
      var scope = panel ? Array.prototype.slice.call(panel.querySelectorAll('.piece')) : pieces;
      scope.forEach(function (p) {
        p.classList.toggle('is-active', p === target);
      });
      pieceTabs.forEach(function (t) {
        var on = t.getAttribute('data-piece-tab') === key;
        t.classList.toggle('is-active', on);
        if (on) t.setAttribute('aria-current', 'true');
        else t.removeAttribute('aria-current');
      });
      var cat = catOfPiece(key);
      if (cat) showCat(cat);
      return true;
    }

    function setHash(hash) {
      if (window.location.hash === hash) return;
      try {
        window.history.replaceState(null, '', hash);
      } catch (err) {
        window.location.hash = hash;
      }
    }

    function scrollToEl(el, smooth, offset) {
      if (!el) return;
      var y = el.getBoundingClientRect().top
        + (window.pageYOffset || document.documentElement.scrollTop) - offset;
      if (y < 0) y = 0;
      if (!smooth || (stillMotion && stillMotion.matches) || !window.scrollTo) {
        window.scrollTo(0, y);
        return;
      }
      try {
        window.scrollTo({ top: y, behavior: 'smooth' });
      } catch (err) {
        window.scrollTo(0, y);
      }
    }

    pieceTabs.forEach(function (link) {
      link.addEventListener('click', function (e) {
        var key = link.getAttribute('data-piece-tab');
        if (!key || !showPiece(key)) return;
        e.preventDefault();
        setHash('#col-' + key);
        /* 탭은 제자리에서 부드럽게 — 편별 탭 바가 화면 맨 위에 오게 둔다. */
        scrollToEl(pieceBar, true, 10);
      });
    });

    /* 분류 탭을 누르면 그 분류에서 보고 있던 편의 딥링크(#col-...)로 주소를 남긴다.
       분류 전환 자체는 main.js 가 먼저 처리하므로 여기서는 주소만 맞춘다. */
    catTabs.forEach(function (link) {
      link.addEventListener('click', function () {
        var cat = link.getAttribute('data-cat-tab');
        var key = activePieceInCat(cat);
        if (key) setHash('#col-' + key);
      });
    });

    function applyFromHash(smooth) {
      var pk = pieceFromHash();
      if (pk) {
        showPiece(pk);
        scrollToEl(catBar || pieceBar, smooth, 10);
        return true;
      }
      var cat = catFromHash();
      if (cat) {
        var key = activePieceInCat(cat);
        if (key) showPiece(key);
        return true;
      }
      return false;
    }

    var initialPk = pieceFromHash();
    if (!applyFromHash(false)) {
      /* 기본 진입: 현안 → 1. 용현·학익 */
      showCat('hyeonan');
      showPiece(activePieceInCat('hyeonan') || pieces[0].getAttribute('data-piece'));
    }
    /* 편 딥링크로 들어오면 브라우저 기본 앵커 이동이 기사 중간에 떨어뜨린다.
       분류·편별 탭이 함께 보이는 자리(분류 탭 바)로 자리를 맞춰 준다. */
    if (initialPk) {
      var landOnTabs = function () { scrollToEl(catBar || pieceBar, false, 10); };
      if (document.readyState === 'complete') window.setTimeout(landOnTabs, 120);
      else window.addEventListener('load', function () { window.setTimeout(landOnTabs, 120); });
      window.setTimeout(landOnTabs, 450);
    }

    window.addEventListener('hashchange', function () {
      var pk = pieceFromHash();
      if (applyFromHash(false) && pk) {
        /* 같은 문서 안에서 해시만 바뀌면 브라우저 기본 앵커 이동이 뒤따라
           기사 중간으로 내려가므로, 분류·편별 탭 자리로 다시 맞춘다. */
        var fix = function () { scrollToEl(catBar || pieceBar, false, 10); };
        window.setTimeout(fix, 0);
        window.setTimeout(fix, 140);
      }
    });

    /* ---------- 카드뉴스 가로 스트립 화살표 ---------- */
    Array.prototype.forEach.call(document.querySelectorAll('.card-block'), function (block) {
      var strip = block.querySelector('.card-gallery');
      var prev = block.querySelector('[data-cg-prev]');
      var next = block.querySelector('[data-cg-next]');
      if (!strip || !prev || !next) return;

      function stepSize() {
        var card = strip.querySelector('button');
        if (!card) return 0;
        var cs = window.getComputedStyle(strip);
        var gap = parseFloat(cs.columnGap || cs.gap) || 10;
        return card.getBoundingClientRect().width + gap;
      }
      function sync() {
        var max = strip.scrollWidth - strip.clientWidth;
        var none = max <= 2;
        block.classList.toggle('is-single', none);
        prev.disabled = none || strip.scrollLeft <= 1;
        next.disabled = none || strip.scrollLeft >= max - 1;
      }
      function go(dir) {
        var left = dir * stepSize();
        if (strip.scrollBy) {
          try {
            strip.scrollBy({ left: left, behavior: 'smooth' });
          } catch (err) {
            strip.scrollLeft += left;
          }
        } else {
          strip.scrollLeft += left;
        }
      }
      prev.addEventListener('click', function () { go(-1); });
      next.addEventListener('click', function () { go(1); });
      strip.addEventListener('scroll', sync, { passive: true });
      window.addEventListener('resize', sync);
      sync();
    });
  }
})();
