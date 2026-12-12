/* 월간 미추 — 공통 스크립트
   · 라이트박스(이미지 확대, 여러 장 넘기기)
   · 링크 복사(공유)
   · 지면 필터
   · 역사 연재 회차 탭(#ep1·#ep2·#ep3)
   · 정책 지면 카드뉴스 분류 탭(안전·문화예술·현안)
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

  /* ---------- 역사 연재 회차 탭 ----------
     세 편을 다 DOM 에 두고 한 번에 한 편만 보여 준다. 주소 해시(#ep1~)와
     탭 버튼이 같은 상태를 가리키며, 이전·다음 편 버튼도 같은 길로 움직인다. */
  var epTabs = Array.prototype.slice.call(document.querySelectorAll('[data-ep-tab]'));
  var epPanels = Array.prototype.slice.call(document.querySelectorAll('main .episode[id]'));
  if (epTabs.length && epPanels.length) {
    var tabBar = document.querySelector('.ep-tabs');
    var stillMotion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

    function epFromHash() {
      var m = /^#ep(\d+)$/.exec(window.location.hash || '');
      return m ? m[1] : null;
    }

    function scrollToTabs(smooth) {
      if (!tabBar) return;
      var y = tabBar.getBoundingClientRect().top
        + (window.pageYOffset || document.documentElement.scrollTop) - 10;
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

    function showEp(num) {
      var found = false;
      epPanels.forEach(function (panel) {
        var on = panel.id === 'ep' + num;
        panel.classList.toggle('is-active', on);
        /* 주소에 #epN 이 붙은 채 들어온 경우, replaceState 로 주소만 바꿔도
           :target 은 처음 연 편에 남는다. 그래서 감출 편은 display 도 직접 끈다. */
        panel.style.display = on ? '' : 'none';
        if (on) found = true;
      });
      if (!found) return false;
      epTabs.forEach(function (link) {
        var on = link.getAttribute('data-ep-tab') === num;
        link.classList.toggle('is-active', on);
        if (on) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      });
      return true;
    }

    function setHash(num) {
      var hash = '#ep' + num;
      if (window.location.hash === hash) return;
      try {
        window.history.replaceState(null, '', hash);
      } catch (err) {
        window.location.hash = hash;
      }
    }

    var epLinks = epTabs.concat(
      Array.prototype.slice.call(document.querySelectorAll('[data-ep-go]'))
    );
    epLinks.forEach(function (link) {
      link.addEventListener('click', function (e) {
        var tabNum = link.getAttribute('data-ep-tab');
        var num = tabNum || link.getAttribute('data-ep-go');
        if (!num || !showEp(num)) return;
        e.preventDefault();
        setHash(num);
        /* 탭은 제자리에서 부드럽게, 편 끝의 이전·다음은 아래에서 위로
           훑고 올라오지 않도록 곧장 옮긴다. 대신 초점은 새 편 제목으로. */
        scrollToTabs(Boolean(tabNum));
        if (!tabNum) {
          var title = document.querySelector('#ep' + num + ' .ep-title');
          if (title) {
            title.setAttribute('tabindex', '-1');
            try { title.focus({ preventScroll: true }); } catch (err) { title.focus(); }
          }
        }
      });
    });

    /* 처음 열 때 주소에 회차(#ep3)가 붙어 있으면 그 편을 바로 보여 준다. */
    var firstEp = epFromHash();
    if (firstEp && showEp(firstEp)) scrollToTabs(false);
    else showEp('1');

    window.addEventListener('hashchange', function () {
      var num = epFromHash();
      if (num && showEp(num)) scrollToTabs(false);
    });
  }

  /* ---------- 정책 지면 카드뉴스 분류 탭 ----------
     안전·문화예술·현안 세 분류를 다 DOM 에 두고 한 번에 한 분류만 보여 준다.
     회차 탭과 같은 길로 움직이며, 주소의 #cat-... 해시도 같은 상태를 가리킨다. */
  var catTabs = Array.prototype.slice.call(document.querySelectorAll('[data-cat-tab]'));
  var catPanels = Array.prototype.slice.call(document.querySelectorAll('[data-cat-panel]'));
  if (catTabs.length && catPanels.length) {
    var catBar = document.querySelector('.cat-tabs');
    var catStill = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;

    function catFromHash() {
      var m = /^#cat-([a-z0-9-]+)$/.exec(window.location.hash || '');
      return m ? m[1] : null;
    }

    function scrollToCatBar(smooth) {
      if (!catBar) return;
      var y = catBar.getBoundingClientRect().top
        + (window.pageYOffset || document.documentElement.scrollTop) - 10;
      if (!smooth || (catStill && catStill.matches) || !window.scrollTo) {
        window.scrollTo(0, y);
        return;
      }
      try {
        window.scrollTo({ top: y, behavior: 'smooth' });
      } catch (err) {
        window.scrollTo(0, y);
      }
    }

    function showCat(name) {
      var found = false;
      catPanels.forEach(function (panel) {
        var on = panel.getAttribute('data-cat-panel') === name;
        panel.classList.toggle('is-active', on);
        /* :target 은 처음 연 분류에 남으므로 감출 분류는 display 도 직접 끈다. */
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

    function setCatHash(name) {
      var hash = '#cat-' + name;
      if (window.location.hash === hash) return;
      try {
        window.history.replaceState(null, '', hash);
      } catch (err) {
        window.location.hash = hash;
      }
    }

    catTabs.forEach(function (link) {
      link.addEventListener('click', function (e) {
        var name = link.getAttribute('data-cat-tab');
        if (!name || !showCat(name)) return;
        e.preventDefault();
        setCatHash(name);
        scrollToCatBar(true);
      });
    });

    /* 처음 열 때 주소에 분류(#cat-culture)가 붙어 있으면 그 분류를 보여 준다. */
    var firstCat = catFromHash();
    if (firstCat && showCat(firstCat)) scrollToCatBar(false);
    else showCat(catTabs[0].getAttribute('data-cat-tab'));

    window.addEventListener('hashchange', function () {
      var name = catFromHash();
      if (name && showCat(name)) scrollToCatBar(false);
    });
  }
})();
