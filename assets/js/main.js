/* 월간 미추 — 공통 스크립트
   · 라이트박스(이미지 확대, 여러 장 넘기기)
   · 링크 복사(공유)
   · 지면 필터
*/
(function () {
  'use strict';

  /* ---------- 라이트박스 ---------- */
  var lb = document.getElementById('lightbox');
  var lbImg = lb ? lb.querySelector('img') : null;
  var lbCount = lb ? lb.querySelector('.lb-count') : null;
  var group = [];
  var idx = 0;

  function render() {
    var item = group[idx];
    if (!item || !lbImg) return;
    lbImg.src = item.src;
    lbImg.alt = item.alt || '';
    if (lbCount) lbCount.textContent = (idx + 1) + ' / ' + group.length;
    lb.classList.toggle('multi', group.length > 1);
  }

  function openLightbox(items, start) {
    if (!lb || !lbImg || !items.length) return;
    group = items;
    idx = start || 0;
    render();
    lb.classList.add('on');
    document.documentElement.style.overflow = 'hidden';
    var closeBtn = lb.querySelector('.lb-close');
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    if (!lb) return;
    lb.classList.remove('on', 'multi');
    lbImg.removeAttribute('src');
    document.documentElement.style.overflow = '';
  }

  function step(dir) {
    if (group.length < 2) return;
    idx = (idx + dir + group.length) % group.length;
    render();
  }

  /* 같은 data-gallery 값을 가진 그림을 한 묶음으로 본다.
     묶음이 없으면 그 그림 하나만 연다. */
  function collect(trigger) {
    var key = trigger.getAttribute('data-gallery');
    var list = [];
    if (key) {
      var scope = trigger.closest('[data-cards]') || document;
      var nodes = scope.querySelectorAll('[data-gallery="' + key + '"]');
      Array.prototype.forEach.call(nodes, function (node) {
        var img = node.querySelector('img');
        var src = node.getAttribute('data-src') || (img && img.src);
        if (src) list.push({ src: src, alt: img ? img.alt : '' });
      });
      var start = Array.prototype.indexOf.call(nodes, trigger);
      return { items: list, start: start < 0 ? 0 : start };
    }
    var only = trigger.querySelector('img');
    var onlySrc = trigger.getAttribute('data-src') || (only && only.src);
    return onlySrc ? { items: [{ src: onlySrc, alt: only ? only.alt : '' }], start: 0 } : null;
  }

  document.addEventListener('click', function (e) {
    var nav = e.target.closest('.lb-prev, .lb-next');
    if (nav) {
      step(nav.classList.contains('lb-prev') ? -1 : 1);
      return;
    }
    var trigger = e.target.closest('[data-lightbox], [data-gallery]');
    if (trigger && lb && !lb.contains(trigger)) {
      e.preventDefault();
      var picked = collect(trigger);
      if (picked) openLightbox(picked.items, picked.start);
      return;
    }
    if (e.target === lb || e.target.closest('.lb-close')) {
      closeLightbox();
    }
  });

  document.addEventListener('keydown', function (e) {
    if (!lb || !lb.classList.contains('on')) return;
    if (e.key === 'Escape') closeLightbox();
    if (e.key === 'ArrowLeft') step(-1);
    if (e.key === 'ArrowRight') step(1);
  });

  /* 넘기기는 좌우로 밀어도 된다 */
  var touchX = null;
  if (lb) {
    lb.addEventListener('touchstart', function (e) {
      touchX = e.touches[0].clientX;
    }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (touchX === null) return;
      var dx = e.changedTouches[0].clientX - touchX;
      if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
      touchX = null;
    }, { passive: true });
  }

  /* ---------- 맨 위로 ---------- */
  var toTop = document.getElementById('to-top');
  if (toTop) {
    var reduceMotion = window.matchMedia
      ? window.matchMedia('(prefers-reduced-motion: reduce)')
      : null;

    function syncToTop() {
      toTop.classList.toggle('on', window.scrollY > 600);
    }
    window.addEventListener('scroll', syncToTop, { passive: true });
    syncToTop();

    toTop.addEventListener('click', function () {
      var still = reduceMotion && reduceMotion.matches;
      if (still || !window.scrollTo) {
        window.scrollTo(0, 0);
      } else {
        try {
          window.scrollTo({ top: 0, behavior: 'smooth' });
        } catch (err) {
          window.scrollTo(0, 0);
        }
      }
      /* 맨 위로 올라간 뒤 초점은 머리말로 옮긴다(버튼이 숨으면 초점을 잃지 않도록) */
      var head = document.querySelector('.masthead a');
      if (head && head.focus) {
        try { head.focus({ preventScroll: true }); }
        catch (err2) { head.focus(); }
      }
    });
  }

  /* ---------- 토스트 ---------- */
  var toast = document.getElementById('toast');
  var toastTimer = null;
  function showToast(msg) {
    if (!toast) return;
    toast.textContent = msg;
    toast.classList.add('on');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toast.classList.remove('on'); }, 2200);
  }

  /* ---------- 링크 복사 ---------- */
  function copyText(text) {
    if (navigator.clipboard && window.isSecureContext) {
      return navigator.clipboard.writeText(text);
    }
    return new Promise(function (resolve, reject) {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand('copy') ? resolve() : reject();
      } catch (err) {
        reject(err);
      } finally {
        document.body.removeChild(ta);
      }
    });
  }

  document.querySelectorAll('[data-share]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var url = window.location.origin + window.location.pathname;
      copyText(url).then(function () {
        showToast('링크를 복사했습니다');
      }).catch(function () {
        showToast('주소창의 주소를 복사해 주세요');
      });
    });
  });

  /* ---------- 지면 필터 ---------- */
  document.querySelectorAll('[data-filters]').forEach(function (groupEl) {
    var scope = document.querySelector(groupEl.getAttribute('data-filters'));
    if (!scope) return;
    var items = scope.querySelectorAll('[data-cat]');
    var empty = scope.querySelector('[data-empty]');
    var buttons = groupEl.querySelectorAll('button[data-filter]');

    function apply(filter) {
      var shown = 0;
      items.forEach(function (item) {
        var cats = (item.getAttribute('data-cat') || '').split('|');
        var match = filter === 'all' || cats.indexOf(filter) !== -1;
        item.hidden = !match;
        if (match) shown += 1;
      });
      /* 분류를 걸었을 때 비게 되는 묶음은 통째로 감춘다 */
      scope.querySelectorAll('.card-grid, .video-rows').forEach(function (box) {
        var hasVisible = Array.prototype.some.call(box.children, function (child) {
          return !child.hidden;
        });
        box.hidden = !hasVisible;
      });
      if (empty) empty.hidden = shown !== 0;
      buttons.forEach(function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-filter') === filter));
      });
    }

    buttons.forEach(function (b) {
      b.addEventListener('click', function () {
        apply(b.getAttribute('data-filter'));
      });
    });

    apply('all');
  });
})();
