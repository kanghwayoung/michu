/* 월간 미추 — 공통 스크립트
   · 라이트박스(이미지 확대)
   · 링크 복사(공유)
   · 지면 필터
*/
(function () {
  'use strict';

  /* ---------- 라이트박스 ---------- */
  var lb = document.getElementById('lightbox');
  var lbImg = lb ? lb.querySelector('img') : null;

  function openLightbox(src, alt) {
    if (!lb || !lbImg) return;
    lbImg.src = src;
    lbImg.alt = alt || '';
    lb.classList.add('on');
    document.documentElement.style.overflow = 'hidden';
    var closeBtn = lb.querySelector('.lb-close');
    if (closeBtn) closeBtn.focus();
  }

  function closeLightbox() {
    if (!lb) return;
    lb.classList.remove('on');
    lbImg.removeAttribute('src');
    document.documentElement.style.overflow = '';
  }

  document.addEventListener('click', function (e) {
    var trigger = e.target.closest('[data-lightbox]');
    if (trigger) {
      e.preventDefault();
      var img = trigger.querySelector('img');
      var src = trigger.getAttribute('data-lightbox') || (img && img.src);
      if (src) openLightbox(src, img ? img.alt : '');
      return;
    }
    if (e.target === lb || e.target.closest('.lb-close')) {
      closeLightbox();
    }
  });

  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && lb && lb.classList.contains('on')) closeLightbox();
  });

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
  document.querySelectorAll('[data-filters]').forEach(function (group) {
    var scope = document.querySelector(group.getAttribute('data-filters'));
    if (!scope) return;
    var items = scope.querySelectorAll('[data-cat]');
    var empty = scope.querySelector('[data-empty]');
    var buttons = group.querySelectorAll('button[data-filter]');

    function apply(filter) {
      var shown = 0;
      items.forEach(function (item) {
        var cats = (item.getAttribute('data-cat') || '').split('|');
        var match = filter === 'all' || cats.indexOf(filter) !== -1;
        item.hidden = !match;
        if (match) shown += 1;
      });
      // 분류를 걸었을 때 비게 되는 묶음(카드 묶음·쇼츠 묶음)은 통째로 감춘다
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
